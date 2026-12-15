# Dechirping Candidate Recovery Notes

**Purpose:** preserve clues from earlier design work without presenting them as recovered dictionary entries.

The current main branch does not contain the historical 50 candidate names or their original implementations. The following items are recovery leads from earlier project discussions, not verified dictionary entries and not proof that each item was committed to Dechirping:

- Standard LoRa chirp spread spectrum (CSS).
- OpenChirp.
- Acoustic, optical, and LoRa/RF chirp families.
- A four-symbol CSS case at SF10 / 500 kHz bandwidth, with an earlier two-up/two-down interpretation corrected during discussion. Recover the exact mapping and vectors before encoding it as a formal entry.
- Deterministic complex-float `.cf32` reference vectors.
- Carrier-frequency-offset (CFO) and time-of-arrival (TOA) recovery work.
- C11 Q1.15 fixed-point representation work.
- Virtual-radio, encoding/decoding, and evidence-corpus work.

## How to use these clues

1. Search prior source artifacts and commits for the exact names, equations, parameter sets, code, and fixtures.
2. Recover original author/source and license information before assigning credit.
3. Create a dictionary entry only when its definition is specific enough to distinguish it from a broad research track.
4. Preserve the exact original bytes and hashes of any recovered vectors; do not regenerate or normalize them during recovery.
5. Keep receiver methods and measurement methods (for example CFO/TOA estimation or Q1.15 arithmetic) classified as implementation/measurement artifacts unless evidence shows they define a distinct chirp family.
6. Leave the historical 50-slot register unchanged until a recovered candidate can be matched to a specific slot with provenance.

## Current confirmed repository artifact

The reversible hymn/magic-square acoustic experiment is preserved under `research/acoustic-hymn/` and separately indexed as `EXP-REV-HYMN-ACOUSTIC-001`. Its origin attribution is unresolved, and its physical acoustic recording path is not verified. It is not assigned to one of the 50 historical slots.

Do not turn any clue in this file into a `documented`, `reproduced`, or `verified_for_profile` entry without primary source material and supporting evidence.