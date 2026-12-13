from pathlib import Path
import os,json
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];E=R/'evidence'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':1280,'height':720});page.set_content((R/'index.html').read_text());page.wait_for_function('gpuInfo.textureCount===4');page.click('#enter');page.click('#start');page.clock.install();page.mouse.move(640,400);page.mouse.down();page.clock.fast_forward(18000);page.screenshot(path=str(E/'C_cinematic_charge.png'));page.mouse.up();page.clock.fast_forward(350);page.screenshot(path=str(E/'C_cinematic_beam.png'));page.clock.fast_forward(2650);page.screenshot(path=str(E/'C_cinematic_result.png'))
 print(json.dumps(page.evaluate('CosmicMetrics()'),indent=2));b.close()
