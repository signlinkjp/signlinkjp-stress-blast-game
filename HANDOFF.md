# STRESS BLAST!! — handoff

- Repo root: this directory (STRESS BLAST!! 1.0.0, grown from the No.001-D5 package; the D5 originals stay untouched at `work/cosmic-release/d5/Cosmic_Release_No001D5`). `PACKAGE_SHA256.json` belongs to that original package, not to this tree.

## Build
`python3 tools/build.py` regenerates `index.html` (offline, everything embedded) and copies it into both native shells (`native/ios/StressBlast/index.html`, `native/android/app/src/main/assets/index.html`). Needs Python 3 and the bundled assets (ffmpeg only re-cuts the sounds). The 2048x1024 sky and atlas derivatives (`assets/sky_d7.jpg`, `assets/planet_atlas_d5.jpg`) are what the build embeds; the 4096x2048 originals (`sky_d3.jpg`, `planet_atlas.jpg`) are retained untouched.

## What D7 changed (implementation summary)
- Hand: rebuilt from the raw Artec scan with a real digit rig (`tools/prepare_D7_hand.py`) — geodesic fingertip detection, MCP/PIP/DIP chains, smooth joint weights, then mirrored and scaled into the layout box (fingertip at the origin, wrist at y=250.8). The mesh keeps 50,000 triangles; the vertex record grew to 11 floats carrying `ao`, `nail`, `along`, `side`, `crease` measured offline.
- Hand shading: the cached bake is now a **fragment** shader (`src/hand-shader.glsl`) with SSS, GGX, pores, wrinkles, knuckle blush, veins, nail plate and cuticle, rendered at 1.7x the layout resolution and composited with premultiplied alpha, so the silhouette is anti-aliased.
- Sky: `tools/prepare_D7_sky.py` generates `assets/sky_d7.jpg` (2048x1024) procedurally; the background shader samples it in three aspect-corrected parallax layers.
- Planet shatter: cooled basalt interiors with impact-centred molten seams and rim glow; finer crust cracks; shockwave rings are additive gradients with a chromatic edge.
- Spacecraft: `src/craft-mesh.js` builds a rocket and a satellite in triangles; they are drawn in the scene pass with perspective and depth (`sceneCrafts`), and the 2D overlay remains only for the canvas fallback.
- Draw calls at fire: 16-19 (D6) -> 23-24 (D7); fixed-resolution software benchmark idle/fire goes 25.07/9.84 -> 28.19/13.18 fps.

## Tests and benchmarks (software WebGL environment)
This package was verified without a GPU: Chromium (Playwright's bundled build) in headless mode with ANGLE/SwiftShader. The runner needs the browser's system libraries on `LD_LIBRARY_PATH` in this container:

```
export LD_LIBRARY_PATH=/workspace/sysdeps/root/usr/lib/x86_64-linux-gnu   # or set CHROMIUM=/path/to/chrome
python3 test_D4_gpu.py
python3 test_D4_regression.py
python3 test_D4_layout.py
python3 test_D5_gpu.py
python3 test_D5_regression.py
python3 tools/benchmark_D5.py <previous>/index.html index.html evidence/D7_benchmark.json  # fixed resolution, REPS=1
python3 tools/prepare_D7_hand.py --fallback   # rebuild assets/hand_d7_mesh.json + fallback sprite
python3 tools/prepare_D7_sky.py               # rebuild assets/sky_d7.jpg
python3 tools/dynamic_compare.py                                                      # production adaptive mode
```

`tools/testenv.py` holds the launch flags (`--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`, headless). `CHROMIUM` overrides the binary, `HEADFUL=1` runs windowed under `xvfb-run -a` if a display is available.

## What D5 changed (implementation summary)
- Hand: D4's hand fragment shader ported to CPU (`src/hand-bake.js`) into per-vertex colour + energy arrays; the 50,000-triangle scan is rasterised once per layout into two small HDR textures and composited as one textured quad afterwards (recoil rotation applied in screen space).
- Composite: the full-screen charge-glow pass is folded into the composite (`postFx`); idle uses a glow-free `post`. Chain is scene -> bloom(1/4, 2 passes) -> screen instead of scene -> lit -> b1 -> b2 -> screen.
- Textures: 2048x1024 sky/atlas derivatives; GPU texture memory 68MiB -> 20MiB.
- JS: per-frame object/array allocation removed from the projection and particle paths.
- Adaptive resolution: frame-time EMA, 8-frame decisions, 14/24-frame cooldown after each resize, floor 0.55.

## Limits
- All numbers are software-rendered (SwiftShader). Real-device FPS, thermals, power, GPU memory, audio latency and haptics are unmeasured; use `DEVICE_QA.md`.
- At fixed qualityScale=1 idle averages ~49fps (median 16.7ms); the adaptive production path holds 60.0fps at 0.78 on this renderer.
- `gpuInfo.handTriangles` reports the 50,000-triangle hand mesh for D4-test compatibility; real re-bakes are `gpuInfo.handBakes`, bake triangles `gpuInfo.handBakeTriangles`, composites `gpuInfo.handQuadDraws`.
- No fresh APK/IPA was produced, and nothing was distributed.
