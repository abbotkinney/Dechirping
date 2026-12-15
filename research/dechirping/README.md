# Dechirping and swept-waveform research

This folder collects the mathematical notes, reproducible simulation, and historical-source register for swept-frequency pulse compression and related waveform families.

## Contents

- [Mathematical foundations](mathematics.md): LFM stretch processing, FMCW range/Doppler processing, polyphase codes, HFM Doppler scaling, and ionospheric group delay.
- [Runnable simulation](simulate_chirps.py): P4 and Frank autocorrelation plus a two-target FMCW range-Doppler example.
- [Historical notes and source register](historical-notes.md): Bell Labs/Sperry pulse compression, OTHR, LPI waveform literature, naval sonar, and ionospheric sounding.
- [Composition-chirp beta lab](composition_chirp/README.md): recovered ten-chord catalogue, Augurs/Petrushka synthetic readout tests, Grandmother interval check, and acre-length calculation.
- [Theodorus purpose/gap ladder](theodorus/README.md): preserved LWeb 1–17 square ladder and 8:9:8 / 9:8:9 marker, plus a cardinality-only comparison probe against 12 pitch classes.

## Run the simulation

Requirements: Python 3.9+, NumPy, and Matplotlib.

```sh
python -m pip install numpy matplotlib
python research/dechirping/simulate_chirps.py
```

The simulation is synthetic and educational. It is not a model of any particular operational radar, sonar, classified program, or real-world propagation environment.

## Evidence and precision notes

- A waveform's mathematical property, a simulation result, a historical attribution, and an operational-system claim are different kinds of evidence. Keep them separate.
- The ideal LFM dechirp identity assumes a common linear slope and a valid overlap interval. Real systems also have leakage, phase noise, timing error, Doppler, multipath, and finite-window effects.
- HFM's logarithmic phase gives a time-shift relationship under ideal time scaling. Do not interpret that as universally constant received amplitude or zero detection loss; amplitude normalization, finite support, propagation, and receiver mismatch still matter.
- Polyphase matched filtering provides coherent processing gain when synchronization and the reference code are correct. It does not, by itself, guarantee that an arbitrary intercept receiver sees only thermal noise or that a system is LPI.
- Ionospheric virtual height is a group-delay-derived quantity, not generally the physical reflection altitude.
- Historical program dates, hardware details, and claims about secrecy or deployment require primary-source verification. The historical notes label these claims accordingly.

## Repository conventions

Place new derivations, scripts, test vectors, and source records here. Keep raw captures separate from processed/dechirped samples; record sample rate, parameters, random seed, and hashes for reproducibility. Do not silently promote a research hypothesis to a verified result.
