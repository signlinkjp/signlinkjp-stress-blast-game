"""Capture the app's screens for review (software WebGL, headless).

  python3 tools/preview.py [output_dir]

Screens: opening, home, settings (ja), settings (en, extra-large text), how to
play, privacy policy, game idle, charging, result. The window is an iPhone-ish
390x844 at DPR 2 like the device screenshot size used in earlier deliveries.
"""
from pathlib import Path
import sys, json

from playwright.sync_api import sync_playwright

R = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else R / 'preview'
OUT.mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    page = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content((R / 'index.html').read_text())
    page.wait_for_timeout(1200)

    def shot(name):
        page.screenshot(path=str(OUT / name))
        print('saved', OUT / name, flush=True)

    shot('01-opening.png')
    page.click('#enter'); page.wait_for_timeout(350); shot('02-home.png')
    page.click('#settingsBtn'); page.wait_for_timeout(350); shot('03-settings-ja.png')
    page.select_option('#lang', 'en'); page.select_option('#fontsize', 'xlarge')
    page.wait_for_timeout(300); shot('04-settings-en-xlarge.png')
    page.click('#howBtn2'); page.wait_for_timeout(300); shot('05-howto-en.png')
    page.click('#howBack'); page.click('#privacyBtn'); page.wait_for_timeout(300); shot('06-privacy-en.png')
    page.click('#privacyBack')
    page.select_option('#lang', 'ja'); page.select_option('#fontsize', 'normal')
    page.click('#settingsBack'); page.wait_for_timeout(300)
    page.click('#start'); page.wait_for_timeout(1500); shot('07-game-idle.png')
    page.mouse.move(195, 420); page.mouse.down(); page.wait_for_timeout(1300); shot('08-game-charge.png')
    page.mouse.up(); page.wait_for_timeout(1200); shot('09-game-fire.png')
    page.wait_for_selector('#result.show', timeout=9000); page.wait_for_timeout(300); shot('10-result.png')
    print('errors', json.dumps(errors, ensure_ascii=False))
    b.close()
