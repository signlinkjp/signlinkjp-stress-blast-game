from pathlib import Path
from playwright.sync_api import sync_playwright
import json,time,statistics
R=Path(__file__).parent;E=R/'evidence';checks=[]
def ok(n,c):
 assert c,n
 checks.append(n)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=False,args=['--no-sandbox','--disable-gpu-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);page=b.new_page(viewport={'width':390,'height':844});errors=[];console=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('console',lambda e:console.append(e.text) if e.type in ['error','warning'] else None)
 page.set_content((R/'index.html').read_text());page.wait_for_timeout(1200)
 if page.locator('#enter').is_visible():page.click('#enter')
 page.click('#start');page.wait_for_function('audioDiagnostics.sampleReady===Object.keys(C_ASSETS.audio).length');page.wait_for_timeout(1000)
 print('metrics',page.evaluate('CosmicMetrics()'),flush=True)
 ok('instanced planet draws active',page.evaluate('gpuInfo.instancing&&gpuInfo.instancedDraws>0'));ok('WebGL active',page.evaluate("app.dataset.renderer==='webgl'"));ok('hand in shared depth pass',page.evaluate('gpuInfo.handTriangles===50000&&gpuInfo.sharedDepth'));ok('planet meshes rendered',page.evaluate('gpuInfo.meshPlanets>0'));ok('GPU errors empty',page.evaluate('gpuInfo.errors.length===0'));ok('GL error empty',page.evaluate('gl.getError()===gl.NO_ERROR'))
 renderer=page.evaluate('''()=>{let e=gl.getExtension('WEBGL_debug_renderer_info');return e?gl.getParameter(e.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER)}''')
 page.screenshot(path=str(E/'D3_idle.png'));page.wait_for_timeout(2500);metrics=page.evaluate('CosmicMetrics()');print('idle',metrics,flush=True)
 page.mouse.move(195,400);page.mouse.down();page.wait_for_timeout(800);page.screenshot(path=str(E/'D3_charge.png'));page.mouse.up();page.wait_for_timeout(380);page.screenshot(path=str(E/'D3_beam.png'));m=page.evaluate('CosmicMetrics()');print('beam',m,flush=True);ok('3D beam triangles rendered',page.evaluate('gpuInfo.beamTriangles>0'));ok('GL fire error empty',page.evaluate('gl.getError()===gl.NO_ERROR'));page.wait_for_selector('#result.show',timeout=10000);page.screenshot(path=str(E/'D3_result.png'));ok('Earth protected and 49 destroyed',page.evaluate('planets.filter(p=>p.earth&&!p.dead).length===1&&planets.filter(p=>!p.earth&&p.dead).length===49'));ok('no runtime errors',not errors)
 result={'checks':checks,'checks_passed':len(checks),'renderer':renderer,'idle':metrics,'beam':m,'errors':errors,'console':console[:20]};(E/'test_D3_gpu.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False,indent=2));b.close()
