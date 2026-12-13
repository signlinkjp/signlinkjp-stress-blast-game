# D3 acquisition and provenance
No new external source files acquired. HTTPS host resolution was unavailable (evidence/D3_acquisition.log). Candidate archives, not downloaded/cleared individual assets:
- ESO image archive https://www.eso.org/public/images/ ; attribution terms https://www.hq.eso.org/public/copyright/ ; candidate https://www.hq.eso.org/public/images/eso1705a/ . Individual credit and exceptions must be checked before integration.
- NASA media usage https://www.nasa.gov/nasa-brand-center/images-and-media/ ; third-party copyrights and endorsement restrictions must be checked per asset.
- Kenney Impact Sounds https://kenney.nl/assets/impact-sounds (CC0 per publisher), not acquired.
- `assets/sky_d3_8k.jpg` (8192×4096) and `assets/sky_d3.jpg` (4096×2048): artistic procedural derivatives of bundled Solar System Scope `galaxy.jpg` (CC BY 4.0), upscaled 4K original plus generated cloud and fine noise. Not native 8K astronomical photography. Reproduce via tools/prepare_D3_sky.py.
- Added runtime mono WAV conversions of existing CC0 Kenney samples: surge=forceField_004.ogg, shatter=explosionCrunch_001.ogg, plasma=laserLarge_004.ogg. Existing 9 retained. 73 source OGG headers probed via ffprobe; no claim of subjective audition of all.
- Hand geometry is the inherited Artec scan derivative CC BY 3.0, with procedural nail/roughness shading and tip-anchored deformation. No photographic skin map or skeletal skinning created.
