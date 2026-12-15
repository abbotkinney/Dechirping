# Credited CHIRP Dictionary

**Purpose:** a durable, credited, evidence-backed dictionary of chirp waveforms, modulation families, symbol systems, protocol profiles, and decoder profiles.

This dictionary extends the Dechirping research catalogue. It does not replace the 50-candidate recovery ledger or the existing experiment records.

## Two independent questions

Every entry answers two different questions:

1. **Who or what deserves credit?** Attribution records the creator/contributor, original source, publication or standard, publisher, citation, license, and required attribution text where known.
2. **What has actually been verified?** Verification records the tested profile, conditions, evidence, reviewers, and limitations.

Credit is not verification. A published idea may be credited but not reproduced here. An original experiment may be ours but remain unverified. Never use one field to imply the other.

## Status meanings

- `documented`: a traceable primary source or publication defines the concept.
- `reproduced`: an independent, repeatable implementation/test supports the stated claim.
- `experimental`: an implementation or test exists but evidence is incomplete.
- `unverified`: a candidate or hypothesis has not been adequately tested.
- `refuted`: a specific hypothesis failed under recorded conditions. The entry remains in the catalogue.

Verification state is more granular: `not_tested`, `partially_tested`, `independently_reproduced`, `verified_for_profile`, or `refuted_for_conditions`. Verification is always scoped to a named profile and test conditions; no entry is universally verified merely because one implementation passed.

## Required attribution practice

- Preserve the source exactly as found, including title, author/creator, publisher, URL or stable identifier, publication date when available, license, and access date in the evidence record.
- Distinguish a source's creator from our implementer, adapter author, experiment operator, reviewer, and model/tool that assisted.
- Do not claim authorship of an existing standard, publication, waveform family, or third-party implementation.
- If attribution or licensing is unknown, say so. Do not silently mark it as public domain or open source.
- Preserve original wording and source artifacts where legally permitted; otherwise record a citation and a concise factual description.
- A model-generated suggestion is not a source and is not evidence. It may be recorded as a research hypothesis with its provenance.

## Candidate and evidence rules

- Keep the original 50-candidate recovery slots. Do not fill unrecovered slots with invented or guessed names.
- A new, separately identified experiment may use an `EXP-...` identifier until it is reconciled with the historical 50.
- Preserve raw captures and hashes. Derived, filtered, resampled, mixed, dechirped, or normalized data receives its own evidence record and points back to its source.
- Keep known synthetic, known capture, unknown capture, and derived signal classes distinct.
- Complex or unusual chirps are first-class candidates. They are not downgraded because they are difficult to decode.
- A failed test refutes only the tested hypothesis under the stated conditions; revise by creating a new version or linked entry, not by erasing the old one.

## Oscar's role

Oscar is the evidence and resource evaluator, not the author of truth and not the grant authority.

For a dictionary entry Oscar may:
- check required attribution and provenance fields;
- check schema validity, identifier uniqueness, digest consistency, and evidence references;
- assess whether the stated verification level is supported by the attached test records;
- identify missing conditions, conflicts, duplicate candidates, and unsupported claims;
- return `OK`, `DEFER`, or `REFUSE` with reasons and missing evidence.

Oscar must not promote an entry to verified solely because an LLM says it is verified. An LLM may propose names, aliases, classifications, parameter hypotheses, or explanations, but every proposal remains unverified until deterministic validation and recorded review support it.

Phonecian Supervisor remains the authority for permissions, grants, leases, and privileged execution. Oscar's eligibility/evidence assessment does not itself authorize a transmission, enrollment, or machine action.

## Recovery of historical candidates

The [candidate recovery notes](RECOVERY-NOTES.md) preserve earlier leads without claiming that the original 50 names or implementations have been recovered. They are not formal dictionary entries.

## Current dictionary records

The initial separately identified experiment entry is [EXP-REV-HYMN-ACOUSTIC-001](dictionary/entries/EXP-REV-HYMN-ACOUSTIC-001.json). Its attribution remains unresolved and its physical acoustic path remains unverified. It is deliberately not assigned to an unrecovered historical 50-candidate slot.

## Canonical record

The machine-readable contract is [`schemas/chirp-dictionary-entry.schema.json`](../schemas/chirp-dictionary-entry.schema.json).

Existing experiment records remain governed by [`schemas/chirp-experiment.schema.json`](../schemas/chirp-experiment.schema.json). A dictionary entry describes a reusable concept/profile; an experiment record describes one attempt under particular conditions. Link them using evidence IDs and fixture hashes rather than merging the two concepts.

## Initial population rule

Do not bulk-populate entries from memory or generated guesses. First reconcile the recovered 50-candidate list, source artifacts, existing symbol tables, and experiment records. The reversible hymn/magic-square acoustic work is already preserved as a research experiment; its current README explicitly says the phone acoustic path is not validated and that its audio tones are not BLE/LoRa RF. Keep it experimental until reproducible capture/decode evidence exists.
