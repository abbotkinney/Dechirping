"""Cardinality-only comparison, not a semantic crosswalk."""
from collections import defaultdict
import json
def compare_index_spaces():
 squares=list(range(1,18)); pcs=list(range(12)); folded=defaultdict(list)
 for k in squares: folded[k%12].append(k)
 collisions={str(pc):ks for pc,ks in folded.items() if len(ks)>1}
 return {"theodorus_square_indices":squares,"theodorus_count":len(squares),
 "musical_pitch_classes":pcs,"pitch_class_count":len(pcs),
 "naive_modulo_12_fold":{str(pc):ks for pc,ks in folded.items()},
 "collision_groups":collisions,"collision_count":sum(len(v)-1 for v in collisions.values()),
 "is_one_to_one":not collisions and len(squares)==len(pcs),
 "semantic_mapping_established":False,
 "interpretation":"A direct modulo-12 fold is many-to-one: square indices 1..17 cannot be identified with pitch classes 0..11 without losing anchor identity. This is a cardinality result only; it does not rule out a richer mapping with extra coordinates or roles."}
if __name__=="__main__": print(json.dumps(compare_index_spaces(),indent=2))
