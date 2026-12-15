#!/usr/bin/env python3
"""Educational P4/Frank matched-filter and FMCW range-Doppler simulation.

Dependencies: numpy, matplotlib
Run: python research/dechirping/simulate_chirps.py
"""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt


def matched_filter_autocorrelation(sequence: np.ndarray) -> np.ndarray:
    """Return normalized aperiodic autocorrelation (lags -(N-1)..N-1)."""
    sequence = np.asarray(sequence, dtype=np.complex128)
    return np.correlate(sequence, sequence, mode="full") / np.vdot(sequence, sequence).real


def polyphase_sequences(order: int = 16) -> tuple[np.ndarray, np.ndarray]:
    """Build zero-based P4 and Frank sequences; Frank length is order**2."""
    n_total = order * order
    n = np.arange(n_total)
    p4_phase = (np.pi / n_total) * n**2 - np.pi * n
    p4 = np.exp(1j * p4_phase)

    p, q = np.meshgrid(np.arange(order), np.arange(order), indexing="ij")
    frank_phase = (2.0 * np.pi / order) * (p * q)
    frank = np.exp(1j * frank_phase.ravel())
    return p4, frank


def simulate_fmcw() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (range_axis_m, velocity_axis_mps, range_doppler_db)."""
    rng = np.random.default_rng(7)
    c = 299_792_458.0
    fc = 77e9
    bandwidth = 150e6
    chirp_duration = 40e-6
    slope = bandwidth / chirp_duration
    sample_rate = 10e6
    n_fast = int(round(sample_rate * chirp_duration))
    n_slow = 64
    t_fast = np.arange(n_fast) / sample_rate
    t_slow = np.arange(n_slow) * chirp_duration

    # (initial range m, radial velocity m/s, complex amplitude)
    targets = [(45.0, 18.0, 1.0), (110.0, -24.0, 0.8)]
    beat = np.zeros((n_slow, n_fast), dtype=np.complex128)

    for slow_idx, slow_time in enumerate(t_slow):
        for initial_range, velocity, amplitude in targets:
            range_now = initial_range + velocity * slow_time
            delay = 2.0 * range_now / c
            # Dechirped complex-baseband phase for a delayed LFM echo.
            # The carrier-delay term evolves across sweeps and supplies Doppler.
            phase = 2.0 * np.pi * (
                fc * delay + slope * delay * t_fast - 0.5 * slope * delay**2
            )
            beat[slow_idx] += amplitude * np.exp(1j * phase)

    noise = 0.12 * (
        rng.standard_normal(beat.shape) + 1j * rng.standard_normal(beat.shape)
    )
    beat += noise

    fast_window = np.hanning(n_fast)
    slow_window = np.hanning(n_slow)
    range_fft = np.fft.fft(beat * fast_window[None, :], axis=1)
    rd = np.fft.fftshift(
        np.fft.fft(range_fft * slow_window[:, None], axis=0), axes=0
    )

    # Positive beat frequencies occupy the first half of the complex FFT.
    positive_bins = slice(0, n_fast // 2)
    beat_freq = np.fft.fftfreq(n_fast, d=1.0 / sample_rate)[positive_bins]
    range_axis = c * beat_freq / (2.0 * slope)

    doppler_freq = np.fft.fftshift(np.fft.fftfreq(n_slow, d=chirp_duration))
    velocity_axis = doppler_freq * c / (2.0 * fc)

    magnitude = np.abs(rd[:, positive_bins])
    rd_db = 20.0 * np.log10(magnitude / (magnitude.max() + 1e-12) + 1e-12)
    return range_axis, velocity_axis, rd_db


def main() -> None:
    p4, frank = polyphase_sequences(order=16)
    p4_corr = np.abs(matched_filter_autocorrelation(p4))
    frank_corr = np.abs(matched_filter_autocorrelation(frank))
    lags = np.arange(-(len(p4) - 1), len(p4))

    ranges, velocities, rd_db = simulate_fmcw()

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    axes[0].plot(lags, 20 * np.log10(p4_corr + 1e-6), label="P4 (N=256)", lw=1.2)
    axes[0].plot(lags, 20 * np.log10(frank_corr + 1e-6),
                 label="Frank (N=256)", lw=1.2, alpha=0.85)
    axes[0].set_title("Aperiodic matched-filter autocorrelation")
    axes[0].set_xlabel("Delay lag (chips)")
    axes[0].set_ylabel("Normalized magnitude (dB)")
    axes[0].set_ylim(-50, 2)
    axes[0].grid(True, alpha=0.3)
    axes[0].legend()

    image = axes[1].imshow(
        rd_db,
        aspect="auto",
        origin="lower",
        extent=[ranges[0], ranges[-1], velocities[0], velocities[-1]],
        cmap="inferno",
        vmin=-45,
        vmax=0,
    )
    axes[1].set_title("Synthetic FMCW range-Doppler map")
    axes[1].set_xlabel("Approximate range (m)")
    axes[1].set_ylabel("Radial velocity (m/s)")
    fig.colorbar(image, ax=axes[1], label="Relative magnitude (dB)")
    fig.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
