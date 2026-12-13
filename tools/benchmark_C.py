from pathlib import Path
import os,json
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':390,'height':844});page.set_content((R/'index.html').read_text());page.wait_for_function('gpuInfo.textureCount===4');page.click('#enter');page.click('#start')
 result=page.evaluate('''async()=>{const samples=[];let last;await new Promise(resolve=>{function tick(t){if(last!==undefined)samples.push(t-last);last=t;if(samples.length>=120)resolve();else requestAnimationFrame(tick)}requestAnimationFrame(tick)});const sorted=[...samples].sort((a,b)=>a-b);return {samples:120,medianMs:sorted[60],p95Ms:sorted[114],averageFps:120000/samples.reduce((a,b)=>a+b,0),metrics:CosmicMetrics(),context:'Chromium 131 headless shell / SwiftShader SOFTWARE GPU, 390x844 CSS pixels; idle gameplay; adaptive resolution enabled. Not phone FPS.'}}''')
 (R/'evidence/software-benchmark.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));b.close()
