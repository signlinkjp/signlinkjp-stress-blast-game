from pathlib import Path
import base64
r=Path(__file__).resolve().parents[1]; s=(r/'index.html').read_text()
s=s.replace('Space release / prototype','Space release / visual lab B').replace('let W=1,H=1','let W=1,H=1')
s=s.replace('i<37','i<49').replace('length:520','length:680').replace('2600000/(W*H)','1800000/(W*H)')
# Larger hero planets, distinct sizes, maintain Earth protection.
s=s.replace('planets.sort((a,b)=>b.z-a.z);','planets[0].x=-.59;planets[0].y=-.38;planets[0].z=1.35;planets[0].r=.34;planets[0].ring=true;planets[1].x=.65;planets[1].y=-.15;planets[1].z=1.5;planets[1].r=.31;planets.sort((a,b)=>b.z-a.z);')
s=s.replace('planets.push({x:-.70,y:-.42','planets.push({x:-.66,y:.50')
# cached nebula overlay in fallback; GPU existing shader remains.
neb=base64.b64encode((r/'assets/nebula.jpg').read_bytes()).decode(); hand=base64.b64encode((r/'assets/hand_fallback.png').read_bytes()).decode(); mesh=(r/'assets/hand_mesh.json').read_text()
insert='''
const nebulaImage=new Image();nebulaImage.src='data:image/jpeg;base64,NEB';
const handImage=new Image();handImage.src='data:image/png;base64,HAND';
const handParts=MESH;
function makeHandRenderer(){try{
 const c=document.createElement('canvas');c.width=530;c.height=620;const g=c.getContext('webgl',{alpha:true,antialias:true,premultipliedAlpha:true,preserveDrawingBuffer:true});if(!g)return null;
 const vs=`attribute vec3 pos,nor;attribute float mat;varying vec3 N,P;varying float M;uniform float energy;void main(){vec3 p=pos;P=p;N=nor;M=mat;gl_Position=vec4((p.x+45.)/265.*2.-1.,1.-(p.y+10.)/310.*2.,-p.z/85.,1.);}`;
 const fs=`precision mediump float;varying vec3 N,P;varying float M;uniform float energy;void main(){vec3 n=normalize(N);vec3 l=normalize(vec3(-.4,-.55,.73));float d=max(0.,dot(n,l));float spec=pow(max(0.,dot(n,normalize(l+vec3(0.,0.,1.)))),M>.5?48.:26.);float rim=pow(1.-max(0.,n.z),2.);float grain=fract(sin(dot(P.xy,vec2(12.9898,78.233)))*43758.5453);vec3 skin=mix(vec3(.73,.48,.39),vec3(.88,.66,.60),M);vec3 col=skin*(.37+.68*d)+spec*.15+rim*vec3(.08,.15,.28)+(.015*(grain-.5));float bounce=exp(-length(P.xy)/54.)*energy;col+=bounce*vec3(.13,.38,.65);gl_FragColor=vec4(col,1.);}`;
 function sh(type,src){let a=g.createShader(type);g.shaderSource(a,src);g.compileShader(a);if(!g.getShaderParameter(a,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(a));return a}
 let p=g.createProgram();g.attachShader(p,sh(g.VERTEX_SHADER,vs));g.attachShader(p,sh(g.FRAGMENT_SHADER,fs));g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));g.useProgram(p);let energy=g.getUniformLocation(p,'energy');let attrs=['pos','nor','mat'].map(a=>g.getAttribLocation(p,a));
 const buf=b64=>Uint8Array.from(atob(b64),x=>x.charCodeAt(0)).buffer;
 const parts=handParts.map(m=>{let v=g.createBuffer(),i=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,v);g.bufferData(g.ARRAY_BUFFER,new Float32Array(buf(m.v)),g.STATIC_DRAW);g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,i);g.bufferData(g.ELEMENT_ARRAY_BUFFER,new Uint16Array(buf(m.i)),g.STATIC_DRAW);return {v,i,count:m.count}});
 let prev=-1;g.enable(g.DEPTH_TEST);g.clearColor(0,0,0,0);g.viewport(0,0,c.width,c.height);c.addEventListener('webglcontextlost',e=>{e.preventDefault();app.dataset.handRenderer='baked';handRender=null});
 return e=>{e=Math.round(e*18)/18;if(e===prev)return c;prev=e;g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);g.uniform1f(energy,e);for(const m of parts){g.bindBuffer(g.ARRAY_BUFFER,m.v);g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,m.i);for(let j=0;j<3;j++){g.enableVertexAttribArray(attrs[j]);g.vertexAttribPointer(attrs[j],j===2?1:3,g.FLOAT,false,28,j===0?0:j===1?12:24)}g.drawElements(g.TRIANGLES,m.count,g.UNSIGNED_SHORT,0)}return c};
 }catch(e){console.warn('hand GPU fallback',e);return null}}
let handRender=makeHandRenderer();app.dataset.handRenderer=handRender?'webgl-mesh':'baked-mesh';
function nativePulse(pattern){try{if(window.webkit?.messageHandlers?.cosmicHaptic){window.webkit.messageHandlers.cosmicHaptic.postMessage(pattern);return true}if(window.CosmicHaptics){window.CosmicHaptics.pulse(JSON.stringify(pattern));return true}}catch(e){}return false}
'''.replace('NEB',neb).replace('HAND',hand).replace('MESH',mesh)
s=s.replace('function handGeometry()',insert+'\nfunction handGeometry()')
# insert after existing hand function and override via rename; use mesh based image, finger tip aligns.
s=s.replace('function drawHand(t,power){','function drawHandLegacy(t,power){',1)
pos=s.index('function rocket(') if s.index('function rocket(')>s.index('function drawHandLegacy') else s.index('let audio=null')
s=s[:pos]+'''function drawHand(t,power){const {scale:s,sign,x,y}=handGeometry();ctx.save();ctx.translate(x,y);ctx.scale(s*sign,s);const img=handRender?handRender(power):handImage;if(img.width>0)ctx.drawImage(img,-45,-12,265,310);else{ctx.restore();return drawHandLegacy(t,power)}ctx.restore();if(power>0){ctx.globalCompositeOperation='screen';glow(x,y,24+power*55,'87,195,255',.45);ctx.globalCompositeOperation='source-over'}return {x,y}}
'''+s[pos:]
# fallback texture backdrop overlay with alpha; do not hide target destruction visuals
s=s.replace("ctx.fillRect(0,0,W,H);for(let i=0;i<17;i++)","ctx.fillRect(0,0,W,H);if(nebulaImage.complete&&nebulaImage.naturalWidth){ctx.globalAlpha=.9;ctx.drawImage(nebulaImage,0,0,W,H);ctx.globalAlpha=1}for(let i=0;i<17;i++)")
# improve planet surface shader - molten cracks as destruction approaches, and atmosphere.
s=s.replace('uniform float seed,kind,ring,t;','uniform float seed,kind,ring,t,heat;')
s=s.replace('float spec=pow(max(0.,dot(reflect','float crack=1.-smoothstep(.015,.063,abs(fb(q*13.+seed)-.50));albedo=mix(albedo,vec3(1.,.19,.035),crack*heat);float spec=pow(max(0.,dot(reflect')
s=s.replace('gl_FragColor=vec4(col,1.);}`;\nfunction program','col+=vec3(1.,.24,.025)*crack*heat*.68;gl_FragColor=vec4(col,1.);}`;\nfunction program')
s=s.replace("'kind','ring','t']);function use","'kind','ring','t','heat']);function use")
s=s.replace('gl.uniform1f(pu.ring,o.ring?1:0);','gl.uniform1f(pu.ring,o.ring?1:0);gl.uniform1f(pu.heat,phase===\'fire\'&&!o.earth?clamp(1-(o.at-performance.now())/400,0,1):0);')
# higher quality composited energy trails, broken rock fragments, expanding shock front.
s=s.replace('function burst(x,y,r,seed){','function burstLegacy(x,y,r,seed){',1)
s=s.replace('function fire(now){', '''function burst(x,y,r,seed){burstLegacy(x,y,r,seed);let count=settings.reduced?4:Math.min(22,Math.round(8+r*.32));for(let j=0;j<count;j++){const a=rnd(0,6.283),v=rnd(20,70)+r*.75;particles.push({rock:true,x:x+Math.cos(a)*r*.35,y:y+Math.sin(a)*r*.35,vx:Math.cos(a)*v,vy:Math.sin(a)*v,age:0,life:rnd(.45,1.25),size:rnd(2,Math.max(3,r*.22)),angle:a,spin:rnd(-5,5),color:'255,157,87'})}if(particles.length>1900)particles.splice(0,particles.length-1900)}
function fire(now){''')
s=s.replace('ctx.strokeStyle=`rgba(${p.color},${a})`;ctx.lineWidth=p.size*a+.4;','''if(p.rock){ctx.globalCompositeOperation='source-over';ctx.save();ctx.translate(p.x,p.y);ctx.rotate(p.angle+p.spin*p.age);ctx.globalAlpha=a;ctx.fillStyle='#6b4238';ctx.strokeStyle='#ffb76b';ctx.lineWidth=.8;ctx.beginPath();ctx.moveTo(-p.size*.7,-p.size*.45);ctx.lineTo(p.size*.6,-p.size*.65);ctx.lineTo(p.size*.8,p.size*.12);ctx.lineTo(-p.size*.2,p.size*.8);ctx.closePath();ctx.fill();ctx.stroke();ctx.restore();ctx.globalCompositeOperation='screen';continue}ctx.strokeStyle=`rgba(${p.color},${a})`;ctx.lineWidth=p.size*a+.4;''')
s=s.replace('ctx.strokeStyle=`rgba(170,217,255,${a*.7})`;','ctx.strokeStyle=`rgba(170,217,255,${a*.7})`;if(!settings.reduced){ctx.lineWidth=3;ctx.beginPath();ctx.arc(w.x,w.y,r*1.18,0,6.283);ctx.stroke();glow(w.x,w.y,Math.max(1,r*.52),\'255,223,174\',a*.7)}')
s=s.replace('function charging(t,p){','function charging(t,p){')
s=s.replace("ctx.strokeStyle='#b5ddff9e';",'''if(!settings.reduced){for(let k=0;k<3;k++){ctx.strokeStyle=`rgba(${k===1?'194,151,255':'123,220,255'},${.18+p*.37})`;ctx.lineWidth=1+k*.35;ctx.beginPath();ctx.ellipse(x,y,r*(.95+k*.27),r*(.31+k*.1),t*(.3+k*.15)+k*1.1,0,6.283);ctx.stroke()}}glow(x,y,r*.47,'220,245,255',.8);ctx.strokeStyle='#b5ddff9e';''')
s=s.replace('ctx.restore();ctx.globalCompositeOperation=\'screen\';glow(x,y,Math.max(1,90*intensity)', '''if(!settings.reduced){for(let i=0;i<5;i++){let u=(q*2.6+i*.19)%1;ctx.strokeStyle=`rgba(182,220,255,${.35*(1-u)*intensity})`;ctx.lineWidth=2;ctx.beginPath();ctx.ellipse(u*L,0,w*(.12+u*.12),w*(1.3+u*2.4),0,0,6.283);ctx.stroke()}}ctx.restore();ctx.globalCompositeOperation='screen';glow(x,y,Math.max(1,90*intensity)''')
# native bridge and stage haptics; no vibration after navigation/abort.
s=s.replace('if(settings.vibration&&navigator.vibrate)try{navigator.vibrate(pattern)}catch(e){}','if(settings.vibration&&!nativePulse(Array.isArray(pattern)?pattern:[pattern])&&navigator.vibrate)try{navigator.vibrate(pattern)}catch(e){}')
s=s.replace('if(navigator.vibrate)try{navigator.vibrate(0)}catch(e){}','nativePulse([0]);if(navigator.vibrate)try{navigator.vibrate(0)}catch(e){}')
s=s.replace('let audio=null,master=null','let chargeStep=-1;let audio=null,master=null')
s=s.replace('chargeAt=now;chargeMs=0;','chargeAt=now;chargeMs=0;chargeStep=-1;')
s=s.replace('const elapsed=now-chargeAt;if(elapsed>=MAX)','const elapsed=now-chargeAt;const step=Math.floor(elapsed/2500);if(step>chargeStep){chargeStep=step;if(step>0)vibrate(12+step*5)}if(elapsed>=MAX)')
# Audio stereo panning and sub/bass and limiter; cache noise rather than allocate each burst.
s=s.replace('master.gain.value=.23','master.gain.value=.28')
s=s.replace('master.connect(compressor);compressor.connect(audio.destination)','compressor.threshold.value=-16;compressor.knee.value=12;compressor.ratio.value=8;compressor.attack.value=.003;compressor.release.value=.18;master.connect(compressor);compressor.connect(audio.destination)')
s=s.replace('function noise(dur,vol,delay=0){','let noiseBank=null;function noise(dur,vol,delay=0,pan=0){')
start=s.index('const length=Math.ceil(audio.sampleRate*dur)');end=s.index('const src=audio.createBufferSource()',start)
s=s[:start]+'''if(!noiseBank){const length=audio.sampleRate*3,b=audio.createBuffer(1,length,audio.sampleRate),data=b.getChannelData(0);let prev=0;for(let i=0;i<length;i++){prev=(prev+Math.random()*.32-.16)/1.11;data[i]=prev*2;}noiseBank=b}const b=noiseBank;'''+s[end:]
s=s.replace('filter.connect(g);g.connect(master);trackNode(src);src.start(t)','filter.connect(g);if(audio.createStereoPanner){const stereo=audio.createStereoPanner();stereo.pan.value=pan;g.connect(stereo);stereo.connect(master)}else g.connect(master);trackNode(src);src.start(t,Math.random()*.5,dur)')
s=s.replace('function fireAudio(){tone(110,26,1.7,.62','function fireAudio(){tone(64,36,2.25,.34,\'sine\');tone(110,26,1.7,.62')
s=s.replace('noise(.35,.21,i*.31+.17)','noise(.52,.26,i*.31+.17,Math.sin(i*2.4)*.8)')
# performance telemetry and pause on context loss (world only fallback)
s=s.replace('function render(now){','let frameTimes=[];window.CosmicMetrics=()=>({renderer:app.dataset.renderer,handRenderer:app.dataset.handRenderer,frames:frameTimes.length,medianMs:[...frameTimes].sort((a,b)=>a-b)[Math.floor(frameTimes.length/2)]||0,particles:particles.length,planetCount:planets.length});function render(now){if(lastFrame&&now-lastFrame<250){frameTimes.push(now-lastFrame);if(frameTimes.length>120)frameTimes.shift()}')
# hide developer labels only in result unchanged; native back cancels charge; safe reduced mode lower flash.
s=s.replace("if(!settings.reduced&&q<.12)","if(!settings.reduced&&q<.08)").replace('(.12-q)*1.7','(.08-q)*1.25')
(r/'index.html').write_text(s)
