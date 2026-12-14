# STRESS BLAST!! No.001-D6
Base: e227b9151dddd5d31946890a32657310196a52c6 (main merge of D5-R1).
- HUD/labels invisible and inert during charge and fire; restored idle/result. OS status bar is separate.
- Six nonrepeating sky profiles (existing atlas, randomized crop/rotation/tint), shared with Canvas fallback. No new external assets.
- Rocket/satellite geometry retained, size increased from .43–1.08 to .90–1.55; silhouette and solar panel outline improved. 3 rockets/2 satellites maximum, occlusion still respected.
- Score random within floor-second band, max 2 billion. 7 seconds 700,000,000–800,000,000; 19–20 sec 1.9–2.0 billion; 0ms 0. Score is a fictional display value, not medical.
- Chain timing by distance to selected target using existing sound/haptic cues; localized flash, expanding rings, smaller hot fragments cool and dissolve. Keep reduced mode, 49 targets, Earth protection, 20s and 3s timers.
- GPU: same 2 background samples, 3-pass pipeline, existing instancing and texture budget; extra fragment grain and bounded particles need profiling.
Build: python3 tools/build.py; python3 tools/ci_check.py; python3 test_t_set.py; python3 test_D5R1_immersion.py; python3 test_D5_regression.py; python3 test_D5_gpu.py; python3 test_D6.py. Native builds/real screenshots not yet run in this session. No new game features or main merge.
