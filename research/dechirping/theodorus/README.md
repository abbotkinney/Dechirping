# Theodorus / pitch-class index-space comparison

This experiment is a **cardinality and collision probe**, not a semantic
crosswalk.

The preserved Theodorus marker has square indices 1 through 17. The chord
catalogue uses pitch classes 0 through 11. A naive modulo-12 fold creates
five collision pairs:

- 1 and 13 -> pitch class 1
- 2 and 14 -> pitch class 2
- 3 and 15 -> pitch class 3
- 4 and 16 -> pitch class 4
- 5 and 17 -> pitch class 5

Therefore, direct modulo-12 identification cannot preserve all 17 anchor
identities. This does **not** rule out a richer relationship carrying extra
coordinates, purpose roles, or gap values.

The probe returns `semantic_mapping_established: false`. It does not map
square indices to pitch classes, and it does not interpret `gap_units` as
semitone intervals. The six-alignment and HELLO definitions are not present in
the source marker and remain open recovery tasks.

Run:

```sh
python research/dechirping/theodorus/compare_index_spaces.py
python -m unittest discover -s research/dechirping/theodorus -v
```
