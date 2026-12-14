-- Dechirping GatewayReplayShadow v1
-- One-host SQLite persistence. Unsigned counters are stored as 8-byte big-endian BLOBs.
PRAGMA journal_mode = WAL;
PRAGMA synchronous = FULL;
PRAGMA foreign_keys = ON;
PRAGMA busy_timeout = 5000;

CREATE TABLE IF NOT EXISTS owner_keys (
    owner_id TEXT NOT NULL,
    key_fingerprint BLOB NOT NULL CHECK(length(key_fingerprint) = 32),
    active INTEGER NOT NULL CHECK(active IN (0, 1)),
    valid_from_ms INTEGER NOT NULL CHECK(valid_from_ms >= 0),
    expires_at_ms INTEGER,
    policy_epoch INTEGER NOT NULL CHECK(policy_epoch >= 0),
    PRIMARY KEY(owner_id, key_fingerprint)
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS owner_scopes (
    owner_id TEXT NOT NULL,
    key_fingerprint BLOB NOT NULL CHECK(length(key_fingerprint) = 32),
    operation TEXT NOT NULL,
    PRIMARY KEY(owner_id, key_fingerprint, operation),
    FOREIGN KEY(owner_id, key_fingerprint)
      REFERENCES owner_keys(owner_id, key_fingerprint) ON DELETE CASCADE
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS seen_boot_nonces (
    owner_id TEXT NOT NULL,
    stream_id TEXT NOT NULL,
    boot_nonce BLOB NOT NULL CHECK(length(boot_nonce) BETWEEN 16 AND 64),
    first_seen_ms INTEGER NOT NULL CHECK(first_seen_ms >= 0),
    PRIMARY KEY(owner_id, stream_id, boot_nonce)
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS replay_windows (
    owner_id TEXT NOT NULL,
    stream_id TEXT NOT NULL,
    boot_nonce BLOB NOT NULL CHECK(length(boot_nonce) BETWEEN 16 AND 64),
    highest_sequence BLOB NOT NULL CHECK(length(highest_sequence) = 8),
    bitmap INTEGER NOT NULL CHECK(bitmap BETWEEN 1 AND 4294967295),
    policy_epoch INTEGER NOT NULL CHECK(policy_epoch >= 0),
    updated_at_ms INTEGER NOT NULL CHECK(updated_at_ms >= 0),
    PRIMARY KEY(owner_id, stream_id)
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS replay_audit (
    audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id TEXT NOT NULL,
    stream_id TEXT NOT NULL,
    boot_nonce BLOB NOT NULL,
    sequence_be BLOB NOT NULL CHECK(length(sequence_be) = 8),
    outcome INTEGER NOT NULL CHECK(outcome IN (0, 1)),
    reason_code INTEGER NOT NULL CHECK(reason_code BETWEEN 0 AND 65535),
    previous_hash BLOB NOT NULL CHECK(length(previous_hash) = 32),
    record_hash BLOB NOT NULL CHECK(length(record_hash) = 32),
    recorded_at_ms INTEGER NOT NULL CHECK(recorded_at_ms >= 0)
);

CREATE INDEX IF NOT EXISTS replay_audit_owner_stream
ON replay_audit(owner_id, stream_id, audit_id);

CREATE TABLE IF NOT EXISTS seen_request_nonces (
    owner_id TEXT NOT NULL,
    stream_id TEXT NOT NULL,
    request_nonce_hash BLOB NOT NULL CHECK(length(request_nonce_hash) = 32),
    first_seen_ms INTEGER NOT NULL CHECK(first_seen_ms >= 0),
    PRIMARY KEY(owner_id, stream_id, request_nonce_hash)
) WITHOUT ROWID;
