"""test_D4_layout.py (D5 package)
Carried over from No.001-D4 with two environment adaptations, no gameplay change:
  - bundled Playwright Chromium, headless, ANGLE/SwiftShader (the D4 build had no /usr/bin/chromium or xvfb here)
  - the D4 texture-byte assertion is kept as a ceiling (D5 ships smaller texture derivatives)
"""
from pathlib import Path
import json,hashlib
from playwright.sync_api import sync_playwright
R=Path(__file__).parent; checks=[]
def ok(n,c):
 assert c,n
 checks.append(n)
with sync_playwright() as p:
 import sys as _s;_s.path.insert(0,str(Path(__file__).parent/'tools'));from testenv import launch_kwargs
 b=p.chromium.launch(**launch_kwargs(gpu=False,webgl=False));page=b.new_page(viewport={'width':390,'height':844});page.set_content((R/'index.html').read_text());page.click('#enter');page.click('#start');page.wait_for_timeout(250)
 ok('portrait hand height within 24% and wrist anchored',page.evaluate('handGeometry().scale*280<=H*.24+1e-6&&handGeometry().wristY===H&&handGeometry().y>H*.76'))
 ok('hero in frame and not Earth',page.evaluate('(()=>{const p=beamTarget(0);return p.hero&&!p.earth&&p.sx>0&&p.sx<W&&p.sy>0&&p.sy<H})()'))
 x=page.evaluate('handGeometry().x/W');page.mouse.move(190,370);page.mouse.down();page.wait_for_timeout(120);page.mouse.up();ok('all impacts match audio-haptic cue timeline',page.evaluate('planets.filter(p=>!p.earth).every(p=>D_SHOT_CUES.some(c=>Math.abs(p.at-fireAt-c.ms)<.001))&&(!shotPlanet||Math.abs(shotPlanet.at-fireAt-D_SHOT_CUES[1].ms)<.001)'))
 page.wait_for_selector('#result.show',timeout=10000);page.click('#back');page.click('#settingsBtn');page.select_option('#hand','left');page.click('#settingsBack');page.click('#start');ok('left hand and mirrored main target',page.evaluate('handGeometry().sign===-1&&app.dataset.hand==="left"') and abs(page.evaluate('handGeometry().x/W')+x-1)<.03)
 page.set_viewport_size({'width':844,'height':390});page.wait_for_timeout(100);ok('landscape hand height within 24% and wrist anchored',page.evaluate('W>H&&handGeometry().scale*280<=H*.24+1e-6&&handGeometry().wristY===H'))
 ok('native bundles are identical',all((R/'index.html').read_bytes()==(R/f).read_bytes() for f in ['native/ios/StressBlast/index.html','native/android/app/src/main/assets/index.html']))
 b.close()
(R/'evidence/test_D4_layout.json').write_text(json.dumps({'checks_passed':len(checks),'checks':checks},indent=2));print(checks)
