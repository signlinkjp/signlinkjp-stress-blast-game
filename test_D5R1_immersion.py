from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'tools'))
from testenv import launch_kwargs
with sync_playwright() as p:
 b=p.chromium.launch(**launch_kwargs(gpu=False,webgl=False))
 page=b.new_page(viewport={'width':390,'height':844})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto((R/'index.html').as_uri())
 page.click('#enter')
 page.click('#start')
 assert page.evaluate("settings.mode==='standard'&&craftLayout.length===5")
 assert page.locator('#mode').count()==0 and page.locator('#modeBadge').count()==0
 assert not page.locator('#hint').is_visible()
 assert page.evaluate("handGeometry().x/W>.64&&handGeometry().scale*280<=H*.215+1e-6")
 assert page.evaluate("SPACE_CHORDS.flat().every(f=>f>=174)&&!!bgmNodes")
 assert page.evaluate("(()=>{let prev=-1,seen=new Set();for(let i=0;i<80;i++){chooseShot(i);if(lastTint===prev)return false;prev=lastTint;seen.add(lastTint);if(shotPlanet&&shotPlanet.earth)return false;}return seen.size===7})()")
 page.mouse.move(190,420);page.mouse.down();page.wait_for_timeout(350)
 assert page.evaluate("phase==='charge'&&document.getElementById('hud').inert")
 assert not page.locator('#hud').is_visible() and not page.locator('#back').is_visible()
 page.mouse.up()
 assert page.evaluate("phase==='fire'&&document.getElementById('hud').inert")
 assert not page.locator('#hud').is_visible() and not page.locator('#hint').is_visible()
 page.wait_for_selector('#result.show',timeout=10000)
 assert page.evaluate("planets.filter(p=>p.earth&&!p.dead).length===1&&planets.filter(p=>!p.earth&&p.dead).length===49")
 assert page.locator('#resultActions').is_visible()
 assert not errors,errors
 print('D5-R1 browser checks PASS')
 b.close()
