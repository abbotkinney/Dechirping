import unittest

import numpy as np

from augurs_beta import (
    AUGURS_PCS, CHORD_CATALOGUE, GRANDMOTHER_INTERVALS, PETRUSHKA_PCS,
    acre_length_harmonics, base_chirp, chord_chirp, matched_peak_errors,
    readout_pitch_classes, verify_grandmother_intervals,
)


class CompositionChirpBetaTests(unittest.TestCase):
    def test_base_chirp_has_constant_envelope(self):
        signal = base_chirp(512)
        self.assertTrue(np.allclose(np.abs(signal), 1.0, atol=1e-12))

    def test_augurs_round_trip_at_n512_sf9(self):
        peaks = readout_pitch_classes(chord_chirp(AUGURS_PCS, 512), count=6)
        self.assertLess(max(matched_peak_errors(AUGURS_PCS, peaks)), 0.08)

    def test_petrushka_round_trip_at_n512_sf9(self):
        peaks = readout_pitch_classes(chord_chirp(PETRUSHKA_PCS, 512), count=6)
        self.assertLess(max(matched_peak_errors(PETRUSHKA_PCS, peaks)), 0.08)

    def test_augurs_with_seeded_complex_noise_at_20db_snr(self):
        rng = np.random.default_rng(20261215)
        clean = chord_chirp(AUGURS_PCS, 512)
        signal_power = np.mean(np.abs(clean) ** 2)
        noise_power = signal_power / 100.0
        noise = (rng.normal(size=512) + 1j * rng.normal(size=512)) * np.sqrt(noise_power / 2)
        peaks = readout_pitch_classes(clean + noise, count=6)
        self.assertLess(max(matched_peak_errors(AUGURS_PCS, peaks)), 0.12)

    def test_tapered_augurs_requires_eight_peak_search_slots(self):
        # The taper intentionally weakens later-listed tones. Six strongest
        # local peaks can omit one weak tone; eight slots recover all six here.
        peaks = readout_pitch_classes(
            chord_chirp(AUGURS_PCS, 512, taper=True), count=8
        )
        self.assertLess(max(matched_peak_errors(AUGURS_PCS, peaks)), 0.12)

    def test_acre_square_side_and_harmonic_scaling(self):
        result = acre_length_harmonics(5)
        self.assertAlmostEqual(result["square_side_m"], 63.614907, places=5)
        self.assertEqual([row["order"] for row in result["harmonics"]], [1, 2, 3, 4, 5])
        self.assertAlmostEqual(
            result["harmonics"][1]["frequency_hz"],
            2 * result["fundamental_hz"],
        )
        self.assertAlmostEqual(result["fundamental_hz"], 4_712_613.301, places=2)

    def test_recovered_ten_chord_catalogue_is_present(self):
        self.assertEqual(len(CHORD_CATALOGUE), 10)
        self.assertEqual(CHORD_CATALOGUE["Augurs"], (3, 4, 7, 8, 10, 11))
        self.assertEqual(CHORD_CATALOGUE["Petrushka"], (0, 1, 4, 6, 7, 10))

    def test_grandmother_interval_walk_covers_all_twelve_pitch_classes(self):
        self.assertEqual(
            GRANDMOTHER_INTERVALS, (11, 2, 9, 4, 7, 6, 5, 8, 3, 10, 1)
        )
        self.assertTrue(verify_grandmother_intervals())

    def test_invalid_pitch_class_is_rejected(self):
        with self.assertRaises(ValueError):
            chord_chirp((12,), 512)


if __name__ == "__main__":
    unittest.main(verbosity=2)
