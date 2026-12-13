"""Fixed pixel resolution/LOD, identical randomized scene, real WebGL software-rendered comparison.
Usage: xvfb-run -a python tools/benchmark_D4.py BASE/index.html index.html evidence/D4_benchmark.json
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys,statistics,math,tempfile,os
paths=[Path(x).resolve() for x in sys.argv[1:3]];out=Path(sys.argv[3]);results=json.loads(out.read_text()) if os.environ.get("RESUME") and out.exists() else {}
def stats(a):
 t=sorted(x['dt'] for x in a); n=len(t)
 return {'samples':n,'meanFps':1000/statistics.mean(t),'medianMs':statistics.median(t),'p95Ms':t[math.ceil(n*.95)-1],'p99Ms':t[math.ceil(n*.99)-1],'drawCallsMedian':statistics.median(x['calls'] for x in a),'drawCallsMax':max(x['calls'] for x in a),'fracturesMax':max(x['fractures'] for x in a),'instancedFracturesMax':max(x['batch'] for x in a)} if n else {}
with tempfile.TemporaryDirectory() as td, sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=False,args=['--no-sandbox','--disable-gpu-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);
 for label,path in [('D3',paths[0]),('D4',paths[1])]:
  runs=results.get(label,[])
  for rep in range(len(runs),int(os.environ.get("REPS","2"))):
   page=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   html=path.read_text().replace('if(slowFrames>','if(false&&slowFrames>').replace('if(fastFrames>','if(false&&fastFrames>').replace('<script>','<script>let d4Seed=391;Math.random=()=>{d4Seed=(Math.imul(d4Seed,1664525)+1013904223)>>>0;return d4Seed/4294967296};',1)
   page.set_content(html,wait_until='domcontentloaded');page.evaluate("if(screen==='opening')show('home')");page.click('#start');page.wait_for_function('gpuInfo.textureCount===4&&audioDiagnostics.sampleReady===12');page.evaluate('qualityScale=1;resize()');page.wait_for_timeout(700)
   meta=page.evaluate("()=>({renderer:gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),resolution:[canvas.width,canvas.height],qualityScale,textureBytes:gpuInfo.textureBytes??null,targetBytes:gpuInfo.targetBytes??null,atlasFallbackAllocated:atlasPixels!==null})")
   assert meta['resolution']==[390,844],meta
   raw=page.evaluate('''async()=>{async function measure(which,ms){return new Promise(resolve=>{let rows=[],prev=null,start=performance.now();function tick(now){if(now-start>=ms){resolve(rows);return}if(prev!==null&&phase===which)rows.push({dt:now-prev,calls:gpuInfo.drawCalls,fractures:gpuInfo.fracturedPlanets,batch:gpuInfo.instancedFractures||0});prev=now;requestAnimationFrame(tick)}requestAnimationFrame(tick)})}let idle=await measure('idle',2500);begin(performance.now()-800,'benchmark');fire(performance.now());let fireFrames=await measure('fire',2200);return {idle,fire:fireFrames,heap:performance.memory?.usedJSHeapSize??null}}''')
   run={'meta':meta,'idle':stats(raw['idle']),'fire':stats(raw['fire']),'heap':raw['heap'],'raw':raw,'errors':errors};runs.append(run);print(label,rep+1,run['idle'],run['fire'],flush=True);page.close();results[label]=runs;out.write_text(json.dumps(results,indent=2))
  results[label]=runs
 b.close()
out.write_text(json.dumps(results,indent=2))
