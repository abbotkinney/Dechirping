"""Experimental composition-chirp synthesis/readout and acre-length mapping.

Synthetic research fixture only. Pitch class pc is mapped to pc/12 of the
symbol bandwidth. With fs=B, the dechirped tone occupies pc*N/12 FFT bins.
"""
from __future__ import annotations

import numpy as np

C_M_S = 299_792_458.0
SQ_FT_PER_ACRE = 43_560.0
M_PER_FT = 0.3048

CHORD_CATALOGUE = {
    "Petrushka": (0, 1, 4, 6, 7, 10),
    "Augurs": (3, 4, 7, 8, 10, 11),
    "Tristan": (3, 5, 8, 11),
    "Mystic": (0, 2, 5, 6, 9, 10),
    "AccordResonance": (0, 4, 6, 7, 8, 10),
    "WholeTone": (0, 2, 4, 6, 8, 10),
    "Octatonic": (0, 1, 3, 4, 6, 7, 9, 10),
    "ZCell": (0, 1, 4, 5),
    "Cluster": tuple(range(12)),
    "Grandmother": tuple(range(12)),
}
AUGURS_PCS = CHORD_CATALOGUE["Augurs"]
PETRUSHKA_PCS = CHORD_CATALOGUE["Petrushka"]
GRANDMOTHER_INTERVALS = (11, 2, 9, 4, 7, 6, 5, 8, 3, 10, 1)


def verify_grandmother_intervals(intervals: tuple[int, ...] = GRANDMOTHER_INTERVALS) -> bool:
    """Return whether the interval walk visits all 12 pitch classes."""
    if len(intervals) != 11 or any(not 1 <= int(iv) <= 11 for iv in intervals):
        return False
    pcs = [0]
    for interval in intervals:
        pcs.append((pcs[-1] + interval) % 12)
    return set(pcs) == set(range(12))


def base_chirp(n_samples: int) -> np.ndarray:
    """Unit-magnitude quadratic-phase base chirp used by the recovered module."""
    n = np.arange(n_samples, dtype=np.float64)
    return np.exp(1j * (np.pi * n * n / n_samples - np.pi * n))


def chord_chirp(pitch_classes: tuple[int, ...], n_samples: int = 512,
                taper: bool = False) -> np.ndarray:
    """Sum bandwidth-offset chirps; optional 1/(index+1) amplitude taper."""
    if n_samples < 16:
        raise ValueError("n_samples must be >= 16")
    if not pitch_classes or any(not 0 <= int(pc) < 12 for pc in pitch_classes):
        raise ValueError("pitch_classes must be a non-empty set of integers 0..11")
    n = np.arange(n_samples, dtype=np.float64)
    base = base_chirp(n_samples)
    out = np.zeros(n_samples, dtype=np.complex128)
    for i, pc in enumerate(pitch_classes):
        amp = 1.0 / (i + 1) if taper else 1.0
        out += amp * base * np.exp(2j * np.pi * (pc / 12.0) * n)
    return out / np.sqrt(len(pitch_classes))


def readout_pitch_classes(signal: np.ndarray, count: int = 6) -> list[dict]:
    """Dechirp, FFT, and parabolically interpolate the strongest spectral peaks."""
    if signal.ndim != 1 or len(signal) < 16:
        raise ValueError("signal must be a one-dimensional array of >=16 samples")
    if not 1 <= count <= len(signal):
        raise ValueError("count must be between 1 and signal length")
    n_samples = len(signal)
    dechirped = signal * np.conj(base_chirp(n_samples))
    spectrum = np.abs(np.fft.fft(dechirped))
    peak_bins = np.argsort(spectrum)[-count:][::-1]
    peaks = []
    for k in peak_bins:
        y0 = spectrum[(k - 1) % n_samples]
        y1 = spectrum[k]
        y2 = spectrum[(k + 1) % n_samples]
        denom = y0 - 2.0 * y1 + y2
        delta = 0.5 * (y0 - y2) / denom if abs(denom) > 1e-12 else 0.0
        semitone = ((k + delta) / n_samples * 12.0) % 12.0
        peaks.append({"bin": int(k), "semitone": float(semitone),
                      "magnitude": float(y1)})
    return peaks


def matched_peak_errors(expected: tuple[int, ...], peaks: list[dict]) -> list[float]:
    """Circular pitch-class error for each expected tone against detected peaks."""
    recovered = [float(p["semitone"]) for p in peaks]
    return [
        min(abs(((r - e + 6.0) % 12.0) - 6.0) for r in recovered)
        for e in expected
    ]


def acre_length_harmonics(n_max: int = 5) -> dict:
    """Treat the square-acre side as wavelength in the ideal free-space model."""
    if n_max < 1:
        raise ValueError("n_max must be >= 1")
    side_m = float(np.sqrt(SQ_FT_PER_ACRE) * M_PER_FT)
    f1_hz = C_M_S / side_m
    return {
        "area_sq_ft": SQ_FT_PER_ACRE,
        "square_side_m": side_m,
        "fundamental_hz": f1_hz,
        "harmonics": [
            {"order": n, "frequency_hz": n * f1_hz,
             "wavelength_m": side_m / n}
            for n in range(1, n_max + 1)
        ],
        "one_hz_wavelength_m": C_M_S,
        "fundamental_to_1hz_ratio": f1_hz,
        "model": (
            "Ideal free-space wavelength relation using the square root of "
            "one acre as a chosen geometric length; not a measured acre resonance."
        ),
    }


if __name__ == "__main__":
    peaks = readout_pitch_classes(chord_chirp(AUGURS_PCS, 512), count=6)
    print("Augurs / N=512 recovered pitch classes:",
          [round(p["semitone"], 4) for p in peaks])
    print("Augurs maximum pitch-class error:",
          round(max(matched_peak_errors(AUGURS_PCS, peaks)), 6))
    print("Recovered chord catalogue entries:", len(CHORD_CATALOGUE))
    print("Grandmother interval walk covers all 12 pitch classes:",
          verify_grandmother_intervals())
    acre = acre_length_harmonics(5)
    print("Square-acre side (m):", round(acre["square_side_m"], 6))
    print("Square-acre wavelength fundamental (Hz):",
          round(acre["fundamental_hz"], 3))
