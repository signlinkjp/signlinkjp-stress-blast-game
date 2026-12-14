// No.001-D. WebGL1 depth-tested spherical meshes, solid crust fragments and HDR post FX.
// Textures: Solar System Scope / CC BY 4.0. See in-app credits and licenses/.
let renderGL=null;
const gpuInfo={instancedFractures:0,instanceUploads:0,textureBytes:0,targetBytes:0,hdr:false,bloom:false,textureCount:0,drawCalls:0,meshTriangles:0,meshPlanets:0,fracturedPlanets:0,crustSectors:128,volumeSamples:0,handTriangles:0,beamTriangles:0,sharedDepth:true,errors:[],qualityScale:1,passes:0,handBakeMode:'none',handBakeBytes:0,handBakes:0,handBakeTriangles:0,handQuadDraws:0};
function initSpaceRenderer(){
 if(!gl)return null;
 const g=gl;
 function shader(type,s){const sh=g.createShader(type);g.shaderSource(sh,s);g.compileShader(sh);if(!g.getShaderParameter(sh,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(sh));return sh;}
 function program(v,f){const p=g.createProgram();const a=shader(g.VERTEX_SHADER,v),b=shader(g.FRAGMENT_SHADER,f);g.attachShader(p,a);g.attachShader(p,b);g.linkProgram(p);g.deleteShader(a);g.deleteShader(b);if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));return p;}
 const vs=`attribute vec2 a;varying vec2 uv;void main(){uv=a*.5+.5;gl_Position=vec4(a,0.,1.);}`;
 const common=`precision highp float;
 float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
 float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=noise(p)*a;p=p*2.03+13.7;a*=.5;}return s;}
 vec3 linearize(vec3 c){return pow(c,vec3(2.2));}
 vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}`;
 // D7: aspect-correct three-layer parallax of the nebula backdrop, so the star cloud
 // keeps its shape and gains depth instead of being stretched to the screen.
 const bg=program(vs,common+`varying vec2 uv;uniform sampler2D sky;uniform float t,fade,skyReady;uniform vec2 res;
 vec3 skyAt(vec2 q){vec2 s=vec2(clamp(q.x,.002,.998),clamp(q.y,.002,.998));return linearize(texture2D(sky,s).rgb);}
 void main(){vec2 p=(uv-.5)*vec2(res.x/res.y,1.);
 float aspect=res.x/res.y;
 vec2 far=vec2(.10+p.x*.78+t*.0004,.50+p.y*.96);
 vec2 mid=vec2(.46+p.x*.60+t*.0009+sin(t*.021)*.012,.46+p.y*.78);
 vec2 near=vec2(.82+p.x*.34+t*.0017+sin(t*.013)*.02,.40+p.y*.56);
 vec3 a=skyAt(far);vec3 b=skyAt(mid);vec3 c=skyAt(near);
 float fil=smoothstep(.05,.42,max(a.r,max(a.g,a.b)));
 vec3 col=a*(.85+fil*.45)+b*.42+c*.30;
 col+=c*c*.55*fade;
 col*=vec3(.97,1.03,1.11);
 gl_FragColor=vec4(vec3(.003,.005,.013)+col*2.05*fade*skyReady,1.);}`);
 const planetVS=`attribute vec3 aPos,aNormal,aSector;attribute float aKind;
 varying vec3 N,local;varying float kind;uniform vec2 center,res;uniform float radius,depth,worldRadius,breakup,seed;
 vec3 spin(vec3 p,vec3 ax,float a){return p*cos(a)+cross(ax,p)*sin(a)+ax*dot(ax,p)*(1.-cos(a));}
 void main(){kind=aKind;local=aPos;vec3 p=aPos;vec3 n=aNormal;
 if(breakup>0.){vec3 ax=normalize(cross(aSector,vec3(.33,.71,.21))+vec3(.01));float r=fract(sin(dot(aSector,vec3(12.7,71.2,38.9))+seed)*43758.5453);float seconds=breakup*.95;float a=seconds*(2.+r*6.);vec3 velocity=aSector*(2.2+r*3.4)+ax*(r-.5)*1.1;vec3 drift=velocity*seconds*.65+vec3(0.,-.15,0.)*seconds*seconds*.5;p=spin(p-aSector,ax,a)*(1.-breakup*.19)+aSector+drift;n=spin(n,ax,a);}
 N=n;float z=max(max(.25,depth*mix(.18,.58,step(.001,breakup))),depth-p.z*worldRadius);float perspective=depth/z;
 vec2 pixel=center+vec2(p.x,-p.y)*radius*perspective;vec2 ndc=pixel/res*vec2(2.,-2.)+vec2(-1.,1.);
 gl_Position=vec4(ndc*z,((z-.25)/14.*2.-1.)*z,z);}`;
 const planetFS=common+`varying vec3 N,local;varying float kind;uniform sampler2D atlas,clouds,night;uniform float slot,t,heat,seed,earth,ready,breakup;uniform vec3 base;uniform float shotLight;uniform vec2 impactDir;
 void main(){vec3 n=normalize(N),v=vec3(0.,0.,1.),l=normalize(vec3(-.65,.47,.68)),h=normalize(v+l);float nl=max(dot(n,l),0.);
 if(kind>1.5){float rr=length(local);float g=.52+.24*sin(rr*170.)+.13*sin(rr*57.);gl_FragColor=vec4(vec3(.56,.38,.22)*g*(.65+nl),.84*(1.-breakup));return;}
 if(kind>.5){
  // D7: solid interior of a broken shell — cooled basalt with a molten seam network
  // that is hottest at the impact and dims as the fragment flies and cools.
  vec3 pn=normalize(N);float rim=pow(1.-max(pn.z,0.),2.5);
  float dist=length(local.xy-impactDir);
  float core=exp(-dist*1.9);
  float temp=clamp(heat*(1.05-breakup*.75),0.,1.);
  float f1=fb(local.xy*7.5+local.z*4.1+seed),f2=fb(local.xy*17.-local.z*6.3+seed*1.7);
  float crack=1.-smoothstep(.012,.055,abs(f1-.5));
  float fine=1.-smoothstep(.006,.028,abs(f2-.47));
  float glow=clamp(crack*.55+fine*.22,0.,.9);
  vec3 rock=mix(vec3(.030,.024,.022),vec3(.070,.050,.042),f2);
  rock+=vec3(.030,.012,.008)*f1;
  vec3 hot=mix(vec3(1.35,.16,.02),vec3(2.4,.62,.10),clamp(glow*.8+rim*.45,0.,1.));
  vec3 col=mix(rock,rock*1.9+.015,pn.z*.45);
  col+=hot*glow*temp*(.45+.75*(1.-dist*.5));
  col+=hot*rim*temp*.45;
  col+=vec3(.85,.22,.03)*temp*core*.55;
  col*=mix(.28,1.,clamp(1.-breakup*.45,0.,1.));
  gl_FragColor=vec4(col,1.);return;}
 vec3 p=normalize(local);vec2 st=vec2(fract(atan(p.x,p.z)/6.283185+.5+t*.004+seed*.017),.5-asin(clamp(p.y,-1.,1.))/3.141593);
 vec2 tile=vec2(mod(slot,4.),floor(slot/4.));vec2 at=(tile+mix(vec2(.002),vec2(.998),st))/vec2(4.,2.);
 vec3 albedo=mix(base*.45,linearize(texture2D(atlas,at).rgb),ready);
 float cloud=earth>.5?texture2D(clouds,vec2(fract(st.x+t*.002),st.y)).r:0.;albedo=mix(albedo,vec3(.8),smoothstep(.22,.85,cloud)*.83);
 float rough=mix(.82,.23,earth*step(albedo.r*1.25,albedo.b)*(1.-cloud));float a2=pow(rough,4.),nv=max(dot(n,v),.001),nh=max(dot(n,h),0.),vh=max(dot(v,h),0.);float D=a2/(3.141593*pow(nh*nh*(a2-1.)+1.,2.));float k=pow(rough+1.,2.)/8.;float G=(nl/(nl*(1.-k)+k))*(nv/(nv*(1.-k)+k));vec3 F=vec3(.04)+(1.-.04)*pow(1.-vh,5.);
 vec3 col=albedo*(.04+nl*1.55)+D*G*F/max(4.*nl*nv,.001)*nl*1.8;
 if(earth>.5){col+=linearize(texture2D(night,st).rgb)*(1.-smoothstep(-.12,.18,dot(n,l)))*1.5;}col+=vec3(.06,.23,.6)*pow(1.-max(n.z,0.),3.)*(.2+nl)*mix(.15,1.,earth);
 if(heat>.001){float radial=length(p.xy-impactDir);float spread=smoothstep(radial-.25,radial+.18,heat*2.2);float field=fb(st*vec2(35.,21.)+seed);float cracks=1.-smoothstep(.009,.045,abs(field-.5));float gas=step(2.5,slot)*step(slot,4.5);vec3 magma=mix(vec3(5.2,.74,.08),vec3(2.0,.45,3.5),gas*.75);col+=magma*cracks*heat*spread;}
 col+=shotLight*pow(max(0.,dot(n,normalize(vec3(.1,-.65,.9)))),2.)*vec3(.22,.10,.76)*(1.-earth*.45);
 gl_FragColor=vec4(col,1.);}`;
 const planet=program(planetVS,planetFS);
 const inst=g.getExtension("ANGLE_instanced_arrays");
 // D4: one packed instance record for intact shells, heated shells, solid fragments and rings.
 const instanceVS=planetVS.replace("uniform vec2 center,res;uniform float radius,depth,worldRadius,breakup,seed;", "uniform vec2 res;attribute vec4 instA,instB,instC,instD;varying vec4 matA,matD;varying vec3 matB;\n#define center instA.xy\n#define radius instA.z\n#define depth instA.w\n#define worldRadius instB.x\n#define seed instB.y\n#define breakup instD.x\n").replace("kind=aKind;local=aPos;", "kind=aKind;local=aPos;matA=instB;matB=instC.xyz;matD=instD;");
 const instanceFS=planetFS.replace("uniform float slot,t,heat,seed,earth,ready,breakup;uniform vec3 base;uniform float shotLight;uniform vec2 impactDir;", "uniform float t,ready,shotLight;varying vec4 matA,matD;varying vec3 matB;\n#define slot matA.z\n#define earth matA.w\n#define seed matA.y\n#define heat matD.y\n#define breakup matD.x\n#define impactDir matD.zw\n#define base matB\n");
 let instPlanet=null;try{if(inst&&g.getParameter(g.MAX_VERTEX_ATTRIBS)>=8)instPlanet=program(instanceVS,instanceFS)}catch(e){console.warn("Instancing unavailable",String(e))}
 const instanceBuffer=g.createBuffer(),instanceData=new Float32Array(50*16);g.bindBuffer(g.ARRAY_BUFFER,instanceBuffer);g.bufferData(g.ARRAY_BUFFER,instanceData.byteLength,g.DYNAMIC_DRAW);gpuInfo.instancing=!!instPlanet;
 const starProgram=program(`attribute vec4 star;uniform float t,aspect,dpr,fire;varying float alpha;
 void main(){float z=star.z;vec2 xy=star.xy/z;xy.x+=sin(t*.065+star.w)*.018;gl_Position=vec4(xy*z,((z-.25)/14.*2.-1.)*z,z);gl_PointSize=clamp((2.3/z+fract(star.w*.37)*1.5)*dpr,1.,2.5*dpr);float cut=.10+fract(sin(star.w*93.1)*43758.54)*.65;alpha=(.3+.6*fract(star.w*.618))*(1.-smoothstep(cut,cut+.05,fire));}`,`precision highp float;varying float alpha;void main(){float d=length(gl_PointCoord-.5);gl_FragColor=vec4(vec3(.65,.83,1.)*1.6,alpha*(1.-smoothstep(.15,.5,d)));}`);
 const starBuffer=g.createBuffer();const starData=[];for(let i=0;i<960;i++){let z=3+hash(i*4+1)*9;starData.push((hash(i*4+2)*2-1)*z*1.1,(hash(i*4+3)*2-1)*z*1.1,z,i*.37+1);}g.bindBuffer(g.ARRAY_BUFFER,starBuffer);g.bufferData(g.ARRAY_BUFFER,new Float32Array(starData),g.STATIC_DRAW);
 const geometry=[createPlanetGeometry(8,4),createPlanetGeometry(16,8),createPlanetGeometry(32,16)].map(m=>{const result={sectors:m.sectors};for(const key of ['shell','inside','rings']){const b=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferData(g.ARRAY_BUFFER,m[key],g.STATIC_DRAW);result[key]={b,count:m[key].length/10};}return result;});
 // D1: scan, hand articulation, beam and shock rings share the planetary depth attachment.
 // D5: the scanned hand keeps all 50,000 triangles, but its lighting is precomputed per vertex
 // by a CPU port of the D4 fragment shader (hand-bake.js). The fragment stage is a pass-through.
 // D7: the scan keeps its 50,000 triangles; the vertex record also carries the masks
 // measured offline (ao / nail / along / side / crease) so the skin shader below can
 // draw nails, knuckles and pores exactly where the scan has them.
 const HAND_STRIDE=11;
 // Baked at twice the layout resolution once per layout: the quad samples it back at
 // 1x, which anti-aliases the silhouette and keeps pores sharp.
 const HAND_BAKE_SUPERSAMPLE=1.7;
 const handVS=`attribute vec3 pos,nor;attribute float aAO,aNail,aAlong,aSide,aCrease;
 varying vec3 vPos,vNor;varying float vAO,vNail,vAlong,vSide,vCrease;
 uniform vec2 origin,res;uniform float scale,sign,pose,recoil;
 void main(){vec3 p=pos;float a=recoil*.020+pose*.009*smoothstep(12.,150.,p.y);vec2 q=p.xy;p.xy=mat2(cos(a),sin(a),-sin(a),cos(a))*q;
 vPos=p;vNor=nor;vAO=aAO;vNail=aNail;vAlong=aAlong;vSide=aSide;vCrease=aCrease;
 float z=clamp(.85-p.z*.0025,.32,1.5);vec2 pixel=origin+vec2(p.x*sign,p.y)*scale*.85/z;vec2 ndc=pixel/res*vec2(2.,-2.)+vec2(-1.,1.);gl_Position=vec4(ndc*z,((z-.25)/14.*2.-1.)*z,z);}`;
 const handFrag=`/* HAND_SHADER_C */`;
 const handP=program(handVS,handFrag);
 const decode=b64=>Uint8Array.from(atob(b64),x=>x.charCodeAt(0)).buffer;
 const handBuffers=C_ASSETS.handMesh.map(m=>{let v=g.createBuffer(),i=g.createBuffer();const verts=new Float32Array(decode(m.v));g.bindBuffer(g.ARRAY_BUFFER,v);g.bufferData(g.ARRAY_BUFFER,verts,g.STATIC_DRAW);g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,i);g.bufferData(g.ELEMENT_ARRAY_BUFFER,new Uint16Array(decode(m.i)),g.STATIC_DRAW);return {v,i,count:m.count}});
 let handCache=null;
 // The 50,000-triangle scan is rasterised once per layout into two small HDR textures
 // (base shading + energy bounce) and composited as a textured quad on later frames.
 function handRect(){const h=handGeometry(),s=h.scale*1.115,sg=h.sign;const xs=sg>0?[-42*s,180*s]:[-180*s,42*s];
  const x0=Math.max(0,Math.floor(h.x+xs[0])-2),x1=Math.min(W,Math.ceil(h.x+xs[1])+2),y0=Math.max(0,Math.floor(h.y-6*s)-2),y1=Math.min(H,Math.ceil(h.y+270*s)+2);
  return {x0,y0,w:Math.max(1,x1-x0),h:Math.max(1,y1-y0)};}
 function handScale(){return Math.max(1,Math.round(dpr*4)/4)*HAND_BAKE_SUPERSAMPLE}
 function releaseHandCache(){if(!handCache)return;for(const t of handCache.targets){g.deleteFramebuffer(t.fb);g.deleteTexture(t.t)}g.deleteRenderbuffer(handCache.depth);handCache=null;}
 function ensureHand(){const bd=handScale();if(handCache&&handCache.key===W+'x'+H+':'+bd+':'+settings.hand)return;releaseHandCache();
  const rect=handRect(),h=handGeometry(),tw=Math.max(1,Math.round(rect.w*bd)),th=Math.max(1,Math.round(rect.h*bd));
  const depth=g.createRenderbuffer();g.bindRenderbuffer(g.RENDERBUFFER,depth);g.renderbufferStorage(g.RENDERBUFFER,g.DEPTH_COMPONENT16,tw,th);
  const targets=[];for(let i=0;i<2;i++){const t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,tw,th,0,g.RGBA,targetType,null);const fb=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,fb);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,t,0);g.framebufferRenderbuffer(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.RENDERBUFFER,depth);if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error('Hand cache framebuffer incomplete');targets.push({t,fb});}
  handCache={key:W+'x'+H+':'+bd+':'+settings.hand,rect,targets,depth,scale:bd};
  gpuInfo.handBakeBytes=tw*th*(gpuInfo.hdr?8:4)*2;
  for(let i=0;i<2;i++){g.bindFramebuffer(g.FRAMEBUFFER,targets[i].fb);g.viewport(0,0,tw,th);g.clearColor(0,0,0,0);g.enable(g.DEPTH_TEST);g.depthMask(true);g.disable(g.BLEND);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
   g.useProgram(handP);v2(handP,'origin',(h.x-rect.x0)*bd,(h.y-rect.y0)*bd);v2(handP,'res',tw,th);f(handP,'scale',h.scale*bd);f(handP,'sign',h.sign);f(handP,'pose',.90);f(handP,'recoil',0);f(handP,'mode',i);f(handP,'energy',1);
   const pa=attr(handP,'pos'),na=attr(handP,'nor'),aa=attr(handP,'aAO'),ni=attr(handP,'aNail'),al=attr(handP,'aAlong'),si=attr(handP,'aSide'),cr=attr(handP,'aCrease');
   for(const m of handBuffers){g.bindBuffer(g.ARRAY_BUFFER,m.v);g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,m.i);
    g.enableVertexAttribArray(pa);g.vertexAttribPointer(pa,3,g.FLOAT,false,HAND_STRIDE*4,0);
    g.enableVertexAttribArray(na);g.vertexAttribPointer(na,3,g.FLOAT,false,HAND_STRIDE*4,12);
    g.enableVertexAttribArray(aa);g.vertexAttribPointer(aa,1,g.FLOAT,false,HAND_STRIDE*4,24);
    g.enableVertexAttribArray(ni);g.vertexAttribPointer(ni,1,g.FLOAT,false,HAND_STRIDE*4,28);
    g.enableVertexAttribArray(al);g.vertexAttribPointer(al,1,g.FLOAT,false,HAND_STRIDE*4,32);
    g.enableVertexAttribArray(si);g.vertexAttribPointer(si,1,g.FLOAT,false,HAND_STRIDE*4,36);
    g.enableVertexAttribArray(cr);g.vertexAttribPointer(cr,1,g.FLOAT,false,HAND_STRIDE*4,40);
    g.drawElements(g.TRIANGLES,m.count,g.UNSIGNED_SHORT,0);gpuInfo.drawCalls++;gpuInfo.handBakeTriangles+=m.count/3;}
   for(const a of [pa,na,aa,ni,al,si,cr])g.disableVertexAttribArray(a);}
  g.bindFramebuffer(g.FRAMEBUFFER,null);g.clearColor(0,0,0,1);gpuInfo.handBakes++;gpuInfo.handBakeMode='cached-bake';}
 const beamP=program(`attribute vec2 beamVertex;varying float axial,edge;uniform vec3 start,end;uniform vec2 res;uniform float width,progress,ring;
 void main(){axial=beamVertex.x;edge=beamVertex.y;float a=edge*6.2831853;vec3 axis=normalize(end-start);vec3 u=normalize(cross(axis,vec3(0.,1.,0.)));vec3 v=cross(axis,u);vec3 p=mix(start,end,axial*progress);float w=width*(.15+axial*1.25);if(ring>.5){p=mix(start,end,.87);w=width*(1.4+progress*7.)*(.96+axial*.08);}p+=(u*cos(a)+v*sin(a))*w;float z=max(.28,p.z);vec2 ndc=p.xy/z*2.*min(res.x,res.y)*.69/res;gl_Position=vec4(ndc*z,((z-.25)/14.*2.-1.)*z,z);}`,
 `precision highp float;varying float axial,edge;uniform float time,power,fade,ring;uniform vec3 beamTint;void main(){float spiral=.58+.42*sin(edge*37.699+axial*27.-time*15.);float pulse=.8+.2*sin(axial*35.-time*24.);float electric=pow(max(0.,sin(edge*18.85+axial*47.-time*23.+sin(axial*49.+time*8.)*1.7)),12.);float intensity=fade*(.55+.45*power)*(.48+.52*spiral)*pulse;if(ring>.5)intensity*=.7;vec3 color=mix(beamTint*3.2,vec3(4.7,4.9,5.1),pow(spiral,5.))+beamTint*2.6*electric;gl_FragColor=vec4(color*intensity,intensity*.58);}`);
 const tube=[];for(let j=0;j<20;j++)for(let i=0;i<24;i++){const a=j/20,b=(j+1)/20,c=i/24,d=(i+1)/24;tube.push(a,c,b,c,b,d,a,c,b,d,a,d)}const tubeBuffer=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,tubeBuffer);g.bufferData(g.ARRAY_BUFFER,new Float32Array(tube),g.STATIC_DRAW);
 function worldFromPixel(x,y,z){const f=Math.min(W,H)*.69;return [(x-W*.5)*z/f,(H*.5-y)*z/f,z]}
 const handQuad=program(`attribute vec2 a;varying vec2 vUV;uniform vec2 res,pivot;uniform vec4 rect;uniform float angle,z;
 void main(){vec2 uv=a*.5+.5;vUV=vec2(uv.x,1.-uv.y);vec2 p=rect.xy+uv*rect.zw;vec2 d=p-pivot;float c=cos(angle),s=sin(angle);p=pivot+vec2(c*d.x-s*d.y,s*d.x+c*d.y);vec2 ndc=p/res*vec2(2.,-2.)+vec2(-1.,1.);gl_Position=vec4(ndc*z,((z-.25)/14.*2.-1.)*z,z);}`,`precision highp float;varying vec2 vUV;uniform sampler2D base,glow;uniform float energy,photoMode,flip;uniform vec3 handLight;
 void main(){if(photoMode>.5){vec2 q=vec2(mix(vUV.x,1.-vUV.x,flip),1.-vUV.y);vec4 b=texture2D(base,q);if(b.a<.02)discard;vec3 col=pow(max(b.rgb,vec3(0.)),vec3(2.2))*1.65;float near=exp(-length((q-vec2(115./320.,30./340.))*vec2(1.,1.0625))*6.);col+=handLight*near*energy*.34;gl_FragColor=vec4(col*b.a,b.a);return;}vec4 b=texture2D(base,vUV);if(b.a<.02)discard;gl_FragColor=vec4((b.rgb+texture2D(glow,vUV).rgb*energy)*b.a,b.a);}`);
 function sceneHand(t,energy){const h=handGeometry(),photo=!!handPhoto.ready;if(!photo&&!handCache)return;const rect=photo?photoHandRect(h):handCache.rect,ang=(settings.reduced?0:(phase==='fire'?Math.exp(-(performance.now()-fireAt)/220):0)*.020+Math.sin(t*2)*.00015)*h.sign;
  g.useProgram(handQuad);g.bindBuffer(g.ARRAY_BUFFER,buffer);const qa=attr(handQuad,'a');g.enableVertexAttribArray(qa);g.vertexAttribPointer(qa,2,g.FLOAT,false,0,0);
  v2(handQuad,'res',W,H);g.uniform4f(loc(handQuad,'rect'),rect.x0,rect.y0,rect.w,rect.h);v2(handQuad,'pivot',h.x,h.y);f(handQuad,'angle',ang);f(handQuad,'z',.85);f(handQuad,'energy',energy);f(handQuad,'photoMode',photo?1:0);f(handQuad,'flip',h.sign<0?1:0);g.uniform3fv(loc(handQuad,'handLight'),phase==='fire'?shotTint:[.28,.57,1]);
  tex(handQuad,'base',photo?handPhoto.t:handCache.targets[0].t,0);tex(handQuad,'glow',photo?handPhoto.t:handCache.targets[1].t,1);
  // premultiplied blend so the 2x supersampled bake gives a soft silhouette
  g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);g.drawArrays(g.TRIANGLES,0,6);g.disable(g.BLEND);gpuInfo.drawCalls++;gpuInfo.handQuadDraws++;gpuInfo.handTriangles+=photo?2:50000;app.dataset.handRenderer=photo?'photo-sprite-webgl':'shared-webgl-scan';if(photo)gpuInfo.handBakeMode='photo-sprite';g.disableVertexAttribArray(qa);}
 // D7: perspective 3D spacecraft. Two small meshes, one draw each, lit by the same
 // key light as the planets; the engine throws a soft blue glow when the beam fires.
 const craftVS=`attribute vec3 pos,nor;attribute float mat;
 varying vec3 vNor,vPos;varying float vMat;
 uniform vec2 res,at;uniform float scale,depth,angle,roll;
 void main(){float c=cos(angle),s=sin(angle);
  vec3 q=vec3(pos.x*c+pos.z*s,pos.y,-pos.x*s+pos.z*c);
  vec3 m=vec3(nor.x*c+nor.z*s,nor.y,-nor.x*s+nor.z*c);
  float c2=cos(roll),s2=sin(roll);
  vec3 p=vec3(q.x*c2-q.y*s2,q.x*s2+q.y*c2,q.z);
  vec3 n=vec3(m.x*c2-m.y*s2,m.x*s2+m.y*c2,m.z);
  vNor=n;vPos=p;vMat=mat;
  float z=max(.25,depth+p.z*scale*.018);
  vec2 px=at+p.xy*scale;
  vec2 ndc=px/res*vec2(2.,-2.)+vec2(-1.,1.);
  gl_Position=vec4(ndc*z,((z-.25)/14.*2.-1.)*z,z);}`;
 const craftFS=`precision highp float;varying vec3 vNor,vPos;varying float vMat;
 uniform float heat,t;
 void main(){vec3 n=normalize(vNor),l=normalize(vec3(-.55,.62,.56));
  float nl=max(dot(n,l),0.),rim=pow(1.-max(n.z,0.),2.5);
  vec3 base=vec3(.62,.66,.74);
  if(vMat>1.5&&vMat<2.5)base=vec3(.07,.14,.42);
  else if(vMat>2.5&&vMat<3.5)base=vec3(.16,.17,.20);
  else if(vMat>3.5&&vMat<4.5)base=vec3(.72,.55,.20);
  else if(vMat>4.5)base=vec3(.78,.79,.82);
  vec3 col=base*(.10+.95*nl)+vec3(.05,.08,.14)*rim;
  if(vMat>1.5&&vMat<2.5)col+=vec3(.05,.10,.28)*pow(max(0.,sin(vPos.y*24.+vPos.x*6.)),8.);
  if(vMat>2.5&&vMat<3.5)col+=vec3(.25,.55,1.0)*heat*1.4;
  gl_FragColor=vec4(col,1.);}`;
 const craftP=program(craftVS,craftFS);
 function craftBuffer(arr){const b=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferData(g.ARRAY_BUFFER,arr,g.STATIC_DRAW);return {b,count:arr.length/7};}
 const craftMeshes={rocket:craftBuffer(craftGeometry('rocket')),satellite:craftBuffer(craftGeometry('satellite'))};
 function sceneCrafts(t){if(typeof craftLayout==='undefined')return;const heat=phase==='fire'?Math.max(0,1-(performance.now()-fireAt)/900):0;
  g.useProgram(craftP);v2(craftP,'res',W,H);f(craftP,'heat',heat);f(craftP,'t',t);
  const pa=attr(craftP,'pos'),na=attr(craftP,'nor'),ma=attr(craftP,'mat');
  for(let i=0;i<craftLayout.length;i++){const o=craftLayout[i],fr=fract((settings.reduced?0:t)*o.speed+o.offset);
   const x=-40+fr*(W+80),y=H*(o.v+Math.sin(fr*6.283+i)*.026);
   let hidden=false;for(const p of visiblePlanets){if(!p.earth&&Math.hypot(x-p.sx,y-p.sy)<p.sr*1.02){hidden=true;break}}
   if(hidden)continue;
   const scale=clamp(58/o.z,3,19)*Math.min(W,H)/390;
   const mesh=craftMeshes[o.type]||craftMeshes.rocket;
   g.bindBuffer(g.ARRAY_BUFFER,mesh.b);
   g.enableVertexAttribArray(pa);g.vertexAttribPointer(pa,3,g.FLOAT,false,28,0);
   g.enableVertexAttribArray(na);g.vertexAttribPointer(na,3,g.FLOAT,false,28,12);
   g.enableVertexAttribArray(ma);g.vertexAttribPointer(ma,1,g.FLOAT,false,28,24);
   v2(craftP,'at',x,y);f(craftP,'scale',scale);f(craftP,'depth',o.z);
   f(craftP,'angle',o.type==='satellite'?.30+i*.17:.55);
   f(craftP,'roll',o.type==='satellite'?.55+i*.22:(o.speed>0?-1.52:1.52));
   g.drawArrays(g.TRIANGLES,0,mesh.count);gpuInfo.drawCalls++;gpuInfo.craftDraws=(gpuInfo.craftDraws||0)+1;
   g.disableVertexAttribArray(pa);g.disableVertexAttribArray(na);g.disableVertexAttribArray(ma);}
 }
 function sceneBeam(t,q){const h=handGeometry(),p=clamp(chargeMs/MAX,0,1),target=beamTarget(t),a=worldFromPixel(h.x,h.y,.85),b=worldFromPixel(target.sx,target.sy,target.z);g.useProgram(beamP);g.bindBuffer(g.ARRAY_BUFFER,tubeBuffer);const at=attr(beamP,'beamVertex');g.enableVertexAttribArray(at);g.vertexAttribPointer(at,2,g.FLOAT,false,0,0);g.uniform3fv(loc(beamP,'start'),a);g.uniform3fv(loc(beamP,'end'),b);g.uniform3fv(loc(beamP,'beamTint'),shotTint);v2(beamP,'res',W,H);f(beamP,'time',t);f(beamP,'power',p);f(beamP,'progress',clamp(q*10,.04,1));g.enable(g.BLEND);g.blendFunc(g.SRC_ALPHA,g.ONE);g.depthMask(false);f(beamP,'ring',0);for(const [w,gain] of [[.055,1.0],[.14,.85],[.28,.42],[.44,.12]]){f(beamP,'width',w*(.65+p*.7));f(beamP,'fade',gain*(1-smoothstepJS(.55,1,q))*(settings.reduced?.42:1));g.drawArrays(g.TRIANGLES,0,tube.length/2);gpuInfo.drawCalls++;gpuInfo.beamTriangles+=tube.length/6;}f(beamP,'ring',1);f(beamP,'width',.12);f(beamP,'progress',q);f(beamP,'fade',(1-q)*.6*(settings.reduced?.3:1));g.drawArrays(g.TRIANGLES,0,tube.length/2);gpuInfo.drawCalls++;gpuInfo.beamTriangles+=tube.length/6;g.depthMask(true);g.disable(g.BLEND);g.disableVertexAttribArray(at);}
 function smoothstepJS(a,b,x){const v=clamp((x-a)/(b-a),0,1);return v*v*(3-2*v)}
 // D5: the charge-wave/glow work moved out of its own full-resolution pass into the composite pass.
 // Idle frames run the plain composite with no glow math at all; charge/fire use the fx variants.
 const glowFn=`vec3 glowAt(vec2 q,vec2 orgn){
 vec2 d=(q-orgn)*vec2(res.x/res.y,1.);float r=length(d);float glow=exp(-r*26.)*charge;float core=exp(-r*r*2400.)*charge;float arc=exp(-abs(r-(.024+.075*charge))*120.)*(.4+.6*pow(max(0.,sin(atan(d.y,d.x)*3.-t*2.)),3.))*charge;return (vec3(.30,.25,2.4)*glow+vec3(2.4,2.8,4.)*core+vec3(.40,.20,1.4)*arc)*mix(1.,.35,reduced);}`;
 const blurSrc=`varying vec2 uv;uniform sampler2D source;uniform vec2 stepUV;uniform float extract;
 vec3 tap(vec2 q){vec3 c=texture2D(source,q).rgb;return mix(c,max(c-vec3(.65),0.),extract);}`;
 const bloom=program(vs,common+blurSrc+`
 void main(){vec3 c=tap(uv)*.227027;c+=(tap(uv+stepUV*1.384615)+tap(uv-stepUV*1.384615))*.316216;c+=(tap(uv+stepUV*3.230769)+tap(uv-stepUV*3.230769))*.070270;gl_FragColor=vec4(c,1.);}`);
 const bloomFx=program(vs,common+`varying vec2 uv;uniform sampler2D source;uniform vec2 stepUV,origin,res;uniform float extract,charge,fire,t,reduced;
 ${glowFn}
 vec3 tap(vec2 q){vec3 c=texture2D(source,q).rgb+(extract>.5?glowAt(q,origin):vec3(0.));return mix(c,max(c-vec3(.65),0.),extract);}
 void main(){vec3 c=tap(uv)*.227027;c+=(tap(uv+stepUV*1.384615)+tap(uv-stepUV*1.384615))*.316216;c+=(tap(uv+stepUV*3.230769)+tap(uv-stepUV*3.230769))*.070270;gl_FragColor=vec4(c,1.);}`);
 const postVS=`varying vec2 uv;uniform sampler2D scene,bloom;uniform float reduced;`;
 const post=program(vs,common+postVS+`
 void main(){vec3 c=texture2D(scene,uv).rgb+texture2D(bloom,uv).rgb*mix(.48,.10,reduced);c=aces(c*1.15);c=pow(c,vec3(1./2.2));float vign=1.-.22*dot(uv-.5,uv-.5);gl_FragColor=vec4(c*vign,1.);}`);
 const postFx=program(vs,common+`varying vec2 uv;uniform sampler2D scene,bloom;uniform vec2 origin,res;uniform float charge,fire,t,reduced;
 ${glowFn}
 void main(){vec2 d=(uv-origin)*vec2(res.x/res.y,1.);float r=length(d);float wave=sin(r*70.-fire*24.)*exp(-abs(r-fire*.65)*18.);vec2 q=uv+normalize(d+vec2(.0001))*vec2(res.y/res.x,1.)*wave*.009*step(.001,fire)*(1.-reduced);
 vec3 col=texture2D(scene,clamp(q,0.,1.)).rgb+glowAt(uv,origin);
 col+=texture2D(bloom,uv).rgb*mix(.48,.10,reduced);col=aces(col*1.15);col=pow(col,vec3(1./2.2));float vign=1.-.22*dot(uv-.5,uv-.5);gl_FragColor=vec4(col*vign,1.);}`);
 const buffer=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,buffer);g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,-1,1,1,-1,1,1]),g.STATIC_DRAW);
 const U=new Map(),attributeCache=new Map();function attr(p,n){let m=attributeCache.get(p);if(!m){m=new Map();attributeCache.set(p,m)}if(!m.has(n))m.set(n,g.getAttribLocation(p,n));return m.get(n)}function loc(p,n){let key=U.get(p);if(!key){key={};U.set(p,key)}return Object.prototype.hasOwnProperty.call(key,n)?key[n]:(key[n]=g.getUniformLocation(p,n));}
 function use(p){g.useProgram(p);g.bindBuffer(g.ARRAY_BUFFER,buffer);const a=attr(p,'a');g.enableVertexAttribArray(a);g.vertexAttribPointer(a,2,g.FLOAT,false,0,0);}
 const f=(p,n,v)=>g.uniform1f(loc(p,n),v),v2=(p,n,x,y)=>g.uniform2f(loc(p,n),x,y);
 function tex(p,n,texture,unit){g.activeTexture(g.TEXTURE0+unit);g.bindTexture(g.TEXTURE_2D,texture);g.uniform1i(loc(p,n),unit);}
 function draw(){g.drawArrays(g.TRIANGLES,0,6);gpuInfo.drawCalls++;}
 function meshDraw(m){g.bindBuffer(g.ARRAY_BUFFER,m.b);for(const [name,n,offset] of [['aPos',3,0],['aNormal',3,12],['aSector',3,24],['aKind',1,36]]){const a=attr(planet,name);g.enableVertexAttribArray(a);g.vertexAttribPointer(a,n,g.FLOAT,false,40,offset);}g.drawArrays(g.TRIANGLES,0,m.count);gpuInfo.drawCalls++;gpuInfo.meshTriangles+=m.count/3;}
 function endMesh(){for(const n of ['aPos','aNormal','aSector','aKind']){const a=attr(planet,n);if(a>=0)g.disableVertexAttribArray(a);}}
 function drawInstanced(mesh,group,t,light,kind){if(!group.length)return;const p=instPlanet;g.useProgram(p);tex(p,'atlas',atlas.t,0);tex(p,'clouds',clouds.t,1);tex(p,'night',night.t,2);v2(p,'res',W,H);f(p,'t',t);f(p,'ready',atlas.ready);f(p,'shotLight',light);const active=[];g.bindBuffer(g.ARRAY_BUFFER,mesh.b);for(const [name,n,offset] of [['aPos',3,0],['aNormal',3,12],['aSector',3,24],['aKind',1,36]]){const a=attr(p,name);if(a<0)continue;g.enableVertexAttribArray(a);g.vertexAttribPointer(a,n,g.FLOAT,false,40,offset);active.push(a)}
 for(let i=0;i<group.length;i++){const o=group[i],j=i*16;instanceData[j]=o.sx;instanceData[j+1]=o.sy;instanceData[j+2]=o.sr;instanceData[j+3]=o.z;instanceData[j+4]=o.r;instanceData[j+5]=o.earth?0:o.seed;instanceData[j+6]=o.earth?0:o.slot??(o.ring?4:1+Math.floor(o.seed)%7);instanceData[j+7]=o.earth?1:0;instanceData[j+8]=o.color[0];instanceData[j+9]=o.color[1];instanceData[j+10]=o.color[2];instanceData[j+11]=0;instanceData[j+12]=o.breakup;instanceData[j+13]=o.heat;instanceData[j+14]=o.impactX;instanceData[j+15]=o.impactY;}
 g.bindBuffer(g.ARRAY_BUFFER,instanceBuffer);g.bufferSubData(g.ARRAY_BUFFER,0,instanceData.subarray(0,group.length*16));gpuInfo.instanceUploads++;const ia=[];for(const [name,offset] of [['instA',0],['instB',16],['instC',32],['instD',48]]){const a=attr(p,name);if(a<0)continue;g.enableVertexAttribArray(a);g.vertexAttribPointer(a,4,g.FLOAT,false,64,offset);inst.vertexAttribDivisorANGLE(a,1);ia.push(a)}inst.drawArraysInstancedANGLE(g.TRIANGLES,0,mesh.count,group.length);for(const a of ia){inst.vertexAttribDivisorANGLE(a,0);g.disableVertexAttribArray(a)}for(const a of active)g.disableVertexAttribArray(a);gpuInfo.drawCalls++;gpuInfo.instancedDraws++;gpuInfo.meshTriangles+=mesh.count/3*group.length;if(kind==='shell')gpuInfo.meshPlanets+=group.length;if(kind==='inside'){gpuInfo.fracturedPlanets+=group.length;gpuInfo.instancedFractures+=group.length;}}

 function texture(url){const t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,1,1,0,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array([4,7,14,255]));
 g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
 const result={t,ready:0},img=new Image();img.onload=()=>{if(g.isContextLost())return;g.bindTexture(g.TEXTURE_2D,t);const max=g.getParameter(g.MAX_TEXTURE_SIZE);let src=img;if(img.width>max||img.height>max){src=document.createElement('canvas');const scale=Math.min(max/img.width,max/img.height);src.width=Math.floor(img.width*scale);src.height=Math.floor(img.height*scale);src.getContext('2d').drawImage(img,0,0,src.width,src.height);}g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,src);result.ready=1;gpuInfo.textureCount++;gpuInfo.textureBytes+=src.width*src.height*4;};img.onerror=()=>gpuInfo.errors.push('Texture decode failed');img.src=url;return result;}
 const atlas=texture(C_ASSETS.atlas),sky=texture(C_ASSETS.sky),clouds=texture(C_ASSETS.clouds),night=texture(C_ASSETS.night),handPhoto=texture(C_ASSETS.handPhoto);
 const half=g.getExtension('OES_texture_half_float'),halfLinear=g.getExtension('OES_texture_half_float_linear');g.getExtension('EXT_color_buffer_half_float');
 let targetType=half&&halfLinear?half.HALF_FLOAT_OES:g.UNSIGNED_BYTE,targets=[],size='';
 function target(w,h){const t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,w,h,0,g.RGBA,targetType,null);const fb=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,fb);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,t,0);const good=g.checkFramebufferStatus(g.FRAMEBUFFER)===g.FRAMEBUFFER_COMPLETE;return {t,fb,w,h,good};}
 function release(){for(const a of targets){g.deleteFramebuffer(a.fb);g.deleteTexture(a.t);if(a.depth)g.deleteRenderbuffer(a.depth)}targets=[];}
 function allocate(){const key=canvas.width+','+canvas.height;if(size===key)return;release();size=key;const w=canvas.width,h=canvas.height,bw=Math.max(1,w>>2),bh=Math.max(1,h>>2);
  const build=()=>{targets=[target(w,h),target(bw,bh),target(bw,bh)];return targets.some(a=>!a.good)};
  if(build()&&targetType!==g.UNSIGNED_BYTE){release();targetType=g.UNSIGNED_BYTE;build();}
  if(targets.some(a=>!a.good))throw Error('Framebuffer incomplete');const a=targets[0];g.bindFramebuffer(g.FRAMEBUFFER,a.fb);a.depth=g.createRenderbuffer();g.bindRenderbuffer(g.RENDERBUFFER,a.depth);g.renderbufferStorage(g.RENDERBUFFER,g.DEPTH_COMPONENT16,w,h);g.framebufferRenderbuffer(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.RENDERBUFFER,a.depth);if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error('Depth framebuffer incomplete');gpuInfo.hdr=targetType!==g.UNSIGNED_BYTE;gpuInfo.bloom=true;gpuInfo.targetBytes=targets.reduce((n,a)=>n+a.w*a.h*(gpuInfo.hdr?8:4),0)+w*h*2;}
 function bind(a){g.bindFramebuffer(g.FRAMEBUFFER,a?.fb||null);g.viewport(0,0,a?a.w:canvas.width,a?a.h:canvas.height);}
 return (t,items)=>{allocate();if(screen==='play'||screen==='opening'){if(handPhoto.ready){if(handCache)releaseHandCache();gpuInfo.handBakeBytes=0;}else ensureHand();}gpuInfo.drawCalls=0;gpuInfo.instancedDraws=0;gpuInfo.instancedFractures=0;gpuInfo.instanceUploads=0;gpuInfo.meshTriangles=0;gpuInfo.meshPlanets=0;gpuInfo.fracturedPlanets=0;gpuInfo.handTriangles=0;gpuInfo.handBakeTriangles=0;gpuInfo.handQuadDraws=0;gpuInfo.beamTriangles=0;gpuInfo.passes=0;const [scene,b1,b2]=targets;g.disable(g.DEPTH_TEST);g.disable(g.BLEND);bind(scene);use(bg);tex(bg,'sky',sky.t,0);v2(bg,'res',W,H);f(bg,'t',settings.reduced?0:t);f(bg,'skyReady',sky.ready);f(bg,'fade',phase==='result'?.40:phase==='fire'?Math.max(.40,1-(performance.now()-fireAt)/3500):1);draw();
 g.enable(g.DEPTH_TEST);g.depthMask(true);g.clearDepth(1);g.clear(g.DEPTH_BUFFER_BIT);g.useProgram(starProgram);g.bindBuffer(g.ARRAY_BUFFER,starBuffer);const sa=attr(starProgram,'star');g.enableVertexAttribArray(sa);g.vertexAttribPointer(sa,4,g.FLOAT,false,0,0);f(starProgram,'t',settings.reduced?0:t);f(starProgram,'dpr',dpr);f(starProgram,'fire',phase==='result'?1:phase==='fire'?clamp((performance.now()-fireAt)/FIRE,0,1):0);g.enable(g.BLEND);g.blendFunc(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA);g.depthMask(false);g.drawArrays(g.POINTS,0,qualityScale<.7?680:960);gpuInfo.drawCalls++;g.depthMask(true);g.disable(g.BLEND);g.disableVertexAttribArray(sa);g.useProgram(planet);tex(planet,'atlas',atlas.t,0);tex(planet,'clouds',clouds.t,1);tex(planet,'night',night.t,2);v2(planet,'res',W,H);f(planet,'t',settings.reduced?0:t);f(planet,'ready',atlas.ready);
 const now=performance.now();const light=phase==='fire'?Math.max(0,1-(now-fireAt)/2000)*(settings.reduced?.15:.8):0;const groups=[[],[],[]],broken=[[],[],[]],rings=[[],[],[]],valid=[];const lod=o=>o.sr>=36&&qualityScale>.7?2:o.sr>=9?1:0;const h=handGeometry();
 for(const o of items){const age=phase==='fire'&&o.dead&&!o.earth?now-o.at:0;const breakup=age>0?clamp(age/950,.001,1):0;const margin=o.sr*(breakup>0?5:2);if(breakup>=1||o.sx+margin<0||o.sx-margin>W||o.sy+margin<0||o.sy-margin>H)continue;const dx=h.x-o.sx,dy=o.sy-h.y,dl=Math.hypot(dx,dy)||1;o.breakup=settings.reduced?breakup*.55:breakup;o.heat=phase==='fire'&&!o.earth?clamp(1-(o.at-now)/420,0,1):0;o.impactX=dx/dl*.78;o.impactY=dy/dl*.78;const k=lod(o);o.lod=k;groups[k].push(o);if(breakup>0)broken[k].push(o);if(o.ring&&o.sr>9)rings[k].push(o);valid.push(o);}
 if(instPlanet){for(let i=2;i>=0;i--){groups[i].sort((a,b)=>a.z-b.z);broken[i].sort((a,b)=>a.z-b.z);drawInstanced(geometry[i].shell,groups[i],settings.reduced?0:t,light,'shell');drawInstanced(geometry[i].inside,broken[i],settings.reduced?0:t,light,'inside');}g.enable(g.BLEND);g.blendFunc(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA);for(let i=0;i<3;i++)drawInstanced(geometry[i].rings,rings[i],settings.reduced?0:t,light,'rings');g.disable(g.BLEND);}
 else {f(planet,'shotLight',light);for(const o of valid){const mesh=geometry[o.lod];v2(planet,'center',o.sx,o.sy);f(planet,'radius',o.sr);f(planet,'depth',o.z);f(planet,'worldRadius',o.r);f(planet,'breakup',o.breakup);f(planet,'slot',o.earth?0:o.slot??(o.ring?4:1+Math.floor(o.seed)%7));f(planet,'earth',o.earth?1:0);f(planet,'seed',o.earth?0:o.seed);f(planet,'heat',o.heat);v2(planet,'impactDir',o.impactX,o.impactY);g.uniform3fv(loc(planet,'base'),o.color);meshDraw(mesh.shell);gpuInfo.meshPlanets++;if(o.breakup>0){meshDraw(mesh.inside);gpuInfo.fracturedPlanets++;}if(o.ring&&o.sr>9){g.enable(g.BLEND);g.blendFunc(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA);meshDraw(mesh.rings);g.disable(g.BLEND);}}}
 endMesh();if(screen==='play'&&!(settings.reduced&&qualityScale<.62))sceneCrafts(t);if(screen==='play'||screen==='opening'){const oe=screen==='opening'?(typeof openingChargeLevel==='function'?openingChargeLevel():0):phase==='charge'?clamp((now-chargeAt)/MAX,0,1):phase==='fire'?.7:0;sceneHand(t,oe);if(screen==='play'&&phase==='fire')sceneBeam(t,clamp((now-fireAt)/FIRE,.001,1));}g.disable(g.DEPTH_TEST);
 g.disable(g.BLEND);const hand=handGeometry(),ox=hand.x/W,oy=1-hand.y/H;const gCharge=phase==='charge'?clamp((now-chargeAt)/MAX,.03,1):0,gFire=phase==='fire'?clamp((now-fireAt)/FIRE,.001,.999):0;const fxPass=(gCharge>0||gFire>0);
 const bH=fxPass?bloomFx:bloom,bP=fxPass?postFx:post;
 bind(b1);use(bH);tex(bH,'source',scene.t,0);v2(bH,'stepUV',1/b1.w,0);f(bH,'extract',1);if(fxPass){v2(bH,'origin',ox,oy);v2(bH,'res',W,H);f(bH,'charge',gCharge);f(bH,'fire',gFire);f(bH,'t',t);f(bH,'reduced',0);}draw();gpuInfo.passes++;
 bind(b2);tex(bH,'source',b1.t,0);v2(bH,'stepUV',0,1/b1.h);f(bH,'extract',0);draw();gpuInfo.passes++;
 bind(null);use(bP);tex(bP,'scene',scene.t,0);tex(bP,'bloom',b2.t,1);if(fxPass){v2(bP,'origin',ox,oy);v2(bP,'res',W,H);f(bP,'charge',gCharge);f(bP,'fire',gFire);f(bP,'t',t);f(bP,'reduced',0);}f(bP,'reduced',settings.reduced?1:0);draw();gpuInfo.passes++;};
}
try{renderGL=initSpaceRenderer()}catch(e){gpuInfo.errors.push(String(e));console.warn('GPU initialization failed',e)}
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();renderGL=null;gpuInfo.hdr=false;gpuInfo.bloom=false;app.dataset.renderer='canvas'});
canvas.addEventListener('webglcontextrestored',()=>{try{gpuInfo.textureCount=0;gpuInfo.textureBytes=0;renderGL=initSpaceRenderer();app.dataset.renderer=renderGL?'webgl':'canvas'}catch(e){gpuInfo.errors.push(String(e));renderGL=null;app.dataset.renderer='canvas'}});
app.dataset.renderer=renderGL?'webgl':'canvas';
