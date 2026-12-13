# STRESS BLAST!! — handoff

- Repo root: this directory (STRESS BLAST!! 1.0.0, grown from the No.001-D5 package; the D5 originals stay untouched at `work/cosmic-release/d5/Cosmic_Release_No001D5`). `PACKAGE_SHA256.json` belongs to that original package, not to this tree.

## Build
`python3 tools/build.py` regenerates `index.html` (offline, everything embedded) and copies it into both native shells (`native/ios/StressBlast/index.html`, `native/android/app/src/main/assets/index.html`). Needs Python 3 and the bundled assets (ffmpeg only re-cuts the sounds). The 2048x1024 sky and atlas derivatives (`assets/sky_d5.jpg`, `assets/planet_atlas_d5.jpg`) are what the build embeds; the 4096x2048 originals (`sky_d3.jpg`, `planet_atlas.jpg`) are retained untouched.

## Tests and benchmarks (software WebGL environment)
This package was verified without a GPU: Chromium (Playwright's bundled build) in headless mode with ANGLE/SwiftShader. The runner needs the browser's system libraries on `LD_LIBRARY_PATH` in this container:

```
export LD_LIBRARY_PATH=/workspace/sysdeps/root/usr/lib/x86_64-linux-gnu   # or set CHROMIUM=/path/to/chrome
python3 test_D4_gpu.py
python3 test_D4_regression.py
python3 test_D4_layout.py
python3 test_D5_gpu.py
python3 test_D5_regression.py
python3 tools/benchmark_D5.py <D4>/index.html index.html evidence/D5_benchmark.json   # fixed resolution, REPS=3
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
