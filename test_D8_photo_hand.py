from pathlib import Path
import hashlib,sys
from PIL import Image
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'tools'))
from testenv import launch_kwargs
asset=R/'assets/hand_d8.webp'
assert hashlib.sha256(asset.read_bytes()).hexdigest()=='589a7b64f3018f5066403848ad3fae272007d93e9907756f5dadf409efc8da4d'
im=Image.open(asset).convert('RGBA')
assert im.size==(224,238) and im.getpixel((0,0))[3]==0
assert im.getpixel((round(115*224/320),round(30*238/340)))[3]>128
assert im.getchannel('A').crop((0,round((223.6203+30)*238/340),224,round((223.6203+30)*238/340)+1)).getbbox()
E=R/'evidence';E.mkdir(exist_ok=True)
with sync_playwright() as p:
 for gpu in [False,True]:
  b=p.chromium.launch(**launch_kwargs(gpu=gpu,webgl=gpu))
  page=b.new_page(viewport={'width':390,'height':844})
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content((R/'index.html').read_text())
  if page.locator('#enter').is_visible():page.click('#enter')
  page.click('#start')
  expect='photo-sprite-webgl' if gpu else 'photo-sprite-canvas'
  for hand in ['right','left']:
   if hand=='left':
    page.click('#back');page.click('#settingsBtn');page.select_option('#hand','left');page.click('#settingsBack');page.click('#start')
   for w,h in [(390,844),(844,390)]:
    page.set_viewport_size({'width':w,'height':h})
    page.wait_for_function(f"app.dataset.handRenderer==='{expect}'&&W==={w}&&H==={h}")
    assert page.evaluate("""(()=>{const h=handGeometry(),r=photoHandRect(h);return Math.abs(r.x0+r.w*(h.sign>0?115/320:205/320)-h.x)<1e-6&&Math.abs(r.y0+r.h*30/340-h.y)<1e-6&&h.wristY===H})()""")
    page.screenshot(path=str(E/f'D8_{expect}_{hand}_{w}.png'))
    page.mouse.move(w/2,h/2);page.mouse.down()
    assert not page.locator('#hud').is_visible()
    page.wait_for_timeout(100);page.mouse.up()
    page.wait_for_selector('#result.show',timeout=10000)
    assert page.evaluate("planets.filter(p=>p.earth&&!p.dead).length===1&&planets.filter(p=>!p.earth&&p.dead).length===49")
    page.click('#again')
   page.set_viewport_size({'width':390,'height':844})
  if gpu:assert page.evaluate("gpuInfo.errors.length===0&&gl.getError()===gl.NO_ERROR&&gpuInfo.handTriangles===2")
  assert not errors,errors
  b.close()
print('D8 photo asset + both renderers + mirrored anchor tests PASS')
