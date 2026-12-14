//! Dechirping owner/replay primitives. Wire-frame encoding is intentionally out of scope.
use sha2::{Digest, Sha256};

pub const WINDOW_BITS: u32 = 32;
pub const MAX_U64: u64 = u64::MAX;
const COMMAND_DOMAIN: &[u8] = b"DECHIRPING-OWNER-COMMAND\x01";
const AUDIT_DOMAIN: &[u8] = b"DECHIRPING-REPLAY-AUDIT\x01";

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ReplayResult {
    Accepted { highest: u64, bitmap: u32 },
    Duplicate { highest: u64, bitmap: u32 },
    TooOld { highest: u64, bitmap: u32 },
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct ReplayWindow {
    pub highest: u64,
    pub bitmap: u32,
}

impl ReplayWindow {
    pub fn new(sequence: u64) -> Self {
        Self { highest: sequence, bitmap: 1 }
    }

    /// Admit each sequence at most once in the inclusive 32-packet window.
    pub fn admit(&mut self, sequence: u64) -> ReplayResult {
        if sequence > self.highest {
            let shift = sequence - self.highest;
            self.bitmap = if shift >= WINDOW_BITS as u64 {
                1
            } else {
                (self.bitmap << (shift as u32)) | 1
            };
            self.highest = sequence;
            return ReplayResult::Accepted { highest: self.highest, bitmap: self.bitmap };
        }
        let distance = self.highest - sequence;
        if distance >= WINDOW_BITS as u64 {
            return ReplayResult::TooOld { highest: self.highest, bitmap: self.bitmap };
        }
        let mask = 1u32 << (distance as u32);
        if self.bitmap & mask != 0 {
            return ReplayResult::Duplicate { highest: self.highest, bitmap: self.bitmap };
        }
        self.bitmap |= mask;
        ReplayResult::Accepted { highest: self.highest, bitmap: self.bitmap }
    }
}

fn put_field(out: &mut Vec<u8>, value: &[u8]) -> Result<(), &'static str> {
    if value.len() > u16::MAX as usize { return Err("field exceeds u16 length"); }
    out.extend_from_slice(&(value.len() as u16).to_be_bytes());
    out.extend_from_slice(value);
    Ok(())
}

/// Exact signature input shared with gateway_replay_shadow.py.
pub fn admission_message(
    owner_id: &str, stream_id: &str, key_fingerprint: &[u8; 32],
    operation: &str, boot_nonce: &[u8], sequence: u64, request_nonce: &[u8],
    context_digest: &[u8; 32],
) -> Result<Vec<u8>, &'static str> {
    if !(16..=64).contains(&boot_nonce.len()) { return Err("boot nonce must be 16..64 bytes"); }
    if !(16..=64).contains(&request_nonce.len()) { return Err("request nonce must be 16..64 bytes"); }
    let mut out = Vec::with_capacity(192);
    out.extend_from_slice(COMMAND_DOMAIN);
    put_field(&mut out, owner_id.as_bytes())?;
    put_field(&mut out, stream_id.as_bytes())?;
    out.extend_from_slice(key_fingerprint);
    put_field(&mut out, operation.as_bytes())?;
    put_field(&mut out, boot_nonce)?;
    out.extend_from_slice(&sequence.to_be_bytes());
    put_field(&mut out, request_nonce)?;
    out.extend_from_slice(context_digest);
    Ok(out)
}

/// Exact audit-chain preimage shared with gateway_replay_shadow.py.
pub fn audit_preimage(
    owner_id: &str, stream_id: &str, boot_nonce: &[u8], sequence: u64,
    outcome: u8, reason_code: u16, previous_hash: &[u8; 32],
) -> Result<Vec<u8>, &'static str> {
    if !(16..=64).contains(&boot_nonce.len()) { return Err("boot nonce must be 16..64 bytes"); }
    if outcome > 1 { return Err("invalid outcome"); }
    let mut out = Vec::with_capacity(160);
    out.extend_from_slice(AUDIT_DOMAIN);
    put_field(&mut out, owner_id.as_bytes())?;
    put_field(&mut out, stream_id.as_bytes())?;
    put_field(&mut out, boot_nonce)?;
    out.extend_from_slice(&sequence.to_be_bytes());
    out.push(outcome);
    out.extend_from_slice(&reason_code.to_be_bytes());
    out.extend_from_slice(previous_hash);
    Ok(out)
}

pub fn audit_hash(preimage: &[u8]) -> [u8; 32] {
    Sha256::digest(preimage).into()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn replay_window_matches_python_rules() {
        let mut w = ReplayWindow::new(100);
        assert!(matches!(w.admit(99), ReplayResult::Accepted { .. }));
        assert!(matches!(w.admit(99), ReplayResult::Duplicate { .. }));
        assert!(matches!(w.admit(68), ReplayResult::TooOld { .. }));
        assert!(matches!(w.admit(132), ReplayResult::Accepted { .. }));
        assert!(matches!(w.admit(100), ReplayResult::TooOld { .. }));
    }

    #[test]
    fn u64_max_does_not_overflow() {
        let mut w = ReplayWindow::new(u64::MAX - 1);
        assert!(matches!(w.admit(u64::MAX), ReplayResult::Accepted { .. }));
        assert!(matches!(w.admit(u64::MAX - 1), ReplayResult::Duplicate { .. }));
    }

    #[test]
    fn canonical_command_matches_shared_python_vector() {
        let key = [0x11u8; 32];
        let boot = [0x22u8; 16];
        let request_nonce = [0x55u8; 16];
        let context = [0x44u8; 32];
        let bytes = admission_message("owner", "radio", &key, "chirp.trigger", &boot,
                                      0x0102030405060708, &request_nonce, &context).unwrap();
        let expected_hex = include_str!("../fixtures/owner-admission-v1.hex").trim();
        let expected: Vec<u8> = expected_hex.as_bytes().chunks_exact(2).map(|pair| {
            u8::from_str_radix(std::str::from_utf8(pair).unwrap(), 16).unwrap()
        }).collect();
        assert_eq!(bytes, expected);
    }

    #[test]
    fn audit_hash_is_deterministic() {
        let prev = [0u8; 32];
        let a = audit_preimage("owner", "radio", &[0x33;16], 7, 1, 0, &prev).unwrap();
        let b = audit_preimage("owner", "radio", &[0x33;16], 7, 1, 0, &prev).unwrap();
        assert_eq!(audit_hash(&a), audit_hash(&b));
    }
}
