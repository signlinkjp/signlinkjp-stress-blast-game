// No.001-D5: CPU port of the D4 hand fragment shader (src/hand-shader.glsl), evaluated once per
// vertex for each hand side. The scanned hand still draws all 50,000 triangles every frame; only the
// per-fragment lighting is resolved at vertex density (25,002 vertices over the same screen area).
// The energy term is linear, so it stays a per-frame uniform multiplier (vGlow * energy).
function bakeHandVertexColors(verts,sign){
 const count=verts.length/7,col=new Float32Array(count*3),glow=new Float32Array(count*3);
 const fract=x=>x-Math.floor(x);
 const hash2=(x,y)=>fract(Math.sin(x*12.9898+y*78.233)*43758.5453);
 function noise(x,y){const ix=Math.floor(x),iy=Math.floor(y);let fx=x-ix,fy=y-iy;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);
  const a=hash2(ix,iy),b=hash2(ix+1,iy),c=hash2(ix,iy+1),d=hash2(ix+1,iy+1);
  return (a+(b-a)*fx)*(1-fy)+(c+(d-c)*fx)*fy;}
 const sstep=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)};
 const mix=(a,b,t)=>a+(b-a)*t;
 // light, view and half vector in the same space the D4 shader uses
 const LL=Math.hypot(.45,.6,.8),lx=-.45/LL,ly=-.6/LL,lz=.8/LL;
 const HL=Math.hypot(lx,ly,lz+1),hx=lx/HL,hy=ly/HL,hz=(lz+1)/HL;
 for(let i=0;i<count;i++){
  const o=i*7,px=verts[o],py=verts[o+1],pz=verts[o+2];
  let nx=verts[o+3]*sign,ny=-verts[o+4],nz=verts[o+5];
  const nl0=Math.hypot(nx,ny,nz)||1;nx/=nl0;ny/=nl0;nz/=nl0;
  const grain=noise(px*.15,py*.15),fine=noise(px*2.7,py*2.7),pores=sstep(.77,.98,fine);
  const ridge=Math.pow(.5+.5*Math.sin(px*1.8+py*.55+noise(px*.09,py*.09)*8.),7);
  const nail=Math.exp(-Math.pow(Math.abs(px/9),4)-Math.pow(Math.abs((py-13)/13),4))*sstep(.12,.65,nz);
  const rough=mix(.43+pores*.18+ridge*.07,.24,nail*.75);
  const alpha=rough*rough*rough*rough;
  const nh=Math.max(nx*hx+ny*hy+nz*hz,0),nv=Math.max(nz,.001),nl=Math.max(nx*lx+ny*ly+nz*lz,0);
  const dd=nh*nh*(alpha-1)+1,D=alpha/(Math.PI*dd*dd);
  const k=(rough+1)*(rough+1)/8;
  const G=(nl/(nl*(1-k)+k))*(nv/(nv*(1-k)+k));
  const oneMinusVH=1-Math.max(hz,0),F=.035+.965*Math.pow(oneMinusVH,5);
  let sr=mix(.39,.55,grain),sg=mix(.18,.30,grain),sb=mix(.12,.20,grain);
  const shade=.98-pores*.09-ridge*.035;sr*=shade;sg*=shade;sb*=shade;
  const nailMix=nail*.7;sr=mix(sr,.66,nailMix);sg=mix(sg,.39,nailMix);sb=mix(sb,.33,nailMix);
  const rl=Math.hypot(px,py),fingertip=Math.exp(-rl/24),fMix=fingertip*.55;
  sr=mix(sr,sr*1.12,fMix);sg=mix(sg,sg*.88,fMix);sb=mix(sb,sb*.91,fMix);
  const wrap=Math.max(0,Math.min(1,(nl+.35)/1.35));
  const spec=D*G*F/Math.max(4*nl*nv,.001);
  const diffuse=.31+.94*nl,sss=(1-nl);
  col[i*3]=Math.max(0,sr*diffuse+spec*nl+.14*wrap*sss);
  col[i*3+1]=Math.max(0,sg*diffuse+spec*nl+.034*wrap*sss);
  col[i*3+2]=Math.max(0,sb*diffuse+spec*nl+.017*wrap*sss);
  const rim=Math.pow(1-Math.max(0,nz),3);
  col[i*3]+=rim*.02;col[i*3+1]+=rim*.045;col[i*3+2]+=rim*.08;
  // energy-dependent bounce light, kept linear so the shader can scale it by the uniform
  const bx=-px,by=-py,bz=60,bl=Math.hypot(bx,by,bz);
  const bounce=Math.exp(-rl/80)*(Math.max(0,(nx*bx+ny*by+nz*bz)/bl)+.18);
  glow[i*3]=bounce*.08;glow[i*3+1]=bounce*.34;glow[i*3+2]=bounce*.75;
 }
 return {col,glow};
}
