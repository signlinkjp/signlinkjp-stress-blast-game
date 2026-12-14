"""Fixed-resolution D4-vs-D5 comparison (390x844, DPR1, qualityScale=1, seed 391).

Usage: python tools/benchmark_D5.py <BASE/index.html> <D5/index.html> evidence/D5_benchmark.json
Environment: CHROMIUM (browser path), REPS (default 2), RESUME=1 to resume an interrupted file.
The adaptive controller is disabled so the comparison runs at a fixed quality scale.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, sys, statistics, math, os

paths = [Path(x).resolve() for x in sys.argv[1:3]]
out = Path(sys.argv[3])
results = json.loads(out.read_text()) if os.environ.get('RESUME') and out.exists() else {}
CHROME = os.environ.get('CHROMIUM')


def stats(a):
    t = sorted(x['dt'] for x in a); n = len(t)
    if not n:
        return {}
    return {'samples': n, 'meanFps': round(1000 / statistics.mean(t), 2), 'medianMs': round(statistics.median(t), 2),
            'p95Ms': round(t[math.ceil(n * .95) - 1], 2), 'p99Ms': round(t[math.ceil(n * .99) - 1], 2),
            'drawCallsMedian': statistics.median(x['calls'] for x in a), 'drawCallsMax': max(x['calls'] for x in a),
            'fracturesMax': max(x['fractures'] for x in a), 'instancedFracturesMax': max(x['batch'] for x in a)}


def prep(path):
    html = path.read_text()
    for a, b in [('if(slowFrames>', 'if(false&&slowFrames>'), ('if(fastFrames>', 'if(false&&fastFrames>'),
                 ('if(adaptCooldown===0&&adaptFrames>=8)', 'if(false&&adaptCooldown===0&&adaptFrames>=8)')]:
        html = html.replace(a, b)
    return html.replace('<script>', '<script>let d4Seed=391;Math.random=()=>{d4Seed=(Math.imul(d4Seed,1664525)+1013904223)>>>0;return d4Seed/4294967296};', 1)


with sync_playwright() as p:
    launch = {'headless': True, 'args': ['--no-sandbox', '--disable-gpu-sandbox', '--use-gl=angle',
                                        '--use-angle=swiftshader', '--enable-unsafe-swiftshader']}
    if CHROME:
        launch['executable_path'] = CHROME
    b = p.chromium.launch(**launch)
    for label, path in [('D4', paths[0]), ('D5', paths[1])]:
        runs = results.get(label, [])
        for rep in range(len(runs), int(os.environ.get('REPS', '2'))):
            page = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.set_content(prep(path), wait_until='domcontentloaded')
            page.wait_for_timeout(400)
            page.evaluate("if(screen==='opening')show('home')")
            page.click('#start')
            page.wait_for_function('gpuInfo.textureCount===4&&audioDiagnostics.sampleReady===Object.keys(C_ASSETS.audio).length', timeout=60000)
            page.evaluate('qualityScale=1;resize()')
            page.wait_for_timeout(700)
            meta = page.evaluate("""()=>({renderer:gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),
              resolution:[canvas.width,canvas.height],qualityScale,textureBytes:gpuInfo.textureBytes??null,
              targetBytes:gpuInfo.targetBytes??null,atlasFallbackAllocated:atlasPixels!==null,
              passes:gpuInfo.passes??null,handBakeMode:gpuInfo.handBakeMode??null,handBakeBytes:gpuInfo.handBakeBytes??null})""")
            assert meta['resolution'] == [390, 844], meta
            raw = page.evaluate('''async()=>{async function measure(which,ms){return new Promise(resolve=>{let rows=[],prev=null,start=performance.now();
            function tick(now){if(now-start>=ms){resolve(rows);return}if(prev!==null&&phase===which)rows.push({dt:now-prev,calls:gpuInfo.drawCalls,fractures:gpuInfo.fracturedPlanets,batch:gpuInfo.instancedFractures||0});prev=now;requestAnimationFrame(tick)}requestAnimationFrame(tick)})}
            let idle=await measure('idle',2500);begin(performance.now()-800,'benchmark');fire(performance.now());let fireFrames=await measure('fire',2200);
            return {idle,fire:fireFrames,heap:performance.memory?.usedJSHeapSize??null}}''')
            run = {'meta': meta, 'idle': stats(raw['idle']), 'fire': stats(raw['fire']), 'heap': raw['heap'],
                   'raw': raw, 'errors': errors}
            runs.append(run)
            print(label, rep + 1, run['idle'], run['fire'], flush=True)
            page.close()
            results[label] = runs
            out.write_text(json.dumps(results, indent=2))
    b.close()
out.write_text(json.dumps(results, indent=2))
