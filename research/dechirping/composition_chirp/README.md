# Composition-chirp beta lab

This is the safe research area for recovered chord/chirp experiments. It is
deliberately separate from RP13, RP13E, Canoe, and LWeb integration. No wire
format, opcode, transport, or protocol behavior is changed here.

## Recovered experiment

The conversation export contains a ten-entry chord catalogue and a
Stravinsky chord-superposition experiment. This folder starts with **Augurs**
and includes **Petrushka** as a comparison fixture:

- Augurs: pitch classes `[3, 4, 7, 8, 10, 11]`.
- Petrushka: pitch classes `[0, 1, 4, 6, 7, 10]`.

The recovered ten-entry catalogue is preserved in the module: Petrushka,
Augurs, Tristan, Mystic, AccordResonance, WholeTone, Octatonic, ZCell,
Cluster, and Grandmother. The Grandmother interval walk is also retained as
`[11, 2, 9, 4, 7, 6, 5, 8, 3, 10, 1]`; its beta check confirms that the walk
visits all twelve pitch classes.

The base chirp is the quadratic-phase form already present in the recovered
`chirp/core.py`. For each pitch class `pc`, synthesis adds a frequency offset
`exp(2πi · (pc/12) · n)`; the sum is normalized by `sqrt(number_of_tones)`.
The readout multiplies by the conjugate base chirp, FFTs the result, and uses
parabolic peak interpolation. The reported pitch class is
`12 · interpolated_bin / N`, modulo 12. Peak errors use one-to-one assignment,
so a detected peak cannot satisfy multiple expected tones.

The baseline offset expression follows recovered canonical `chirp/chords.py`:
`exp(2πi · (pc/12) · n)`. The older extracted
`research/ghost-chirp/code/49_stravinsky_chord_simulation.py` instead uses
`exp(2πi · (pc/12) · n/N)`. These are not equivalent. The older extract is
preserved as a historical discrepancy; its matching `chirp_lm` context must
be recovered before deciding whether this represents a different
normalization or an error.

**N=512 is SF9** because `512 = 2^9`. With the recovered convention, this
means each pitch-class offset is a fraction of the full symbol bandwidth.
Absolute frequencies depend on the selected bandwidth; this beta fixture
reports normalized pitch classes and does not choose a radio bandwidth.

## Beta test results

Run from the repository root:

```sh
python -m unittest discover -s research/dechirping/composition_chirp -v
python research/dechirping/composition_chirp/augurs_beta.py
```

The deterministic beta suite checks all ten catalogue entries in both up- and down-chirp directions at N=512 / SF9, plus seeded complex-noise trials at 20 dB and 5 dB SNR. It also checks the tapered Augurs fixture, the Grandmother interval walk, acre arithmetic, and input validation.

Cluster and Grandmother currently share the same all-12-pitch-class set. The Grandmother ordered interval law is separate information; the set-only chord representation does not encode that order. A seeded 0 dB Cluster stress vector is deliberately expected to lose one tone badly. This records a detection limit rather than claiming a successful decode. These are **synthetic software tests**, not acoustic or RF captures and not proof of over-the-air performance.

## Lexicon note: induction and inducement

The recovered discussion distinguishes **induction** (the physical mechanism
that creates or carries the waveform) from **inducement** (the reason, address,
or payload that motivates sending it). This is retained as conceptual
vocabulary from the source conversation, not asserted as a new RF parameter
or protocol field.

## The acre calculation from the source discussion

The recovered discussion chose the side of a square with area one acre as the
length to treat as a wavelength:

- 1 acre = 43,560 ft².
- Square side = sqrt(43,560) ft = 208.7103 ft = **63.614907 m**.
- Using the ideal free-space relation `f = c / λ`, the fundamental is
  **4,712,613.301 Hz (about 4.713 MHz)**.
- Harmonic order `n`: `f_n = n · f_1`, `λ_n = side / n`.
- A 1 Hz free-space wavelength is 299,792,458 m, so this chosen fundamental
  is 4,712,613.301 times 1 Hz.

This is a mathematical/geometric convention: an acre is an area, not a
physical resonator. The square-root side is the selected length scale; no
claim is made that land of one acre naturally resonates at 4.713 MHz. The
calculation is kept alongside the chord experiment because both appeared in
the same source discussion, but they are distinct investigations.

## Provenance and next work

The recovered source package supplied `chirp/core.py`, `chirp/chords.py`,
the ten-chord catalogue, and the original Stravinsky simulation. The files in
this folder are a small, self-contained beta adaptation; they do not replace
the recovered source or claim that the historical `dechirping` catalogue
has been fully restored.

The Theodorus folder includes a cardinality-only comparison probe. A naive
modulo-12 fold maps 17 square indices onto 12 pitch classes and creates five
collision pairs: 1/13, 2/14, 3/15, 4/16, and 5/17. This proves only that direct
modulo-12 identification is lossy; it does not establish or reject a richer
mapping with extra coordinates, roles, or gap information.

The 17-step purpose/gap ladder, 12 pitch classes, and ordered Grandmother
interval walk remain distinct data structures. The full six alignments and
HELLO definition still need source recovery; no mapping or wire-field
interpretation is inferred from these tests.
