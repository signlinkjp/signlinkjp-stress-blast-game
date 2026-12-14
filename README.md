# STRESS BLAST!! — 1.0.0

Stress-relief toy: hold the screen to gather energy at your fingertip, release,
and a beam turns 49 fictional stars into light in about three seconds. Earth is
always protected and the score is a stage-math number, not a measurement. Fully
offline: one self-contained `index.html` (WebGL with a Canvas fallback) inside a
SwiftUI/WKWebView iOS shell and an Android WebView shell.

The performance work comes from No.001-D5 and is unchanged: the cached hand bake,
the three-pass composite (scene → bloom → screen), 20 MiB of GPU textures,
allocation-free frame JavaScript and the adaptive resolution controller. See
`STATUS.md` for the measured numbers and `HANDOFF.md` for the engineering notes.

## Build

```
python3 tools/build.py        # regenerates index.html and copies it into both shells
```

Needs Python 3 and Pillow. `ffmpeg` is used to re-cut the sound effects when it is
installed; without it the committed WAVs in `assets/audio/` are used as they are.

## Test

```
export LD_LIBRARY_PATH=/path/to/chromium-libs   # or set CHROMIUM=/path/to/chrome
python3 tools/ci_check.py     # 76 static checks: T-set markup, offline/security, icons, YAML
python3 test_t_set.py         # the 17-item T-set, screen by screen (canvas mode)
python3 test_D4_gpu.py        # 15 checks, GPU path
python3 test_D4_layout.py     # 6 checks, layout and native copies
python3 test_D5_gpu.py        # 19 checks, hand cache / 3 passes / texture budget
python3 test_D4_regression.py # 23 checks, canvas fallback
python3 test_D5_regression.py # 23 checks, canvas fallback + timers
python3 test_additions.py     # native bridge, baked assets, Earth texture
python3 tools/preview.py <dir>  # screenshots of every screen
```

`tools/testenv.py` holds the headless launch flags (`ANGLE`/SwiftShader).

## Icons

```
python3 tools/icons.py <source.jpg>
```

Writes the 18-entry iOS `AppIcon.appiconset`, the five Android `mipmap-*` buckets
(legacy + round), `assets/icon-{180,192,512,1024}.png` for the web build, and the
masked size sheet in `preview/`. The official artwork is a square JPEG, so the
marketing icon has no alpha.

## iOS / TestFlight

- `native/ios/project.yml` — XcodeGen definition: bundle `jp.signlink.StressBlast`,
  display name `STRESS BLAST!!`, version 1.0.0, Manual signing with the
  `STRESS BLAST App Store CI` profile, AppIcon catalog, dark status bar, both
  orientations, `ITSAppUsesNonExemptEncryption = NO`.
- `docs/ios-testflight.yml` (identical copy in `.github/workflows/`) — manual-only
  workflow: builds the HTML, runs the checks, generates the project with XcodeGen,
  archives, exports and uploads to TestFlight. Runner is `macos-26` because the
  upload is rejected below the iOS 26 SDK.
- Secrets are listed at the top of the workflow. The App Store Connect app record
  (My Apps → +) has to be created once in the web UI: name `STRESS BLAST!!`,
  Bundle ID `jp.signlink.StressBlast`, SKU `STRESSBLAST001`, primary language
  Japanese.

## T-set

Opening, home, settings, how to play, privacy policy, start button, BGM on/off and
volume, vibration, sound effects on/off and volume, Japanese/English, text size
(standard/large/extra large), a single adaptive quality mode, reduced effects, back and
settings on every screen, share, a way home from everywhere, and the contact
address `t.maks.ts@gmail.com`. `test_t_set.py` asserts all of them.

## Assets and licences

`licenses/ATTRIBUTION.md` and the in-app credits screen: planet textures (Solar
System Scope, CC BY 4.0), hand scan (Artec 3D, CC BY 3.0), sci-fi sounds (Kenney,
CC0 1.0). `PACKAGE_SHA256.json` is the checksum of the original No.001-D5 delivery
package and is kept for provenance only.

## D5-R1 immersion update
Pro selector/badge and play hint intentionally removed; HUD and Earth text hidden for the full shot. Procedural ambient BGM, seven beam hues, randomized targets, smaller right/left edge hand, three rockets/two satellites. Rebuild HTML via tools/build.py before distribution. See D5-R1-HANDOFF.md.

## No.001-D6
Charge and fire hide all in-app text and navigation. Six randomized sky compositions from the existing atlas; larger rocket/satellite overlays; bounded randomized fictional score (7s: 700–800 million, max 2 billion); distance-based chain reactions, cooling and shrinking fragments. See D6-HANDOFF.md. Regenerate native HTML via tools/build.py before distribution.
