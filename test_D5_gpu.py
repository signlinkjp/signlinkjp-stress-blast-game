"""GPU-path test (D4 assertions carried over, D5 texture budget expressed as a ceiling)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, sys
sys.path.insert(0, str(Path(__file__).parent / 'tools'))
from testenv import launch_kwargs

R = Path(__file__).parent; E = R / 'evidence'; checks = []
def ok(n, c):
    assert c, n
    checks.append(n)

with sync_playwright() as p:
    b = p.chromium.launch(**launch_kwargs(gpu=True, webgl=True))
    page = b.new_page(viewport={'width': 390, 'height': 844})
    errors = []; console = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda e: console.append(e.text) if e.type in ['error', 'warning'] else None)
    page.set_content((R / 'index.html').read_text()); page.wait_for_timeout(1200)
    if page.locator('#enter').is_visible(): page.click('#enter')
    page.click('#start'); page.wait_for_function('audioDiagnostics.sampleReady===Object.keys(C_ASSETS.audio).length'); page.wait_for_timeout(1000)
    print('metrics', page.evaluate('CosmicMetrics()'), flush=True)
    ok('instanced planet draws active', page.evaluate('gpuInfo.instancing&&gpuInfo.instancedDraws>0'))
    ok('WebGL active', page.evaluate("app.dataset.renderer==='webgl'"))
    page.wait_for_function("app.dataset.handRenderer==='photo-sprite-webgl'")
    ok('photo hand in shared depth pass', page.evaluate('gpuInfo.handTriangles===2&&gpuInfo.sharedDepth'))
    ok('planet meshes rendered', page.evaluate('gpuInfo.meshPlanets>0'))
    ok('GPU errors empty', page.evaluate('gpuInfo.errors.length===0'))
    ok('GL error empty', page.evaluate('gl.getError()===gl.NO_ERROR'))
    ok('GPU mode does not duplicate fallback atlas', page.evaluate('atlasPixels===null'))
    # D4 budget was 68 MiB; D5 ships 1024x512 sky + 2048x1024 atlas derivatives and must stay under it.
    ok('GPU texture bytes within D4 budget (<=68 MiB)', page.evaluate('gpuInfo.textureBytes<=68*1024*1024'))
    ok('photo texture overhead under 1 MiB', page.evaluate('gpuInfo.textureBytes<=21*1024*1024'))
    ok('DPR1 adaptive resolution responds', page.evaluate('(()=>{let before=canvas.width,s=qualityScale;qualityScale=.55;resize();let ok=canvas.width<before;qualityScale=s;resize();return ok})()'))
    ok('photo sprite replaces per-layout bake', page.evaluate("gpuInfo.handBakeMode==='photo-sprite'&&gpuInfo.handBakeBytes===0"))
    ok('composite chain is 3 passes', page.evaluate('gpuInfo.passes===3'))
    renderer = page.evaluate('''()=>{let e=gl.getExtension('WEBGL_debug_renderer_info');return e?gl.getParameter(e.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER)}''')
    page.screenshot(path=str(E / 'D5_idle.png')); page.wait_for_timeout(2500); metrics = page.evaluate('CosmicMetrics()')
    print('idle', metrics, flush=True)
    page.mouse.move(195, 400); page.mouse.down(); page.wait_for_timeout(800)
    page.screenshot(path=str(E / 'D5_charge.png')); page.mouse.up()
    page.wait_for_function('gpuInfo.instancedFractures>0', timeout=2500)
    page.screenshot(path=str(E / 'D5_beam.png')); m = page.evaluate('CosmicMetrics()')
    print('beam', m, flush=True)
    ok('3D beam triangles rendered', page.evaluate('gpuInfo.beamTriangles>0'))
    ok('GL fire error empty', page.evaluate('gl.getError()===gl.NO_ERROR'))
    ok('fracture batching active', m['gpu']['instancedFractures'] > 0)
    ok('fire draw calls below 30', m['gpu']['drawCalls'] < 30)
    page.wait_for_selector('#result.show', timeout=10000); page.screenshot(path=str(E / 'D5_result.png'))
    ok('Earth protected and 49 destroyed', page.evaluate('planets.filter(p=>p.earth&&!p.dead).length===1&&planets.filter(p=>!p.earth&&p.dead).length===49'))
    ok('no runtime errors', not errors)
    ok('hand cache not rebuilt per frame', page.evaluate('gpuInfo.handBakes<=4'))
    result = {'checks': checks, 'checks_passed': len(checks), 'renderer': renderer, 'idle': metrics, 'beam': m,
              'errors': errors, 'console': console[:20]}
    (E / 'test_D5_gpu.json').write_text(json.dumps(result, ensure_ascii=False, indent=2))
    print(json.dumps(result, ensure_ascii=False, indent=2)); b.close()
