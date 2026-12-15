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

The base chirp is the quadratic-phase form already present in the recovered
`chirp/core.py`. For each pitch class `pc`, synthesis adds a frequency offset
`exp(2πi · (pc/12) · n)`; the sum is normalized by `sqrt(number_of_tones)`.
The readout multiplies by the conjugate base chirp, FFTs the result, and uses
parabolic peak interpolation. The reported pitch class is
`12 · interpolated_bin / N`, modulo 12.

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

The deterministic beta suite checks:
- constant envelope of the base chirp;
- Augurs and Petrushka synthetic readout at N=512 / SF9;
- Augurs readout with seeded complex noise at 20 dB SNR;
- the optional amplitude taper;
- acre-length arithmetic and harmonic scaling;
- invalid pitch-class rejection.

These are **synthetic software tests**, not acoustic or RF captures and not
proof of over-the-air performance. The taper test deliberately searches eight
peaks: when amplitudes are tapered, the six strongest local maxima can omit a
weak chord tone. That limitation is recorded rather than hidden.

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

Next research additions should preserve the source's other chord sets,
Grandmother interval sequence, and the Theodorus purpose/gap ladder as
separate experiment records. Do not combine their indexing rules until their
relationship has been explicitly tested and recorded.
