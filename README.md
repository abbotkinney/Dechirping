# Dechirping — chirp and modulation laboratory

**Primary purpose:** investigate chirp waveforms and modulation methods. Dechirping is the place where we generate, observe, classify, modulate, demodulate, compare, and attempt to decode signals—including complex and unverified candidates.

The research target is a catalogue of **50 chirp candidates**. Candidate status is not a rejection: an unverified waveform remains eligible for experiment. No candidate is promoted to supported, or rejected, without recorded evidence and reproducible tests.

## Research workflow

1. Register a candidate with its source, hypothesis, parameters, medium, and evidence status.
2. Synthesize or capture a waveform. Keep generated, captured, and transformed samples distinguishable.
3. Inspect time-domain, frequency-domain, and time-frequency representations.
4. Estimate unknown parameters (rate, start frequency, bandwidth, duration, phase, offsets, symbol timing).
5. Dechirp / demodulate using a candidate-specific or generic receiver.
6. Compare recovered symbols or payload against the known source when available.
7. Record results, limitations, confidence, and reproducible fixture hashes.

## Evidence labels

- `documented`: supported by an identifiable primary specification or publication.
- `reproduced`: independently generated/captured and decoded with repeatable results.
- `experimental`: a concrete implementation or test exists, but results are incomplete.
- `unverified`: plausible candidate; not yet adequately tested.
- `refuted`: a specific hypothesis failed a documented test under stated conditions. This does not erase the candidate or prohibit a revised experiment.

Do not silently convert `unverified` into `unsupported` or `refuted`.

## Repository layout

- `research/`: lab method, candidate register policy, experiment records, and the [dechirping research lab](research/dechirping/README.md).
- `research/dechirping/composition_chirp/`: safe experimental area for recovered chord/chirp work; isolated from RP13, RP13E, Canoe, and LWeb integration.
- `schemas/chirp-experiment.schema.json`: machine-readable experiment record contract.
- `owner_guard.py`, `gateway_replay_shadow.py`, and `rust/`: supporting owner-admission and replay protection. These are supporting infrastructure, not the purpose of Dechirping.
- `schemas/chirp-trigger.schema.json`: application-level trigger contract; not a waveform catalogue or modem.
- `fixtures/`: canonical regression vectors.

## Non-goals and boundaries

- This repository is not merely a peer-discovery protocol or node-admission service.
- A chirp is not limited to the five Venice discovery message examples.
- Acoustic, optical, BLE, Wi-Fi, and sub-GHz RF are distinct physical channels. A common experiment description may reference them, but their hardware and regulatory constraints remain medium-specific.
- Do not infer real-world hardware support from a synthetic simulation.
- Do not alter established F1–F4 wire layouts or `oscar.golden_vectors.v2` as part of waveform research.

## Current state and recovery note

The current main branch contains owner-admission/replay files but does not contain the former 50-candidate research catalogue or the original waveform/modem implementation. This branch restores the repository's research-first scope and experiment contract without pretending the missing original candidate list has been recovered. The original list must be recovered from prior artifacts or reconstructed explicitly as a new, labelled catalogue—not silently invented.

## Supporting admission tests

```sh
python -m unittest test_owner_guard -v
cd rust && cargo test
```

## Credited CHIRP dictionary

The credited, evidence-backed dictionary extends the 50-candidate research ledger without inventing missing historical entries. Its attribution/verification policy is in [research/DICTIONARY.md](research/DICTIONARY.md) and the [current dictionary index](research/dictionary/README.md), with the machine-readable contract in [schemas/chirp-dictionary-entry.schema.json](schemas/chirp-dictionary-entry.schema.json). Oscar evaluates evidence and completeness; Phonecian Supervisor remains the authority for grants and privileged execution.
