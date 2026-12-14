from pathlib import Path
from playwright.sync_api import sync_playwright
import os
OUT=Path(__file__).parent/'evidence/B_regression';OUT.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    page=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1)
    errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_content(Path(__file__).with_name('index.html').read_text());page.wait_for_selector('#enter');page.click('#enter');page.click('#settingsBtn');page.select_option('#hand','left');page.select_option('#origin','earth');page.uncheck('#sound');page.uncheck('#vibration');page.click('#settingsBack');page.click('#start')
    assert page.locator('#app').get_attribute('data-screen')=='play'
    assert page.locator('#locationLabel').inner_text()=='EARTH ORBIT'
    assert page.evaluate('SpaceGameMath.countFor(7058.63214)')==705863214
    assert page.evaluate('SpaceGameMath.countFor(20001)')==2000000000
    assert page.evaluate('SpaceGameMath.countFor(-1)')==0
    assert page.evaluate('SpaceGameMath.countFor(NaN)')==0
    page.mouse.move(195,370);page.mouse.down();page.wait_for_timeout(300)
    assert page.locator('#app').get_attribute('data-phase')=='charge'
    page.screenshot(path=str(OUT/'charge.png'))
    page.mouse.up();assert page.locator('#app').get_attribute('data-phase')=='fire';page.wait_for_timeout(550);page.screenshot(path=str(OUT/'beam.png'));page.wait_for_selector('#result.show',timeout=6000)
    n=int(page.locator('#count').inner_text().replace(',',''));assert 0<n<=2010000000;assert page.evaluate('planets.filter(p=>p.earth&&!p.dead).length')==1;assert page.evaluate('planets.filter(p=>!p.earth&&!p.dead).length')==0
    page.screenshot(path=str(OUT/'result.png'))
    page.mouse.down();page.wait_for_timeout(100);assert page.locator('#app').get_attribute('data-phase')=='charge';page.mouse.up();page.wait_for_selector('#result.show',timeout=6000)
    page.mouse.down();page.wait_for_timeout(100);page.evaluate("window.dispatchEvent(new Event('blur'))");assert page.locator('#app').get_attribute('data-phase')=='idle';page.mouse.up();assert page.locator('#app').get_attribute('data-phase')=='idle'
    # Virtual clock verifies 20s deadline and 3s result without waiting in real time.
    page.clock.install();page.mouse.down();page.clock.fast_forward(20000);assert page.locator('#app').get_attribute('data-phase')=='fire';page.clock.fast_forward(3000);assert page.locator('#app').get_attribute('data-phase')=='result';assert 1990000000<=int(page.locator('#count').inner_text().replace(',',''))<=2010000000;assert int(page.locator('#count').inner_text().replace(',',''))%1000!=0;page.mouse.up()
    page.click('#back');assert page.locator('#app').get_attribute('data-screen')=='home'
    page.set_viewport_size({'width':844,'height':390});page.click('#settingsBtn');page.select_option('#hand','right');page.select_option('#origin','space');page.click('#settingsBack');page.click('#start');assert page.locator('#locationLabel').inner_text()=='DEEP SPACE';assert page.evaluate('handGeometry().sign')==1;assert page.evaluate('W>H');page.click('#back')
    assert not errors,errors
    print('PASS: navigation, settings, 4 math cases, pointer charge/release, result, repeat, cancel, auto-fire 20s, result 3s, Earth protection, landscape, right-hand and space selection, home; renderer='+str(page.locator('#app').get_attribute('data-renderer')))
    b.close()
