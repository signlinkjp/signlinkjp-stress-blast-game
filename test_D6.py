from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'tools'))
from testenv import launch_kwargs
with sync_playwright() as p:
 for gpu in [False,True]:
  b=p.chromium.launch(**launch_kwargs(gpu=gpu,webgl=gpu))
  page=b.new_page(viewport={'width':390,'height':844})
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto((R/'index.html').as_uri())
  page.click('#enter');page.click('#start')
  assert page.evaluate("(()=>{const s=new Set();for(let i=0;i<1000;i++){const v=countFor(7000);if(v<700000000||v>800000000)return false;s.add(v)}return s.size>990})()")
  assert page.evaluate("(()=>{let last=skyIndex,seen=new Set();for(let i=0;i<100;i++){chooseSky();if(skyIndex===last)return false;last=skyIndex;seen.add(last)}return seen.size===6})()")
  assert page.locator('#hud').is_visible()
  page.mouse.move(190,420);page.mouse.down();page.wait_for_timeout(350)
  assert page.evaluate("phase==='charge'&&document.getElementById('hud').inert")
  assert not page.locator('#hud').is_visible()
  page.mouse.up()
  assert not page.locator('#hud').is_visible()
  page.wait_for_selector('#result.show',timeout=10000)
  assert page.evaluate("planets.filter(p=>p.earth&&!p.dead).length===1&&planets.filter(p=>!p.earth&&p.dead).length===49")
  assert page.locator('#hud').is_visible()
  old=page.evaluate('skyIndex')
  page.click('#again')
  assert page.evaluate('skyIndex')!=old
  assert not errors,errors
  if gpu:
   assert page.evaluate("app.dataset.renderer==='webgl'&&gpuInfo.errors.length===0&&gl.getError()===gl.NO_ERROR")
  b.close()
print('D6 Canvas and GPU integration checks PASS')
