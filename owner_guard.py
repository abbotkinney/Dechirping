"""Public Dechirping owner-admission facade.

The verifier must be the application's configured Ed25519 verifier. This module
never creates identities, grants leases, or edits protocol frame layouts.
"""
from __future__ import annotations

from pathlib import Path
from typing import Callable

from gateway_replay_shadow import Admission, GatewayReplayShadow, admission_message


class OwnerGuard:
    def __init__(self, database: str | Path):
        self.replay = GatewayReplayShadow(database)

    def register(self, owner_id: str, key_fingerprint: bytes,
                 operations: tuple[str, ...], *, now_ms: int,
                 expires_at_ms: int | None = None, policy_epoch: int = 0) -> None:
        self.replay.register_owner(
            owner_id, key_fingerprint, operations, now_ms=now_ms,
            expires_at_ms=expires_at_ms, policy_epoch=policy_epoch,
        )

    def revoke(self, owner_id: str, key_fingerprint: bytes) -> None:
        self.replay.revoke_owner(owner_id, key_fingerprint)

    def admit(self, *, owner_id: str, stream_id: str, key_fingerprint: bytes,
              operation: str, boot_nonce: bytes, sequence: int, request_nonce: bytes, context_digest: bytes,
              signature: bytes,
              verify_signature: Callable[[bytes, bytes, bytes], bool],
              now_ms: int) -> Admission:
        """Verify a signature over the canonical command, then atomically consume sequence."""
        return self.replay.admit(
            owner_id=owner_id, stream_id=stream_id, key_fingerprint=key_fingerprint,
            operation=operation, boot_nonce=boot_nonce, sequence=sequence,
            request_nonce=request_nonce, context_digest=context_digest, signature=signature, verify_signature=verify_signature, now_ms=now_ms,
        )


__all__ = ["Admission", "OwnerGuard", "admission_message"]
