"""Canvas-fallback regression suite (D4 checks, D5 environment and screenshot names)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, sys
sys.path.insert(0, str(Path(__file__).parent / 'tools'))
from testenv import launch_kwargs
R = Path(__file__).parent; E = R / 'evidence'; E.mkdir(exist_ok=True)
checks = []
def ok(name, condition):
    assert condition, name
    checks.append(name)
with sync_playwright() as p:
    b = p.chromium.launch(**launch_kwargs(gpu=False, webgl=False))
    page = b.new_page(viewport={'width': 390, 'height': 844}); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content((R / 'index.html').read_text()); page.wait_for_timeout(500)
    if page.locator('#enter').is_visible(): page.click('#enter')
    page.click('#start'); page.wait_for_function('audioDiagnostics.sampleReady===12'); page.wait_for_function('atlasPixels!==null'); page.wait_for_timeout(300)
    ok('12 source sounds decode', page.evaluate('audioDiagnostics.decodeErrors===0')); ok('atlas decoded', page.evaluate('atlasPixels.length===2048*1024*4'))
    ok('Mesh sectors and buffers', page.evaluate('''(()=>{for(const [lon,lat] of [[16,8],[32,16]]){const m=createPlanetGeometry(lon,lat);if(m.sectors!==lon*lat/4||m.shell.length!==lon*lat*2*3*10||m.inside.length!==m.sectors*8*3*10||![m.shell,m.inside,m.rings].every(a=>a.every(Number.isFinite)))return false;}return true})()'''))
    ok('count mapping', page.evaluate('SpaceGameMath.countFor(7058.63214,()=>0)===700000000&&SpaceGameMath.countFor(7058.63214,()=>.999999999)===800000000&&SpaceGameMath.countFor(20001,()=>0)===1900000000'))
    ok('haptic timeline matches all audio cue onsets', page.evaluate('''(()=>{let time=0;const a=shotHapticPattern();for(let i=0;i<a.length;i++){if(i%2===0&&time!==D_SHOT_CUES[i/2].ms)return false;time+=a[i];}return a.length<=16&&time<=3000})()'''))
    page.evaluate('window.pulses=[];window.CosmicHaptics={pulse:x=>pulses.push(JSON.parse(x))}')
    page.screenshot(path=str(E / 'D5_canvas_idle.png')); page.mouse.move(190, 380); page.mouse.down(); page.wait_for_timeout(600)
    ok('charge elapsed hidden', not page.locator('#hint').is_visible()); ok('start haptic bridge', page.evaluate('pulses.some(p=>p[0]===22)'))
    page.screenshot(path=str(E / 'D5_canvas_charge.png')); page.mouse.up(); page.wait_for_timeout(500); page.screenshot(path=str(E / 'D5_canvas_beam.png'))
    ok('fire haptic payload', page.evaluate('pulses.some(p=>JSON.stringify(p)===JSON.stringify(shotHapticPattern()))')); ok('HRTF route', page.evaluate('audioDiagnostics.hrtf'))
    page.wait_for_selector('#result.show', timeout=8000); page.screenshot(path=str(E / 'D5_canvas_result.png'))
    ok('Earth survives', page.evaluate('planets.filter(p=>p.earth&&!p.dead).length===1')); ok('49 destroyed', page.evaluate('planets.filter(p=>!p.earth&&p.dead).length===49'))
    page.clock.install(); page.mouse.down(); page.clock.fast_forward(20000); ok('20-second automatic fire', page.evaluate("phase==='fire'"))
    page.clock.fast_forward(3000); ok('3-second deadline and capped random count', page.evaluate("phase==='result'&&shotCount>=1900000000&&shotCount<=2000000000")); page.mouse.up()
    for i in range(4):
        page.mouse.down(); page.clock.fast_forward(250); page.mouse.up(); page.clock.fast_forward(3000)
        ok('repeat ' + str(i + 1), page.evaluate("phase==='result'&&planets.length===50&&planets.filter(p=>p.earth&&!p.dead).length===1&&particles.length<=1900"))
    page.mouse.down(); page.clock.fast_forward(300); page.mouse.up(); page.evaluate("window.dispatchEvent(new Event('blur'))")
    ok('interruption cancels audio and restores', page.evaluate("phase==='idle'&&shotNodes.size===0&&planets.every(p=>!p.dead)"))
    page.click('#back'); page.click('#settingsBtn'); page.select_option('#hand', 'left'); page.select_option('#origin', 'earth'); page.check('#reduced'); page.uncheck('#sound'); page.uncheck('#vibration'); page.click('#settingsBack'); page.click('#start')
    ok('left earth mode', page.evaluate("settings.hand==='left'&&settings.origin==='earth'&&handGeometry().sign===-1"))
    page.mouse.down(); page.clock.fast_forward(500); page.mouse.up(); page.clock.fast_forward(3000)
    ok('muted/reduced works', page.evaluate("phase==='result'&&shotNodes.size===0"))
    page.set_viewport_size({'width': 844, 'height': 390}); page.clock.fast_forward(100); ok('landscape', page.evaluate('W>H'))
    page.screenshot(path=str(E / 'D5_canvas_landscape.png'))
    metrics = page.evaluate('CosmicMetrics()'); ok('No JS errors', not errors)
    ok('native bundled HTML sync', all((R / 'index.html').read_bytes() == (R / n).read_bytes() for n in ['native/ios/StressBlast/index.html', 'native/android/app/src/main/assets/index.html']))
    report = {'checks_passed': len(checks), 'checks': checks, 'errors': errors, 'metrics': metrics,
              'gpu_status': 'WebGL tested only if renderer is webgl; canvas metrics not GPU FPS', 'native': 'not built or device tested'}
    (E / 'test_D5_regression.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps(report, ensure_ascii=False, indent=2)); b.close()
