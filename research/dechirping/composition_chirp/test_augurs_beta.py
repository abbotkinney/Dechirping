import unittest
import numpy as np
from augurs_beta import CHORD_CATALOGUE,GRANDMOTHER_INTERVALS,acre_length_harmonics,base_chirp,chord_chirp,matched_peak_errors,readout_pitch_classes,verify_grandmother_intervals
class CompositionChirpBetaTests(unittest.TestCase):
 def test_base_chirp_constant_envelope_both_directions(self):
  for up in (True,False): self.assertTrue(np.allclose(np.abs(base_chirp(512,up)),1.0,atol=1e-12))
 def test_all_ten_chords_round_trip_up_at_n512_sf9(self):
  self.assertEqual(len(CHORD_CATALOGUE),10)
  for name,pcs in CHORD_CATALOGUE.items():
   with self.subTest(chord=name):
    peaks=readout_pitch_classes(chord_chirp(pcs,512),len(pcs))
    self.assertLess(max(matched_peak_errors(pcs,peaks)),0.08)
 def test_all_ten_chords_round_trip_down(self):
  for name,pcs in CHORD_CATALOGUE.items():
   with self.subTest(chord=name):
    peaks=readout_pitch_classes(chord_chirp(pcs,512,up=False),len(pcs),up=False)
    self.assertLess(max(matched_peak_errors(pcs,peaks)),0.08)
 def test_all_ten_chords_seeded_noise_20db_and_5db(self):
  for snr in (20,5):
   for i,(name,pcs) in enumerate(CHORD_CATALOGUE.items()):
    with self.subTest(chord=name,snr_db=snr):
     rng=np.random.default_rng(20261215+i+snr*100); clean=chord_chirp(pcs,512)
     power=np.mean(np.abs(clean)**2); npower=power/(10.0**(snr/10.0))
     noise=(rng.normal(size=512)+1j*rng.normal(size=512))*np.sqrt(npower/2)
     peaks=readout_pitch_classes(clean+noise,len(pcs))
     self.assertLess(max(matched_peak_errors(pcs,peaks)),0.08)
 def test_cluster_zero_db_stress_vector_records_detection_limit(self):
  pcs=CHORD_CATALOGUE["Cluster"]; rng=np.random.default_rng(20261215+8)
  clean=chord_chirp(pcs,512); power=np.mean(np.abs(clean)**2)
  noise=(rng.normal(size=512)+1j*rng.normal(size=512))*np.sqrt(power/2)
  peaks=readout_pitch_classes(clean+noise,len(pcs))
  self.assertGreater(max(matched_peak_errors(pcs,peaks)),5.0)
 def test_cluster_and_grandmother_same_set_but_ordered_law_is_separate(self):
  self.assertEqual(CHORD_CATALOGUE["Cluster"],CHORD_CATALOGUE["Grandmother"])
  self.assertTrue(verify_grandmother_intervals())
 def test_tapered_augurs_eight_peak_search(self):
  pcs=CHORD_CATALOGUE["Augurs"]; peaks=readout_pitch_classes(chord_chirp(pcs,512,taper=True),8)
  self.assertLess(max(matched_peak_errors(pcs,peaks)),0.12)
 def test_grandmother_interval_walk(self):
  self.assertEqual(GRANDMOTHER_INTERVALS,(11,2,9,4,7,6,5,8,3,10,1))
  self.assertTrue(verify_grandmother_intervals())
 def test_acre_geometry(self):
  r=acre_length_harmonics(5)
  self.assertAlmostEqual(r["square_side_m"],63.614907,places=5)
  self.assertAlmostEqual(r["fundamental_hz"],4712613.301,places=2)
  self.assertEqual([x["order"] for x in r["harmonics"]],[1,2,3,4,5])
 def test_invalid_inputs(self):
  with self.assertRaises(ValueError): chord_chirp((12,),512)
  with self.assertRaises(ValueError): chord_chirp((1,),8)
  with self.assertRaises(ValueError): acre_length_harmonics(0)
if __name__=="__main__": unittest.main(verbosity=2)
