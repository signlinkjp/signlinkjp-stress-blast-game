"""Capture the play screen (idle / charge / fire) and a hand close-up for review.

  python3 tools/capture_shots.py <index.html> <out_dir> <prefix> [dpr]

Software WebGL, 390x844, deterministic planet layout (seed 391, the same override
tools/benchmark_D5.py uses) so two builds can be compared pixel by pixel.
"""
from pathlib import Path
import json
import os
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

src = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
prefix = sys.argv[3] if len(sys.argv) > 3 else 'shot'
dpr = int(sys.argv[4]) if len(sys.argv) > 4 else 2
out.mkdir(parents=True, exist_ok=True)


def prep(path):
    html = path.read_text()
    # the adaptive controller would drop the resolution on software WebGL, which makes the
    # shots blurry and useless for comparing hand shapes: pin it at 1.0 like benchmark_D5.py
    for a, b in [('if(slowFrames>', 'if(false&&slowFrames>'), ('if(fastFrames>', 'if(false&&fastFrames>'),
                 ('if(adaptCooldown===0&&adaptFrames>=8)', 'if(false&&adaptCooldown===0&&adaptFrames>=8)')]:
        html = html.replace(a, b)
    html = html.replace('<script>', '<script>let capSeed=391;Math.random=()=>{capSeed=(Math.imul(capSeed,1664525)+1013904223)>>>0;return capSeed/4294967296};', 1)
    return html


with sync_playwright() as p:
    launch = {'headless': True, 'args': ['--no-sandbox', '--disable-gpu-sandbox', '--use-gl=angle',
                                        '--use-angle=swiftshader', '--enable-unsafe-swiftshader']}
    if os.environ.get('CHROMIUM'):
        launch['executable_path'] = os.environ['CHROMIUM']
    b = p.chromium.launch(**launch)
    page = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=dpr)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content(prep(src), wait_until='domcontentloaded')
    page.wait_for_timeout(600)
    page.evaluate("if(screen==='opening')show('home')")
    page.click('#start')
    page.wait_for_function('gpuInfo.textureCount===4&&audioDiagnostics.sampleReady===Object.keys(C_ASSETS.audio).length', timeout=90000)
    page.evaluate('qualityScale=1;resize()')
    page.wait_for_timeout(1600)

    def shot(name):
        path = out / f'{prefix}_{name}.png'
        page.screenshot(path=str(path))
        print('saved', path, flush=True)
        return path

    shot('idle')
    page.mouse.move(195, 420)
    page.mouse.down()
    page.wait_for_timeout(1500)
    shot('charge')
    page.mouse.up()
    page.wait_for_timeout(380)
    shot('fire')
    page.wait_for_timeout(2600)
    shot('result')
    page.wait_for_selector('#result.show', timeout=12000)
    page.wait_for_timeout(400)
    shot('result_final')
    meta = page.evaluate("""()=>({renderer:app.dataset.renderer,handRenderer:app.dataset.handRenderer,
      resolution:[canvas.width,canvas.height],qualityScale,handBakeMode:gpuInfo.handBakeMode,
      handBakeBytes:gpuInfo.handBakeBytes,handTriangles:gpuInfo.handTriangles,
      handBakes:gpuInfo.handBakes,drawCalls:gpuInfo.drawCalls,passes:gpuInfo.passes,
      errors:gpuInfo.errors})""")
    print(json.dumps({'meta': meta, 'pageerrors': errors}, indent=2))

    # close-up of the hand for review (1:1 pixels, then 2x for the eye)
    idle = Image.open(out / f'{prefix}_idle.png').convert('RGB')
    w, h = idle.size
    box = (int(w * .40), int(h * .74), w, h)
    crop = idle.crop(box)
    crop = crop.resize((crop.width * 2, crop.height * 2), Image.LANCZOS)
    crop.save(out / f'{prefix}_hand_closeup.png')
    print('saved', out / f'{prefix}_hand_closeup.png')
    b.close()
