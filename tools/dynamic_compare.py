"""Production-mode (adaptive resolution) comparison: settle, then measure the steady window."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, statistics, sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2] / 'd4' / 'Cosmic_Release_No001D4' / 'index.html'
CFG = {'D4': str(BASE), 'D5': str(HERE.parent / 'index.html')}
out = HERE.parent / 'evidence' / 'D5_dynamic.json'
res = {}


def prep(p):
    h = Path(p).read_text()
    return h.replace('<script>', '<script>let d4Seed=391;Math.random=()=>{d4Seed=(Math.imul(d4Seed,1664525)+1013904223)>>>0;return d4Seed/4294967296};', 1)


with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-gpu-sandbox', '--use-gl=angle',
                                               '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    for label, path in CFG.items():
        page = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
        errs = []
        page.on('pageerror', lambda e: errs.append(str(e)))
        page.set_content(prep(path), wait_until='domcontentloaded')
        page.wait_for_timeout(400)
        page.evaluate("if(screen==='opening')show('home')")
        page.click('#start')
        page.wait_for_function('gpuInfo.textureCount===4&&audioDiagnostics.sampleReady===Object.keys(C_ASSETS.audio).length', timeout=60000)
        trace = []
        for i in range(20):
            page.wait_for_timeout(1000)
            trace.append(page.evaluate('({q:+qualityScale.toFixed(2),fps:Math.round(CosmicMetrics().meanFps*10)/10,res:[canvas.width,canvas.height]})'))
        rows = page.evaluate('''async()=>{let rows=[],prev=null,start=performance.now();
        await new Promise(r=>{function tick(now){if(now-start>=3000){r();return}if(prev!==null)rows.push(now-prev);prev=now;requestAnimationFrame(tick)}requestAnimationFrame(tick)});return rows}''')
        rows.sort(); n = len(rows)
        res[label] = {'trace': trace, 'steady': {'n': n, 'fps': round(1000 / statistics.mean(rows), 1),
                                                 'medianMs': rows[n // 2], 'p95Ms': rows[int(n * .95)], 'p99Ms': rows[int(n * .99)],
                                                 'qualityScale': page.evaluate('qualityScale'), 'resolution': page.evaluate('[canvas.width,canvas.height]')},
                      'errors': errs[:3]}
        print(label, res[label]['steady'], flush=True)
        page.close()
    b.close()
out.write_text(json.dumps(res, ensure_ascii=False, indent=2))
print('wrote', out)
