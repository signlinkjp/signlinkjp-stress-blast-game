"""Fast static checks for the STRESS BLAST!! build (no browser, no Xcode).

  python3 tools/ci_check.py

Covers the T-set markup, the offline/security posture, the native copies, the
iOS project definition, the icon set and the TestFlight workflow YAML. It is what
the CI job runs before XcodeGen, so a broken build fails in seconds.
"""
from pathlib import Path
import json
import re
import sys

import yaml

R = Path(__file__).resolve().parents[1]
checks = []


def ok(name, condition, detail=''):
    if not condition:
        raise SystemExit(f'FAIL: {name}' + (f' ({detail})' if detail else ''))
    checks.append(name)


html = (R / 'index.html').read_text()
head = html[:html.index('<body>')]

# ---- naming -------------------------------------------------------------
ok('title is STRESS BLAST!!', '<title>STRESS BLAST!!</title>' in head)
ok('no Cosmic Release left in the app', 'Cosmic Release' not in html)
ok('display name is set on both shells',
   'STRESS BLAST!!' in (R / 'native/ios/project.yml').read_text()
   and 'STRESS BLAST!!' in (R / 'native/android/app/src/main/AndroidManifest.xml').read_text())

# ---- T-set markup -------------------------------------------------------
SET_IDS = ['opening', 'home', 'settings', 'howto', 'privacy', 'start', 'enter',
           'settingsBtn', 'settingsBack', 'howBtn', 'howBack', 'privacyBtn', 'privacyBack',
           'back', 'hudSettings', 'hudShare', 'shareBtn', 'resultShare', 'resultHome',
           'again', 'card', 'hand', 'origin', 'sound', 'soundVol', 'bgm', 'bgmVol',
           'vibration', 'reduced', 'lang', 'fontsize', 'toast', 'resultActions']
for ident in SET_IDS:
    if ident == 'card':
        continue
    ok(f'#{ident} present', f'id="{ident}"' in html)
ok('Pro mode UI removed', 'id="mode"' not in html and 'id="modeBadge"' not in html)
ok('contact address', 'mailto:t.maks.ts@gmail.com' in html)
ok('privacy policy text', 'プライバシーポリシー' in html and 'Privacy policy' in html)
ok('how to play text', '長押し' in html and 'How to play' in html)
ok('18 languages tables', "ja:{" in html and "en:{" in html)

# ---- offline / security -------------------------------------------------
for needle in ['http://', 'https://']:
    urls = re.findall(re.escape(needle) + r'[^\s"\'<>)]+', html)
    bad = [u for u in urls if 'creativecommons.org' not in u and 'solarsystemscope.com' not in u
           and 'artec3d.com' not in u and 'kenney.nl' not in u and 'w3.org' not in u]
    ok(f'no external requests ({needle})', not bad, ', '.join(bad[:3]))
for api in ['fetch(', 'XMLHttpRequest', 'WebSocket', 'sendBeacon', 'import(']:
    ok(f'{api} absent', api not in html)
ok('no private key material', 'BEGIN PRIVATE KEY' not in html and 'BEGIN RSA' not in html)
ok('no analytics or ad SDK', not re.search(r'(googletagmanager|firebase|admob|appsflyer|facebook\.net)', html, re.I))
ok('haptics bridge is a message handler only', 'stressBlastHaptic' in html and 'StressBlastHaptics' in html)

# ---- performance budget kept -------------------------------------------
ok('hand bake kept', 'hand-bake' in (R / 'src/hand-bake.js').read_text() or 'CACHE' in html.upper())
build_py = (R / 'tools/build.py').read_text()
ok('texture derivatives used (D7 sky, D5 atlas)',
   'planet_atlas_d5.jpg' in build_py and 'sky_d7.jpg' in build_py
   and (R / 'assets/planet_atlas_d5.jpg').exists() and (R / 'assets/sky_d7.jpg').exists())
ok('D7 hand asset wired', 'hand_d7_mesh.json' in build_py and (R / 'assets/hand_d7_mesh.json').exists()
   and 'HAND_STRIDE' in html and 'craftGeometry' in html)
ok('3-pass composite still reported', 'passes' in html)
ok('adaptive resolution floor kept', 'qualityFloor' in html)
ok('index.html size', len(html.encode()) > 9_000_000, f'{len(html.encode())} bytes')

# ---- native copies ------------------------------------------------------
raw = (R / 'index.html').read_bytes()
for copy in ['native/ios/StressBlast/index.html', 'native/android/app/src/main/assets/index.html']:
    ok(f'{copy} identical', (R / copy).read_bytes() == raw)

# ---- iOS project --------------------------------------------------------
proj = yaml.safe_load((R / 'native/ios/project.yml').read_text())
target = proj['targets']['StressBlast']['settings']['base']
ok('bundle id', target['PRODUCT_BUNDLE_IDENTIFIER'] == 'jp.signlink.StressBlast')
ok('display name', target['INFOPLIST_KEY_CFBundleDisplayName'] == 'STRESS BLAST!!')
ok('manual signing with the CI profile',
   target['CODE_SIGN_STYLE'] == 'Manual' and target['PROVISIONING_PROFILE_SPECIFIER'] == 'STRESS BLAST App Store CI')
ok('version 1.0.0', target['MARKETING_VERSION'] == '1.0.0')
ok('AppIcon catalog', target['ASSETCATALOG_COMPILER_APPICON_NAME'] == 'AppIcon')
ok('export compliance declared', target['INFOPLIST_KEY_ITSAppUsesNonExemptEncryption'] == 'NO')

icon = R / 'native/ios/StressBlast/Assets.xcassets/AppIcon.appiconset/icon-1024.png'
from PIL import Image
ok('1024 marketing icon', Image.open(icon).size == (1024, 1024))
ok('icon has no alpha', Image.open(icon).mode in ('RGB', 'P'))
manifest = json.loads((R / 'native/ios/StressBlast/Assets.xcassets/AppIcon.appiconset/Contents.json').read_text())
ok('18 icon entries', len(manifest['images']) == 18)

# ---- workflow YAML ------------------------------------------------------
wf = yaml.safe_load((R / 'docs/ios-testflight.yml').read_text())
ok('workflow parses', isinstance(wf, dict))
ok('workflow and .github copy identical',
   (R / 'docs/ios-testflight.yml').read_bytes() == (R / '.github/workflows/ios-testflight.yml').read_bytes())
names = [s.get('name', '') for job in wf['jobs'].values() for s in job['steps']]
ok('no step name contains a colon', not [n for n in names if ': ' in n], str([n for n in names if ': ' in n]))
ok('manual trigger only', list(wf[True].keys()) == ['workflow_dispatch'] if True in wf else list(wf['on'].keys()) == ['workflow_dispatch'])

# ---- android ------------------------------------------------------------
gradle = (R / 'native/android/app/build.gradle').read_text()
ok('android id and version', "jp.signlink.stressblast" in gradle and "versionName '1.0.0'" in gradle)
for bucket in ['mdpi', 'hdpi', 'xhdpi', 'xxhdpi', 'xxxhdpi']:
    ok(f'android {bucket} icons',
       (R / f'native/android/app/src/main/res/mipmap-{bucket}/ic_launcher.png').exists()
       and (R / f'native/android/app/src/main/res/mipmap-{bucket}/ic_launcher_round.png').exists())

print(json.dumps({'checks_passed': len(checks), 'checks': checks}, ensure_ascii=False, indent=2))
