import hashlib
import tempfile
import unittest
from pathlib import Path

from gateway_replay_shadow import GatewayReplayShadow, admission_message
from owner_guard import OwnerGuard


class OwnerGuardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / "replay.sqlite3"
        self.guard = OwnerGuard(self.db)
        self.owner = "owner:venice-01"
        self.stream = "radio:uplink"
        self.key = hashlib.sha256(b"test public key").digest()
        self.boot1 = bytes(range(16))
        self.boot2 = bytes(range(16, 32))
        self.context = hashlib.sha256(b"test interview context").digest()
        self.request_nonce = b"request-nonce-0001"
        self.call_no = 0
        self.guard.register(self.owner, self.key, ("chirp.trigger", "telemetry.read"),
                            now_ms=1000, expires_at_ms=100000, policy_epoch=1)

    @staticmethod
    def verifier(key, message, signature):
        return signature == hashlib.sha256(key + message).digest()

    def signed(self, boot, seq, op="chirp.trigger", request_nonce=None):
        nonce = self.request_nonce if request_nonce is None else request_nonce
        message = admission_message(self.owner, self.stream, self.key, op, boot, seq, nonce, self.context)
        return hashlib.sha256(self.key + message).digest()

    def admit(self, seq, boot=None, op="chirp.trigger", now=2000):
        boot = self.boot1 if boot is None else boot
        self.call_no += 1
        nonce = hashlib.sha256(f"{seq}:{self.call_no}".encode()).digest()[:16]
        return self.guard.admit(
            owner_id=self.owner, stream_id=self.stream, key_fingerprint=self.key,
            operation=op, boot_nonce=boot, sequence=seq, request_nonce=nonce, context_digest=self.context,
            signature=self.signed(boot, seq, op, nonce), verify_signature=self.verifier,
            now_ms=now,
        )

    def test_first_packet_and_monotonic_advance(self):
        self.assertTrue(self.admit(100).accepted)
        result = self.admit(101)
        self.assertTrue(result.accepted)
        self.assertEqual(result.highest_sequence, 101)

    def test_out_of_order_within_32_packet_window(self):
        self.assertTrue(self.admit(100).accepted)
        self.assertTrue(self.admit(98).accepted)
        self.assertFalse(self.admit(98).accepted)

    def test_duplicate_rejected(self):
        self.assertTrue(self.admit(5).accepted)
        result = self.admit(5)
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "duplicate sequence")

    def test_old_sequence_outside_window_rejected(self):
        self.assertTrue(self.admit(100).accepted)
        self.assertTrue(self.admit(132).accepted)
        result = self.admit(100)
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "sequence outside replay window")

    def test_uint64_is_stored_without_signed_sqlite_overflow(self):
        value = (1 << 64) - 1
        self.assertTrue(self.admit(value).accepted)
        result = self.admit(value - 1)
        self.assertTrue(result.accepted)
        self.assertEqual(result.highest_sequence, value)

    def test_boot_nonce_rotation_and_old_nonce_reuse_rejected(self):
        self.assertTrue(self.admit(7, self.boot1).accepted)
        self.assertTrue(self.admit(0, self.boot2).accepted)
        replay = self.admit(8, self.boot1)
        self.assertFalse(replay.accepted)
        self.assertEqual(replay.reason, "boot nonce reuse")

    def test_signature_binds_operation_and_sequence(self):
        wrong_signature = self.signed(boot=self.boot1, seq=3, op="telemetry.read")
        result = self.guard.admit(
            owner_id=self.owner, stream_id=self.stream, key_fingerprint=self.key,
            operation="chirp.trigger", boot_nonce=self.boot1, sequence=3, request_nonce=self.request_nonce,
            context_digest=self.context, signature=wrong_signature, verify_signature=self.verifier, now_ms=2000,
        )
        self.assertFalse(result.accepted)
        self.assertIn("signature", result.reason)


    def test_signature_binds_context_digest(self):
        signature = self.signed(self.boot1, 11)
        altered = hashlib.sha256(b"different interview").digest()
        result = self.guard.admit(
            owner_id=self.owner, stream_id=self.stream, key_fingerprint=self.key,
            operation="chirp.trigger", boot_nonce=self.boot1, sequence=11,
            request_nonce=self.request_nonce, context_digest=altered, signature=signature,
            verify_signature=self.verifier, now_ms=2000,
        )
        self.assertFalse(result.accepted)
        self.assertIn("signature", result.reason)


    def test_request_nonce_is_single_use_across_new_sequences(self):
        nonce = self.request_nonce
        first = self.guard.admit(
            owner_id=self.owner, stream_id=self.stream, key_fingerprint=self.key,
            operation="chirp.trigger", boot_nonce=self.boot1, sequence=20,
            request_nonce=nonce, context_digest=self.context,
            signature=self.signed(self.boot1, 20, request_nonce=nonce),
            verify_signature=self.verifier, now_ms=2000,
        )
        self.assertTrue(first.accepted)
        second = self.guard.admit(
            owner_id=self.owner, stream_id=self.stream, key_fingerprint=self.key,
            operation="chirp.trigger", boot_nonce=self.boot1, sequence=21,
            request_nonce=nonce, context_digest=self.context,
            signature=self.signed(self.boot1, 21, request_nonce=nonce),
            verify_signature=self.verifier, now_ms=2001,
        )
        self.assertFalse(second.accepted)
        self.assertEqual(second.reason, "request nonce reuse")

    def test_scope_is_enforced(self):
        result = self.admit(1, op="owner.revoke")
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "operation outside owner scope")

    def test_expired_owner_is_rejected(self):
        result = self.admit(1, now=100000)
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "owner key outside validity window")

    def test_revoked_owner_is_rejected(self):
        self.guard.revoke(self.owner, self.key)
        result = self.admit(1)
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "owner key is not active")

    def test_audit_chain_is_persisted_for_accept_and_reject(self):
        self.admit(10)
        self.admit(10)
        import sqlite3
        with sqlite3.connect(self.db) as db:
            rows = db.execute(
                "SELECT outcome,previous_hash,record_hash FROM replay_audit ORDER BY audit_id"
            ).fetchall()
        self.assertEqual([r[0] for r in rows], [1, 0])
        self.assertEqual(rows[1][1], rows[0][2])
        self.assertEqual(len(rows[1][2]), 32)

    def test_restart_keeps_replay_state(self):
        self.assertTrue(self.admit(44).accepted)
        reopened = OwnerGuard(self.db)
        result = reopened.admit(
            owner_id=self.owner, stream_id=self.stream, key_fingerprint=self.key,
            operation="chirp.trigger", boot_nonce=self.boot1, sequence=44, request_nonce=self.request_nonce,
            context_digest=self.context, signature=self.signed(self.boot1, 44), verify_signature=self.verifier,
            now_ms=2001,
        )
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "duplicate sequence")

    def test_python_matches_shared_rust_admission_vector(self):
        vector = admission_message(
            "owner", "radio", bytes([0x11]) * 32, "chirp.trigger",
            bytes([0x22]) * 16, 0x0102030405060708,
            bytes([0x55]) * 16, bytes([0x44]) * 32,
        )
        expected = (Path(__file__).parent / "fixtures" / "owner-admission-v1.hex").read_text().strip()
        self.assertEqual(vector.hex(), expected)

    def test_audit_preimage_is_stable(self):
        a = admission_message(self.owner, self.stream, self.key, "chirp.trigger",
                              self.boot1, 0x0102030405060708, self.request_nonce, self.context)
        self.assertTrue(a.startswith(b"DECHIRPING-OWNER-COMMAND\x01"))
        sequence_start = len(a) - 32 - 2 - len(self.request_nonce) - 8
        self.assertEqual(a[sequence_start:sequence_start + 8],
                         bytes.fromhex("0102030405060708"))
        self.assertEqual(a[-32:], self.context)


if __name__ == "__main__":
    unittest.main()
