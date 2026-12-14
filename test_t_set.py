"""T-set (17 items) check — the app-side checklist トモアキさん asks for in every game.

Runs in the canvas fallback (no GPU needed), so it is cheap enough to run in CI
alongside the build. Every item is asserted on the built index.html:

 1 opening screen          7 BGM on/off + volume
 2 home screen             8 vibration on/off
 3 settings                9 sound effects on/off + volume
 4 how to play            10 Japanese / English
 5 privacy policy         11 text size (standard / large / extra large)
 6 start button           12 Pro / mode switch
                          13 effects on/off
                          14 back + settings on every screen
                          15 share button
                          16 a way home from every screen
                          17 contact t.maks.ts@gmail.com
"""
from pathlib import Path
import json, sys

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).parent / 'tools'))
from testenv import launch_kwargs

R = Path(__file__).resolve().parent
E = R / 'evidence'
E.mkdir(exist_ok=True)
checks = []


def ok(name, condition):
    assert condition, name
    checks.append(name)


with sync_playwright() as p:
    b = p.chromium.launch(**launch_kwargs(gpu=False, webgl=False))
    page = b.new_page(viewport={'width': 390, 'height': 844})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    # Load from file:// like the native shells do, so localStorage (settings) works.
    page.goto((R / 'index.html').as_uri())
    page.wait_for_timeout(900)

    # 1 opening
    ok('1 opening screen with title and start entry',
       page.locator('#opening.active').is_visible() and page.locator('#opening .hero').inner_text() == 'STRESS BLAST!!')

    # 18 the opening fires a real beam from the hand, and keeps its sound for the first gesture
    #    when the platform has not unlocked audio yet
    page.wait_for_function('openingShotAt>0&&openingFired===true', timeout=12000)
    ok('18 opening fires a beam with a target and a queued sound',
       page.evaluate("typeof openingBeam==='function'&&!!openingTarget&&typeof openingTarget.sx==='number'"
                     "&&(openingSoundPending===true || (typeof audio==='object'&&audio!==null))"))
    ok('18 star count reaches the ones digit and differs per shot',
       page.evaluate("(()=>{const a=SpaceGameMath.starCount(20000),b=SpaceGameMath.starCount(20000);"
                     "return Number.isInteger(a)&&a%1000!==0&&a!==b&&a>1990000000&&a<2010000000&&SpaceGameMath.starCount(0)===0})()"))

    page.click('#enter')
    # 2 home
    ok('2 home screen with START and the three buttons',
       page.locator('#home.active').is_visible() and page.locator('#start').is_visible()
       and page.locator('#settingsBtn').is_visible() and page.locator('#howBtn').is_visible() and page.locator('#shareBtn').is_visible())
    ok('16 home route from the play HUD', page.evaluate("document.getElementById('back').textContent.trim().length>0"))

    # 3 settings
    page.click('#settingsBtn')
    ok('3 settings screen with every control',
       page.locator('#settings.active').is_visible()
       and all(page.locator('#' + i).count() == 1 for i in
               ['lang', 'fontsize', 'hand', 'origin', 'sound', 'soundVol', 'bgm', 'bgmVol', 'vibration', 'reduced']))
    ok('7 BGM on/off and volume', page.locator('#bgm').is_visible() and page.locator('#bgmVol').is_visible())
    ok('8 vibration on/off', page.locator('#vibration').is_visible())
    ok('9 sound effects on/off and volume', page.locator('#sound').is_visible() and page.locator('#soundVol').is_visible())
    ok('13 effects on/off', page.locator('#reduced').is_visible())

    # 12 Pro mode intentionally removed.
    ok('12 no Pro UI', page.locator('#mode').count()==0 and page.locator('#modeBadge').count()==0 and page.evaluate("settings.mode==='standard'"))

    # 11 text size
    sizes = {}
    for value, expect in [('normal', 1), ('large', 1.14), ('xlarge', 1.3)]:
        page.select_option('#fontsize', value)
        sizes[value] = page.evaluate("parseFloat(getComputedStyle(document.getElementById('app')).getPropertyValue('--fs'))")
        ok('11 text size ' + value, abs(sizes[value] - expect) < 1e-6)
    page.select_option('#fontsize', 'normal')

    # 10 language
    page.select_option('#lang', 'en')
    ok('10 English UI', page.locator('#settings h2').inner_text() == 'Settings'
       and page.locator('#settingsBtn').inner_text() == 'Settings'
       and page.evaluate("document.documentElement.lang") == 'en')
    page.select_option('#lang', 'ja')
    ok('10 Japanese UI', page.locator('#settings h2').inner_text() == '設定'
       and page.evaluate("document.documentElement.lang") == 'ja')

    # 17 contact
    ok('17 contact t.maks.ts@gmail.com', 't.maks.ts@gmail.com' in page.locator('#settings .contact').inner_html()
       and 'mailto:t.maks.ts@gmail.com' in page.locator('#settings .contact').inner_html())

    # 4 how to play
    page.click('#howBtn2')
    ok('4 how to play screen explains the hold and release', page.locator('#howto.active').is_visible()
       and '長押し' in page.locator('#howtoBody').inner_text() and page.locator('#howBack').is_visible())

    # 5 privacy policy
    page.click('#howBack')
    page.click('#privacyBtn')
    ok('5 privacy policy screen with contact link', page.locator('#privacy.active').is_visible()
       and 't.maks.ts@gmail.com' in page.locator('#privacyBody').inner_html())
    ok('14 back on the privacy screen', page.locator('#privacyBack').is_visible())
    page.click('#privacyBack')

    # 14 settings button on the play screen, returns to play
    page.click('#settingsBack')
    page.click('#start')
    ok('14 settings button on the play screen', page.locator('#hudSettings').is_visible())
    page.click('#hudSettings')
    ok('14 settings opens from play', page.locator('#settings.active').is_visible())
    page.click('#settingsBack')
    ok('14 settings opened from play returns to play', page.locator('#app').get_attribute('data-screen') == 'play')

    # 15 share (clipboard fallback in a browser without the share sheet)
    page.evaluate("navigator.share=undefined;navigator.clipboard={writeText:()=>Promise.resolve()}")
    page.click('#hudShare')
    page.wait_for_timeout(250)
    ok('15 share button shows the copied confirmation', page.locator('#toast.show').count() == 1
       and page.locator('#toast').inner_text() in ['コピーしました', 'Copied'])

    # 6 start button actually starts, 16 home from the result screen
    ok('6 start button starts the game', page.evaluate("screen==='play'&&document.getElementById('hud').classList.contains('active')"))

    # 7 BGM really runs, and the two volume sliders reach the audio graph
    ok('7 BGM runs while playing', page.evaluate("!!bgmNodes&&settings.bgm"))
    page.evaluate("(()=>{const el=document.getElementById('soundVol');el.value=40;el.dispatchEvent(new Event('change'))})()")
    page.wait_for_timeout(400)
    ok('9 sound volume reaches the mix', page.evaluate("Math.abs(settings.soundVol-.4)<1e-9&&Math.abs(master.gain.value-.24*.4)<.02"))
    page.evaluate("(()=>{const el=document.getElementById('soundVol');el.value=80;el.dispatchEvent(new Event('change'))})()")
    page.mouse.move(195, 420)
    page.mouse.down()
    ok('D7.1 HUD hidden immediately on press', page.evaluate("phase==='charge'&&document.getElementById('hud').inert") and not page.locator('#back').is_visible() and not page.locator('#locationLabel').is_visible())
    page.wait_for_timeout(300)
    page.mouse.up()
    ok('D7.1 HUD hidden during fire', not page.locator('#hud').is_visible())
    page.wait_for_selector('#result.show', timeout=9000)
    shown = page.locator('#count').inner_text().replace(',', '')
    ok('18 result screen shows the counted number to the ones digit',
       shown.isdigit() and int(shown) > 0 and int(shown) % 1000 != 0)
    ok('16 home and again routes on the result screen',
       page.locator('#resultActions').is_visible() and page.locator('#again').is_visible()
       and page.locator('#resultHome').is_visible() and page.locator('#resultShare').is_visible())
    page.click('#resultHome')
    ok('16 home route from the result screen', page.locator('#app').get_attribute('data-screen') == 'home')

    # settings survive a reload
    page.click('#settingsBtn')
    page.select_option('#lang', 'en')
    page.reload()
    page.wait_for_timeout(300)
    page.click('#enter')
    page.click('#settingsBtn')
    ok('settings persist (language)', page.evaluate("settings.lang") == 'en')
    page.select_option('#lang', 'ja')

    ok('no JS errors', not errors)
    report = {'checks_passed': len(checks), 'checks': checks, 'errors': errors,
              'text_scales': sizes, 'renderer': page.evaluate('app.dataset.renderer')}
    (E / 'test_t_set.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    b.close()
