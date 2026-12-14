# Third-party materials / 2026-12-13

## Planet maps
Planet textures by **Solar System Scope**, https://www.solarsystemscope.com/textures/ — **CC BY 4.0**, https://creativecommons.org/licenses/by/4.0/ .
16 downloaded original files. 14 are >=4096 pixels wide, including 10 >=8192 wide (ring is 8192×500, not a full 8K frame). Actual dimensions are in asset-manifest.json. Some filenames begin “8k” but contain 4096×2048 images. Maps are artist-adjusted composites with some fictional gap-fill, not unaltered scientific imagery.
Changes: resized, square atlas tiles, shader mapping, Earth orthographic rendering. Runtime uses a 4096×2048 atlas (1024×1024 per sphere), 4096×2048 galaxy, 2048×1024 clouds/night. Original 8K images are retained for future quality tiers; they are not all simultaneously rendered at 8K on phones.

## Scanned hand
**Hand by Artec 3D / Artec Group inc.**, https://www.artec3d.com/3d-models/hand .
Archive license: **CC BY 3.0 Unported**, https://creativecommons.org/licenses/by/3.0/ . Full supplied license is Artec-archive-CC-BY-3.0.txt. The current page links CC BY 4.0; this package retains and follows the archive's supplied 3.0 notice. Both allow commercial use with attribution; no claim of endorsement.
Original download: https://prod-cdn.artec3d.com/content-hub-3dmodels/hand-ply.7z?VersionId=dpiGMk34fv5g.2GjC3Ug__Rwflh3B12W
Changes: 800,000 triangles decimated to 50,000; orientation/scale adjustment; procedural skin material; left-hand mirror; GLB export and GPU-ready embedded geometry. One real scan generates two handed versions; not two independent scans. No photograph texture, rig, or animation was supplied in PLY. No claim of anatomical or photographic perfection.

## Audio
**Sci-Fi Sounds by Kenney**, https://kenney.nl/assets/sci-fi-sounds , author upload https://opengameart.org/content/sci-fi-sounds . **CC0 1.0**, https://creativecommons.org/publicdomain/zero/1.0/ . Full supplied notice is Kenney-CC0.txt.
73 OGG files actually extracted. Three runtime WAV derivatives (source names in manifest) are mono 48kHz, length-limited, then routed through HRTF and cinematic reverb. Runtime oscillator/noise layers from B retained. These are cinematic sound effects; not natural vacuum acoustics or cinema-certified mastering.

## Audio — beam pack supplied by the app owner (2026-12-14)
Seven cues from the owner's own 20-file pack (`stress-blast-sfx-pack-2026-12-14.zip`) are bundled:
cannon_charge, cannon_fire, cannon_fire2, cannon_blast, laser, beam_gun, thunder. Changes: mono 44.1 kHz,
96 kbps MP3, length-limited to 1.3-2.6 s with a fade-out. The remaining 14 files are not shipped.
The owner supplied them for this app; no third-party attribution is recorded with the pack.

## Inherited B assets and project code
The B source and its generated hand/nebula/Earth assets are preserved for fallback/history. B README identifies these as project-created, but contains no standalone explicit redistribution license. They have not been falsely relabeled CC0. New code was authored for this requested project. Third-party licenses above remain applicable to their materials and derivatives.

## Acquisition evidence
Checksums, dimensions, source links and transformations are in asset-manifest.json. Failed URLs are separately recorded in acquisition-failures.json; no failed or HTML-masquerading-as-binary download is counted as an acquired asset. Credits also appear in the app settings.

## No.001-D
Six additional WAV derivatives from the already acquired Kenney CC0 pack; nine runtime samples total. See D-audio-derivatives.json. The existing planet atlas is additionally used for Canvas fallback. No new external assets were acquired.

## No.001-D2 derivatives
`hand_d2_mesh.json`, `hand_d2_fallback.png`, `hand_d2_pose.json`: Artec scan derivative (CC BY 3.0), joint-weighted pose, dorsal view, reoriented and baked. No photographic skin texture or skeleton acquired. `sky_d2.jpg`: existing Solar System Scope galaxy map (CC BY 4.0) blended with a locally generated procedural nebula at 4096×2048; no new external material. Existing originals retained. Regeneration: `python tools/prepare_D2_assets.py`.

## No.001-D7 derivatives
`hand_d7_mesh.json` (50,000 triangles) and `hand_d7_fallback.png`: the same Artec 3D hand scan (CC BY 3.0) re-rigged with MCP/PIP/DIP chains, posed, mirrored and scaled; per-vertex ambient occlusion, nail, along/side/crease masks are computed here, and the skin shading is procedural (no photographic skin texture, no skeleton acquired). `sky_d7.jpg`: generated entirely by `tools/prepare_D7_sky.py` (procedural value noise, dust lanes, stars) — no new external imagery; the D2 sky was a derivative of the Solar System Scope galaxy map (CC BY 4.0), which is still credited in the app. Spacecraft are built from triangles in `src/craft-mesh.js`. No new downloads.

## No.001-D3
See D3-acquisition.md. Solar System Scope sky derivatives, Artec scan material adjustments, three Kenney CC0 runtime conversions; no new external downloads.
