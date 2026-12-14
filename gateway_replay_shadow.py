"""Dechirping ownership admission and durable replay protection.

This module is a local admission boundary, not a wire encoder. It does not
change F1-F4 bytes or Oscar's golden vectors. Signature verification is
injected by the caller so Dechirping reuses the configured identity verifier.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import sqlite3
import struct
import time
from pathlib import Path
from typing import Callable

WINDOW_BITS = 32
MAX_U64 = (1 << 64) - 1
AUDIT_DOMAIN = b"DECHIRPING-REPLAY-AUDIT\x01"
COMMAND_DOMAIN = b"DECHIRPING-OWNER-COMMAND\x01"


@dataclass(frozen=True)
class Admission:
    accepted: bool
    reason: str
    highest_sequence: int | None = None
    audit_hash: str | None = None


def _u16(value: int) -> bytes:
    if not 0 <= value <= 0xFFFF:
        raise ValueError("u16 out of range")
    return struct.pack(">H", value)


def _u64(value: int) -> bytes:
    if not 0 <= value <= MAX_U64:
        raise ValueError("sequence out of uint64 range")
    return value.to_bytes(8, "big")


def _field(value: bytes) -> bytes:
    if len(value) > 0xFFFF:
        raise ValueError("audit field too long")
    return _u16(len(value)) + value


def admission_message(owner_id: str, stream_id: str, key_fingerprint: bytes,
                      operation: str, boot_nonce: bytes, sequence: int, request_nonce: bytes,
                      context_digest: bytes) -> bytes:
    """Canonical signature input binds owner, command, replay tuple, nonce and payload digest."""
    if (len(key_fingerprint) != 32 or not 16 <= len(boot_nonce) <= 64
            or not 16 <= len(request_nonce) <= 64 or len(context_digest) != 32):
        raise ValueError("invalid key fingerprint, boot nonce, or context digest")
    return (
        COMMAND_DOMAIN
        + _field(owner_id.encode("utf-8"))
        + _field(stream_id.encode("utf-8"))
        + key_fingerprint
        + _field(operation.encode("utf-8"))
        + _field(boot_nonce)
        + _u64(sequence)
        + _field(request_nonce)
        + context_digest
    )


def audit_preimage(owner_id: str, stream_id: str, boot_nonce: bytes,
                   sequence: int, outcome: int, reason_code: int,
                   previous_hash: bytes) -> bytes:
    """Canonical cross-language audit bytes; all integers are big-endian."""
    if outcome not in (0, 1) or len(previous_hash) != 32:
        raise ValueError("invalid audit outcome or previous hash")
    if not 16 <= len(boot_nonce) <= 64:
        raise ValueError("boot nonce must be 16..64 bytes")
    return (
        AUDIT_DOMAIN
        + _field(owner_id.encode("utf-8"))
        + _field(stream_id.encode("utf-8"))
        + _field(boot_nonce)
        + _u64(sequence)
        + bytes((outcome,))
        + _u16(reason_code)
        + previous_hash
    )


class GatewayReplayShadow:
    """SQLite-backed 32-packet replay window for a single-host gateway.

    BEGIN IMMEDIATE serializes writers. The window is per owner and stream.
    A boot nonce can be used only once for that owner/stream, even after a
    later boot nonce has become current.
    """

    def __init__(self, database: str | Path):
        self.database = str(database)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.database, timeout=5.0, isolation_level=None)
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA busy_timeout=5000")
        db.execute("PRAGMA synchronous=FULL")
        return db

    def _initialize(self) -> None:
        schema = Path(__file__).with_name("gateway_replay_shadow.sql").read_text(
            encoding="utf-8"
        )
        db = self._connect()
        try:
            db.executescript(schema)
        finally:
            db.close()

    def register_owner(self, owner_id: str, key_fingerprint: bytes,
                       operations: tuple[str, ...], *, now_ms: int | None = None,
                       expires_at_ms: int | None = None,
                       policy_epoch: int = 0) -> None:
        if not owner_id or len(key_fingerprint) != 32:
            raise ValueError("owner id and 32-byte key fingerprint are required")
        if not operations or any(not op for op in operations):
            raise ValueError("at least one non-empty operation scope is required")
        now = int(time.time() * 1000) if now_ms is None else now_ms
        if now < 0 or policy_epoch < 0 or (
            expires_at_ms is not None and expires_at_ms <= now
        ):
            raise ValueError("invalid owner validity or policy epoch")
        db = self._connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            existing = db.execute(
                """SELECT policy_epoch FROM owner_keys
                   WHERE owner_id=? AND key_fingerprint=?""",
                (owner_id, key_fingerprint),
            ).fetchone()
            if existing is not None and policy_epoch < existing[0]:
                raise ValueError("owner policy epoch rollback")
            db.execute(
                """INSERT INTO owner_keys(owner_id,key_fingerprint,active,valid_from_ms,
                   expires_at_ms,policy_epoch) VALUES(?,?,1,?,?,?)
                   ON CONFLICT(owner_id,key_fingerprint) DO UPDATE SET
                   active=1,valid_from_ms=excluded.valid_from_ms,
                   expires_at_ms=excluded.expires_at_ms,
                   policy_epoch=excluded.policy_epoch""",
                (owner_id, key_fingerprint, now, expires_at_ms, policy_epoch),
            )
            db.execute(
                "DELETE FROM owner_scopes WHERE owner_id=? AND key_fingerprint=?",
                (owner_id, key_fingerprint),
            )
            db.executemany(
                "INSERT INTO owner_scopes(owner_id,key_fingerprint,operation) VALUES(?,?,?)",
                [(owner_id, key_fingerprint, op) for op in sorted(set(operations))],
            )
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def revoke_owner(self, owner_id: str, key_fingerprint: bytes) -> None:
        db = self._connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            db.execute(
                "UPDATE owner_keys SET active=0 WHERE owner_id=? AND key_fingerprint=?",
                (owner_id, key_fingerprint),
            )
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def admit(self, *, owner_id: str, stream_id: str, key_fingerprint: bytes,
              operation: str, boot_nonce: bytes, sequence: int, request_nonce: bytes,
              context_digest: bytes, signature: bytes,
              verify_signature: Callable[[bytes, bytes, bytes], bool],
              now_ms: int | None = None) -> Admission:
        if not owner_id or not stream_id or not operation:
            return Admission(False, "missing owner, stream, or operation")
        if (len(key_fingerprint) != 32 or not 16 <= len(boot_nonce) <= 64
                or not 16 <= len(request_nonce) <= 64 or len(context_digest) != 32):
            return Admission(False, "invalid key fingerprint, boot nonce, request nonce, or context digest")
        if not 0 <= sequence <= MAX_U64:
            return Admission(False, "sequence outside uint64")
        now = int(time.time() * 1000) if now_ms is None else now_ms
        if now < 0:
            return Admission(False, "invalid clock")
        message = admission_message(
            owner_id, stream_id, key_fingerprint, operation, boot_nonce, sequence,
            request_nonce, context_digest
        )
        if not verify_signature(key_fingerprint, message, signature):
            return Admission(False, "signature verification failed")

        db = self._connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            owner = db.execute(
                """SELECT active,valid_from_ms,expires_at_ms,policy_epoch
                   FROM owner_keys WHERE owner_id=? AND key_fingerprint=?""",
                (owner_id, key_fingerprint),
            ).fetchone()
            if owner is None or owner[0] != 1:
                db.rollback()
                return Admission(False, "owner key is not active")
            if now < owner[1] or (owner[2] is not None and now >= owner[2]):
                db.rollback()
                return Admission(False, "owner key outside validity window")
            scope = db.execute(
                """SELECT 1 FROM owner_scopes
                   WHERE owner_id=? AND key_fingerprint=? AND operation=?""",
                (owner_id, key_fingerprint, operation),
            ).fetchone()
            if scope is None:
                db.rollback()
                return Admission(False, "operation outside owner scope")

            previous = db.execute(
                """SELECT record_hash FROM replay_audit
                   WHERE owner_id=? AND stream_id=? ORDER BY audit_id DESC LIMIT 1""",
                (owner_id, stream_id),
            ).fetchone()
            previous_hash = bytes(32) if previous is None else previous[0]
            state = db.execute(
                """SELECT boot_nonce,highest_sequence,bitmap,policy_epoch
                   FROM replay_windows WHERE owner_id=? AND stream_id=?""",
                (owner_id, stream_id),
            ).fetchone()

            request_nonce_hash = hashlib.sha256(request_nonce).digest()
            request_seen = db.execute(
                """SELECT 1 FROM seen_request_nonces
                   WHERE owner_id=? AND stream_id=? AND request_nonce_hash=?""",
                (owner_id, stream_id, request_nonce_hash),
            ).fetchone()
            reason = 4 if request_seen else 0
            accepted = False
            highest: int | None = None
            if request_seen:
                pass
            elif state is None:
                seen = db.execute(
                    """SELECT 1 FROM seen_boot_nonces
                       WHERE owner_id=? AND stream_id=? AND boot_nonce=?""",
                    (owner_id, stream_id, boot_nonce),
                ).fetchone()
                if seen:
                    reason = 3
                else:
                    accepted, highest = True, sequence
                    db.execute(
                        """INSERT INTO seen_boot_nonces
                           (owner_id,stream_id,boot_nonce,first_seen_ms) VALUES(?,?,?,?)""",
                        (owner_id, stream_id, boot_nonce, now),
                    )
                    db.execute(
                        """INSERT INTO replay_windows
                           (owner_id,stream_id,boot_nonce,highest_sequence,bitmap,
                            policy_epoch,updated_at_ms) VALUES(?,?,?,?,?,?,?)""",
                        (owner_id, stream_id, boot_nonce, _u64(sequence), 1, owner[3], now),
                    )
            elif bytes(state[0]) != boot_nonce:
                seen = db.execute(
                    """SELECT 1 FROM seen_boot_nonces
                       WHERE owner_id=? AND stream_id=? AND boot_nonce=?""",
                    (owner_id, stream_id, boot_nonce),
                ).fetchone()
                if seen:
                    reason = 3
                else:
                    accepted, highest = True, sequence
                    db.execute(
                        """INSERT INTO seen_boot_nonces
                           (owner_id,stream_id,boot_nonce,first_seen_ms) VALUES(?,?,?,?)""",
                        (owner_id, stream_id, boot_nonce, now),
                    )
                    db.execute(
                        """UPDATE replay_windows SET boot_nonce=?,highest_sequence=?,
                           bitmap=1,policy_epoch=?,updated_at_ms=?
                           WHERE owner_id=? AND stream_id=?""",
                        (boot_nonce, _u64(sequence), owner[3], now, owner_id, stream_id),
                    )
            else:
                highest = int.from_bytes(state[1], "big")
                bitmap = int(state[2])
                if sequence > highest:
                    shift = sequence - highest
                    bitmap = 1 if shift >= WINDOW_BITS else (
                        (bitmap << shift) | 1
                    ) & 0xFFFFFFFF
                    highest = sequence
                    accepted = True
                    db.execute(
                        """UPDATE replay_windows SET highest_sequence=?,bitmap=?,
                           policy_epoch=?,updated_at_ms=? WHERE owner_id=? AND stream_id=?""",
                        (_u64(highest), bitmap, owner[3], now, owner_id, stream_id),
                    )
                else:
                    distance = highest - sequence
                    if distance >= WINDOW_BITS:
                        reason = 2
                    elif bitmap & (1 << distance):
                        reason = 1
                    else:
                        bitmap |= 1 << distance
                        accepted = True
                        db.execute(
                            """UPDATE replay_windows SET bitmap=?,policy_epoch=?,updated_at_ms=?
                               WHERE owner_id=? AND stream_id=?""",
                            (bitmap, owner[3], now, owner_id, stream_id),
                        )

            if accepted:
                db.execute(
                    """INSERT INTO seen_request_nonces
                       (owner_id,stream_id,request_nonce_hash,first_seen_ms)
                       VALUES(?,?,?,?)""",
                    (owner_id, stream_id, request_nonce_hash, now),
                )
            outcome = 1 if accepted else 0
            record_hash = hashlib.sha256(audit_preimage(
                owner_id, stream_id, boot_nonce, sequence, outcome, reason, previous_hash
            )).digest()
            db.execute(
                """INSERT INTO replay_audit(owner_id,stream_id,boot_nonce,sequence_be,
                   outcome,reason_code,previous_hash,record_hash,recorded_at_ms)
                   VALUES(?,?,?,?,?,?,?,?,?)""",
                (owner_id, stream_id, boot_nonce, _u64(sequence), outcome, reason,
                 previous_hash, record_hash, now),
            )
            db.commit()
            return Admission(accepted, {
                0: "accepted", 1: "duplicate sequence",
                2: "sequence outside replay window", 3: "boot nonce reuse",
                4: "request nonce reuse",
            }[reason], highest, record_hash.hex())
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()
