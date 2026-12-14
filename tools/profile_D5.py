"""D5 bottleneck profiling: ablate one stage at a time and report idle frame time.

Run from the package root: python3 tools/profile_D5.py [variant ...]
Each variant rewrites index.html in memory (the file on disk is untouched). Frame times are
measured uncapped (--disable-frame-rate-limit) so differences are not quantised to 16.7ms.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import statistics, sys

ROOT = Path(__file__).resolve().parents[1]
SRC = (ROOT / 'index.html').read_text()
V = {
    'base': [],
    'no_planets': [("if(instPlanet){for(let i=2;i>=0;i--)", "if(0){for(let i=2;i>=0;i--)")],
    'no_bg': [("bind(scene);use(bg);", "bind(scene);use(clearQuad);"),
              ("const buffer=g.createBuffer();", "const clearQuad=program(vs,`precision highp float;void main(){gl_FragColor=vec4(.01,.02,.04,1.);}`);const buffer=g.createBuffer();")],
    'no_bloom_passes': [("bind(b1);use(bH);", "if(0){bind(b1);use(bH);"), ("bind(null);use(bP);", "}bind(null);use(bP);")],
    'no_hand': [("function sceneHand(t,energy){", "function sceneHand(t,energy){if(1)return;")],
    'no_stars': [("g.drawArrays(g.POINTS,0,680)", "void 0")],
    'no_2d_overlay': [("ctx.clearRect(0,0,W,H);", "ctx.clearRect(0,0,1,1);")],
    'half_pixels': [("const w=Math.max(1,Math.round(W*dpr)),h=Math.max(1,Math.round(H*dpr));",
                     "const w=Math.max(1,Math.round(W*dpr*.5)),h=Math.max(1,Math.round(H*dpr*.5));")],
}
which = [a for a in sys.argv[1:] if not a.startswith('-')] or list(V)
prepped = {}
for name in which:
    h = SRC
    for a, c in V[name]:
        assert a in h, (name, a[:40])
        h = h.replace(a, c, 1)
    h = h.replace('if(adaptCooldown===0&&adaptFrames>=8)', 'if(false&&adaptCooldown===0&&adaptFrames>=8)')
    h = h.replace('<script>', '<script>let d4Seed=391;Math.random=()=>{d4Seed=(Math.imul(d4Seed,1664525)+1013904223)>>>0;return d4Seed/4294967296};', 1)
    prepped[name] = h

flags = ['--no-sandbox', '--disable-gpu-sandbox', '--use-gl=angle', '--use-angle=swiftshader',
         '--enable-unsafe-swiftshader', '--disable-frame-rate-limit', '--disable-gpu-vsync']
res = {n: [] for n in prepped}
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=flags)
    for rnd in range(2):
        order = list(prepped) if rnd % 2 == 0 else list(prepped)[::-1]
        for name in order:
            page = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
            page.set_content(prepped[name], wait_until='domcontentloaded')
            page.wait_for_timeout(250)
            page.evaluate("if(screen==='opening')show('home')")
            page.click('#start')
            page.wait_for_function('gpuInfo.textureCount===4&&audioDiagnostics.sampleReady===Object.keys(C_ASSETS.audio).length', timeout=60000)
            page.evaluate('qualityScale=1;resize()')
            page.wait_for_timeout(400)
            rows = page.evaluate('''async()=>{let rows=[],prev=null,start=performance.now();
            await new Promise(r=>{function tick(now){if(now-start>=2000){r();return}if(prev!==null)rows.push(now-prev);prev=now;requestAnimationFrame(tick)}requestAnimationFrame(tick)});return rows}''')
            res[name].append(statistics.mean(rows))
            page.close()
    b.close()
base = statistics.median(res['base']) if 'base' in res else None
print(f"{'variant':18s} {'ms':>7s} {'fps':>6s} {'delta':>7s}")
for n, v in sorted(res.items(), key=lambda kv: statistics.median(kv[1])):
    m = statistics.median(v)
    delta = f'{m-base:+7.1f}' if base else '     -'
    print(f'{n:18s} {m:7.1f} {1000/m:6.1f} {delta}  {[round(x,1) for x in v]}')
