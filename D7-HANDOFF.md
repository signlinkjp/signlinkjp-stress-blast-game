# STRESS BLAST!! No.001-D7

Base: `e227b915` (D6, Build 102). This build keeps the rules, the 49 targets + Earth, the
score, the T-set of 17 items, the icon, the BGM/SFX design and the D5 performance
architecture. What changed is how the hand, the sky, the planet shatter and the spacecraft
look.

## Hand
The D2 pose had been made by rotating regions of the scan, which left the fingers reading
as tubes with no joints. D7 goes back to the raw scan (`assets/hand_scan_mesh.json`, Artec
3D, CC BY 3.0, 50,000 triangles) and rigs it properly:

- fingertips are found as the farthest geodesic vertex inside each digit band,
- each digit gets a centerline from cross-sections of the geodesic field and an
  MCP / PIP / DIP chain,
- the pose turns the whole digit at the knuckle, the middle and distal phalanges at their
  own joints, with weights that fade across every joint and across the web, plus adduction
  so the fingers sit like a relaxed hand instead of a splat,
- the result is mirrored, scaled into the app's layout box (fingertip at the origin, wrist
  at y = 250.8) and lightly smoothed.

Shading moved from per-vertex colours to a **fragment shader evaluated once per layout**
into the cached HDR textures (`src/hand-shader.glsl`). It draws subsurface warmth, GGX
specular, pores, finger wrinkles, knuckle blush, veins, and the nail plate with its free
edge and cuticle, all gated by masks measured offline:

| mask | how it is measured |
|---|---|
| `ao` | 16-direction point-cloud ray test over the dense scan |
| `nail` | the scan's own plates: distal, dorsal, smooth, fitted as an ellipse in the digit frame |
| `along` | normalised geodesic distance from the fingertip |
| `side` | how much the surface faces away from the palm |
| `crease` | rings at the knuckle and finger folds, dorsal side |

The bake runs at 1.7x the layout resolution and is composited with premultiplied alpha, so
the silhouette is anti-aliased and the pores survive the downscale. The wrist fades into
the dark instead of ending on a hard line. Per frame the hand is still one textured quad
with 50,000 reported triangles (`gpuInfo.handTriangles`).

Regenerate with `python3 tools/prepare_D7_hand.py --fallback` (writes
`assets/hand_d7_mesh.json`, `assets/hand_d7_meta.json`, `assets/hand_d7_fallback.png`).

## Deep space
`tools/prepare_D7_sky.py` generates `assets/sky_d7.jpg` (2048x1024, same size as D5 so the
20 MiB texture budget holds): domain-warped multi-octave emission nebulae in three colour
regions, dark dust lanes, a galactic band, granular stardust at three scales and 46 bright
stars with halos. The background shader samples it in three aspect-corrected layers (far /
mid / near) that drift at different speeds — real parallax instead of a stretched photo.

## Planet shatter
- Interiors: cooled basalt plus a molten seam network centred on the impact, a Fresnel rim
  on the cracked edges and a cooling factor that follows the fragment's flight.
- Crust: thin glowing cracks that fall off with distance from the impact, instead of the
  white web that used to cover the whole planet.
- Shockwaves: additive gradient rings with a chromatic inner ring, a bright leading edge
  and an impact flash; life 0.95 s.

## Spacecraft
`src/craft-mesh.js` builds a rocket (body, nose cone, three fins, nozzle, window band) and a
satellite (body, two solar panels, antenna, dish) from triangles. They are drawn inside the
scene pass with perspective and depth testing and a nozzle glow while the beam fires. The
old 2D overlay is used only by the canvas fallback, so `craftLayout` still holds five
entries.

## Performance
Same environment as D5 (software WebGL, 390x844, DPR1, qualityScale fixed at 1.0, seed 391,
`tools/benchmark_D5.py`, REPS=1):

| | idle fps | fire fps | draw calls idle / fire |
|---|---|---|---|
| D6 `e227b915` | 25.07 | 9.84 | 11 / 16-19 |
| D7 | **28.19** | **13.18** | 15 / 23-24 |

The adaptive resolution controller, the 3-pass composite and the 20 MiB texture budget are
unchanged. The hand bake is one-time per layout: `handBakeBytes` 969 KB at 390x844 / DPR2.

## Not done here
No IPA/APK was built and no device FPS was measured in this environment; `DEVICE_QA.md`
covers that. The canvas fallback shows the same pose as a baked sprite, but its shading is
the simple one (it is only used when WebGL is unavailable).
