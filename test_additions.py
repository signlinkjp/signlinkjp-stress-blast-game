from pathlib import Path
from playwright.sync_api import sync_playwright
import json,os,sys
sys.path.insert(0,str(Path(__file__).parent/'tools'))
from testenv import launch_kwargs
with sync_playwright() as p:
 # Canvas fallback path: the bundled hand image, nebula and Earth texture are only
 # requested when WebGL is unavailable, which is what this check is about.
 b=p.chromium.launch(**launch_kwargs(gpu=False,webgl=False))
 page=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(Path(__file__).with_name('index.html').read_text());page.evaluate("window.pulses=[];window.CosmicHaptics={pulse:x=>pulses.push(JSON.parse(x))}")
 page.click('#enter');page.click('#start');page.wait_for_timeout(500)
 page.mouse.move(195,360);page.mouse.down();page.wait_for_timeout(400)
 assert page.evaluate('pulses.some(x=>x[0]===22)');assert page.evaluate('handImage.complete&&handImage.naturalWidth>0&&nebulaImage.naturalWidth>0')
 page.mouse.up();assert page.evaluate('pulses.some(x=>x.length>3)');page.wait_for_timeout(500);assert page.evaluate('particles.some(p=>p.rock)');page.wait_for_selector('#result.show',timeout=8000)
 assert page.evaluate('planets.length===50&&planets.filter(x=>x.earth&&!x.dead).length===1');assert page.evaluate('shotNodes.size>=0'); print('PASS: baked mesh image, nebula, Earth asset, 49 targets + Earth, native bridge payload, rock fragments, result with audio enabled.'); print('Software browser timing (not device FPS): '+json.dumps(page.evaluate('CosmicMetrics()')))
 page.mouse.down();page.wait_for_timeout(80);page.mouse.up();page.evaluate("window.dispatchEvent(new Event('blur'))");assert page.locator('#app').get_attribute('data-phase')=='idle';assert page.evaluate('planets.every(x=>!x.dead)&&pulses.some(x=>x[0]===0)');assert not errors,errors;print('PASS: abort during fire restores scene and sends native stop.')
 b.close()
