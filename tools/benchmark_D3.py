from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys,statistics
path=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]); result={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=False,args=['--no-sandbox','--disable-gpu-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);page=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1);page.set_content(path.read_text().replace('if(slowFrames>18','if(false&&slowFrames>18').replace('if(fastFrames>420','if(false&&fastFrames>420').replace('<script>', '<script>let d3Seed=391;Math.random=()=>{d3Seed=(Math.imul(d3Seed,1664525)+1013904223)>>>0;return d3Seed/4294967296};',1));page.wait_for_timeout(400);page.click('#enter');page.click('#start');page.wait_for_function('gpuInfo.textureCount>=4');page.evaluate('qualityScale=.75;slowFrames=-1000000;fastFrames=-1000000;resize()');page.wait_for_timeout(1000)
 result['renderer']=page.evaluate("gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)");result['viewport']=[390,844];result['deviceScaleFactor']=1;result['scale']=.75
 for label in ['idle','fire']:
  if label=='fire':page.mouse.move(190,400);page.mouse.down();page.wait_for_timeout(800);page.mouse.up()
  page.evaluate('''window.benchTimes=[];window.benchActive=true;let previous=performance.now();function benchTick(now){if(!window.benchActive)return;window.benchTimes.push(now-previous);previous=now;requestAnimationFrame(benchTick)}requestAnimationFrame(benchTick);frameTimes=[]''');page.wait_for_timeout(3000 if label=='idle' else 1800)
  a=page.evaluate('''()=>{window.benchActive=false;return {times:window.benchTimes.slice(1),metrics:CosmicMetrics(),width:canvas.width,height:canvas.height,heap:performance.memory?.usedJSHeapSize??null,phase}}''');t=sorted(a.pop('times'));a.update(samples=len(t),meanFps=1000/statistics.mean(t) if t else None,medianMs=statistics.median(t) if t else None,p95Ms=t[min(len(t)-1,int(.95*len(t)))] if t else None,p99Ms=t[min(len(t)-1,int(.99*len(t)))] if t else None);result[label]=a
 b.close()
out.write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
