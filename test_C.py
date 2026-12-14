from pathlib import Path
from playwright.sync_api import sync_playwright
import os,json,base64,time
R=Path(__file__).parent;E=R/'evidence';E.mkdir(exist_ok=True)
checks=[]
def ok(name,condition):
 assert condition,name
 checks.append(name)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':390,'height':844});errors=[];logs=[]
 page.on('pageerror',lambda e:errors.append(str(e)));page.on('console',lambda m:logs.append(m.text) if m.type in ['error','warning'] else None)
 page.set_content((R/'index.html').read_text());page.wait_for_function('gpuInfo.textureCount===4');page.click('#enter');page.click('#start');page.wait_for_timeout(400)
 ok('WebGL scene initialized',page.evaluate("app.dataset.renderer==='webgl'"));ok('Scanned hand renderer initialized',page.evaluate("app.dataset.handRenderer==='shared-webgl-scan'"))
 ok('All 4 texture sets decoded',page.evaluate('gpuInfo.textureCount===4'));ok('Bloom initialized',page.evaluate('gpuInfo.bloom'))
 ok('50k scan triangles in renderer',page.evaluate('handParts.reduce((n,p)=>n+p.count/3,0)===50000'))
 page.screenshot(path=str(E/'C_idle_right_space.png'))
 # Cache actual GPU hand for Canvas-only fallback, exact same model.
 data=page.evaluate('handRender(0).toDataURL("image/png")');(E/'C_hand_gpu.png').write_bytes(base64.b64decode(data.split(',')[1]))
 page.evaluate('window.pulses=[];window.CosmicHaptics={pulse:x=>pulses.push(JSON.parse(x))}')
 page.mouse.move(195,380);page.mouse.down();page.wait_for_timeout(1200)
 ok('Charge has no elapsed number',page.locator('#hint').inner_text()=='エネルギー充填中\n指を離すと発射')
 ok('Haptic start bridge',page.evaluate('pulses.some(p=>p[0]===22)'))
 page.screenshot(path=str(E/'C_charge.png'));page.mouse.up();page.wait_for_timeout(650);page.screenshot(path=str(E/'C_beam.png'))
 ok('HRTF route created',page.evaluate('audioDiagnostics.hrtf'));ok('3 WAV samples decoded',page.evaluate('audioDiagnostics.sampleReady===3'))
 page.wait_for_selector('#result.show',timeout=6000);page.screenshot(path=str(E/'C_result.png'))
 ok('Earth survives',page.evaluate('planets.filter(p=>p.earth&&!p.dead).length===1'));ok('All 49 targets destroyed',page.evaluate('planets.filter(p=>!p.earth&&!p.dead).length===0'))
 ok('Count formula',page.evaluate('SpaceGameMath.countFor(1234.567)===123456700&&SpaceGameMath.countFor(Infinity)===0&&SpaceGameMath.countFor(20001)===2000000000'))
 page.mouse.down();page.wait_for_timeout(80);page.mouse.up();page.evaluate("window.dispatchEvent(new Event('blur'))")
 ok('Abort restores all planets',page.evaluate("phase==='idle'&&planets.every(p=>!p.dead)&&shotNodes.size===0"))
 page.clock.install();page.mouse.down();page.clock.fast_forward(20000);ok('20s autofire',page.evaluate("phase==='fire'"));page.clock.fast_forward(3000)
 ok('3s completion independent of render frame',page.evaluate("phase==='result'&&shotCount===2000000000"));page.mouse.up()
 # Repeated shots with virtual clock, including aborts; ensure bounded scene allocations.
 for i in range(12):
  page.mouse.down();page.clock.fast_forward(250);page.mouse.up();page.clock.fast_forward(3000)
  ok('Repeat '+str(i+1),page.evaluate("phase==='result'&&planets.length===50&&planets.filter(p=>p.earth&&!p.dead).length===1&&particles.length<=1900"))
 page.click('#back');page.click('#settingsBtn');page.select_option('#hand','left');page.select_option('#origin','earth');page.check('#reduced');page.uncheck('#sound');page.uncheck('#vibration');page.click('#settingsBack');page.click('#start')
 ok('Left and Earth settings',page.evaluate("settings.hand==='left'&&settings.origin==='earth'&&handGeometry().sign===-1"))
 page.mouse.down();page.clock.fast_forward(500);page.mouse.up();page.clock.fast_forward(3000);ok('Reduced and muted result',page.evaluate("phase==='result'"))
 page.set_viewport_size({'width':844,'height':390});page.clock.fast_forward(100);page.screenshot(path=str(E/'C_landscape_left_earth.png'));ok('Landscape resize',page.evaluate('W>H'))
 ok('No JS errors',not errors);ok('No GPU initialization errors',page.evaluate('gpuInfo.errors.length===0'))
 # context recovery on independent page without virtual clock
 other=b.new_page(viewport={'width':390,'height':844});other.set_content((R/'index.html').read_text());other.wait_for_function('gpuInfo.textureCount===4');other.evaluate("window.ext=gl.getExtension('WEBGL_lose_context');ext.loseContext()")
 other.wait_for_function("app.dataset.renderer==='canvas'");ok('Context-loss fallback',True);other.evaluate('ext.restoreContext()');other.wait_for_function("app.dataset.renderer==='webgl'&&gpuInfo.textureCount===4");ok('Context restored and textures reloaded',True)
 metrics=other.evaluate('CosmicMetrics()');info=other.evaluate("(()=>{const e=gl.getExtension('WEBGL_debug_renderer_info');return {vendor:gl.getParameter(e.UNMASKED_VENDOR_WEBGL),renderer:gl.getParameter(e.UNMASKED_RENDERER_WEBGL),error:gl.getError()}})()")
 ok('GL no error',info['error']==0)
 # Forced no-WebGL fallback path, real Canvas rendering and controls.
 fallback=b.new_page(viewport={'width':390,'height':844});fallback.add_init_script("const old=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return t.includes('webgl')?null:old.call(this,t,...a)}")
 fallback.goto('about:blank');fallback.set_content((R/'index.html').read_text());fallback.click('#enter');fallback.click('#start');fallback.mouse.move(190,400);fallback.mouse.down();fallback.wait_for_timeout(200);fallback.mouse.up();fallback.wait_for_selector('#result.show',timeout=6000)
 ok('Canvas fallback playable',fallback.evaluate("app.dataset.renderer==='canvas'&&planets.filter(p=>p.earth&&!p.dead).length===1"));fallback.screenshot(path=str(E/'C_canvas_fallback.png'))
 report=dict(checks_passed=len(checks),checks=checks,js_errors=errors,console_warnings=logs,gpu=info,metrics=metrics,limitations=['SwiftShader software rendering; not physical phone GPU or device FPS','Native haptics only bridge payload tested','No speaker/headphone perceptual assessment'])
 (E/'test_C_results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False,indent=2));b.close()
