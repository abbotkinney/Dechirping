import unittest
from compare_index_spaces import compare_index_spaces
class TheodorusIndexSpaceTests(unittest.TestCase):
 def test_cardinalities(self):
  r=compare_index_spaces(); self.assertEqual(r["theodorus_count"],17); self.assertEqual(r["pitch_class_count"],12)
 def test_modulo_twelve_collision_pairs(self):
  r=compare_index_spaces()
  self.assertEqual(r["collision_count"],5)
  self.assertEqual(r["collision_groups"],{"1":[1,13],"2":[2,14],"3":[3,15],"4":[4,16],"5":[5,17]})
  self.assertFalse(r["is_one_to_one"])
 def test_no_semantic_mapping_claimed(self):
  self.assertFalse(compare_index_spaces()["semantic_mapping_established"])
if __name__=="__main__": unittest.main(verbosity=2)
