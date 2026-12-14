// No.001-D7: small 3D spacecraft for the deep-space scene. A rocket and a satellite
// built from triangles at load time — no external model files, a few hundred
// triangles in two draw calls. Material ids pick the surface: 0 metal body,
// 1 dark metal, 2 solar panel, 3 nozzle/engine, 4 gold foil, 5 dish.
function craftGeometry(kind){
 const v=[],push=(p,n,m)=>{v.push(p[0],p[1],p[2],n[0],n[1],n[2],m)};
 const quad=(a,b,c,d,n,m)=>{push(a,n,m);push(b,n,m);push(c,n,m);push(a,n,m);push(c,n,m);push(d,n,m)};
 const tri=(a,b,c,n,m)=>{push(a,n,m);push(b,n,m);push(c,n,m)};
 const ring=(r,y,seg)=>{const out=[];for(let i=0;i<seg;i++){const t=i/seg*Math.PI*2;out.push([Math.cos(t)*r,y,Math.sin(t)*r])}return out};
 if(kind==='rocket'){
  const seg=10,R=.32,L=1.9;
  const a=ring(R,-L*.45,seg),b=ring(R,L*.32,seg);
  for(let i=0;i<seg;i++){const j=(i+1)%seg;const n=[(a[i][0]+a[j][0])*.5,0,(a[i][2]+a[j][2])*.5];const len=Math.hypot(n[0],n[2])||1;quad(a[i],a[j],b[j],b[i],[n[0]/len,0,n[2]/len],0)}
  // nose cone
  const tip=[0,L,.0];
  for(let i=0;i<seg;i++){const j=(i+1)%seg;const n=[(a[i][0]+a[j][0])*1.4,(L*.5),0];const len=Math.hypot(n[0],n[1])||1;tri(b[i],b[j],tip,[n[0]*.6/len,n[1]/len,0],0)}
  // nozzle
  const c=ring(R*.7,-L*.45,seg),d=ring(R*.95,-L*.62,seg);
  for(let i=0;i<seg;i++){const j=(i+1)%seg;push(c[i],[0,-1,0],3);push(c[j],[0,-1,0],3);push(d[j],[0,-1,0],3);push(c[i],[0,-1,0],3);push(d[j],[0,-1,0],3);push(d[i],[0,-1,0],3)}
  // three fins
  for(let k=0;k<3;k++){const t=k/3*Math.PI*2,ct=Math.cos(t),st=Math.sin(t);
   const p=(x,y,z)=>[x*ct-z*st,y,x*st+z*ct];
   quad(p(R*.95,-L*.1,0),p(R*1.9,-L*.42,0),p(R*1.9,-L*.62,0),p(R*.95,-L*.5,0),p(0,0,1),1)}
  // blue window band
  const w0=ring(R*1.005,L*.10,seg),w1=ring(R*1.005,L*.26,seg);
  for(let i=0;i<seg;i++){const j=(i+1)%seg;const n=[(w0[i][0]+w0[j][0])*.5,0,(w0[i][2]+w0[j][2])*.5];const len=Math.hypot(n[0],n[2])||1;quad(w0[i],w0[j],w1[j],w1[i],[n[0]/len,0,n[2]/len],2)}
 }else{
  // satellite: box body, two solar wings, dish and antenna
  const bx=.42,by=.42,bz=.62;
  const box=(cx,cy,cz,sx,sy,sz,m)=>{
   quad([cx-sx,cy-sy,cz+sz],[cx+sx,cy-sy,cz+sz],[cx+sx,cy+sy,cz+sz],[cx-sx,cy+sy,cz+sz],[0,0,1],m);
   quad([cx+sx,cy-sy,cz-sz],[cx-sx,cy-sy,cz-sz],[cx-sx,cy+sy,cz-sz],[cx+sx,cy+sy,cz-sz],[0,0,-1],m);
   quad([cx+sx,cy-sy,cz+sz],[cx+sx,cy-sy,cz-sz],[cx+sx,cy+sy,cz-sz],[cx+sx,cy+sy,cz+sz],[1,0,0],m);
   quad([cx-sx,cy-sy,cz-sz],[cx-sx,cy-sy,cz+sz],[cx-sx,cy+sy,cz+sz],[cx-sx,cy+sy,cz-sz],[-1,0,0],m);
   quad([cx-sx,cy+sy,cz+sz],[cx+sx,cy+sy,cz+sz],[cx+sx,cy+sy,cz-sz],[cx-sx,cy+sy,cz-sz],[0,1,0],m);
   quad([cx-sx,cy-sy,cz-sz],[cx+sx,cy-sy,cz-sz],[cx+sx,cy-sy,cz+sz],[cx-sx,cy-sy,cz+sz],[0,-1,0],m)};
  box(0,0,0,bx,by,bz,4);
  box(-1.50,0,0,.92,.42,.05,2);   // left wing (faces the camera)
  box(1.50,0,0,.92,.42,.05,2);    // right wing
  box(-2.46,0,0,.05,.46,.06,1);   // wing tips
  box(2.46,0,0,.05,.46,.06,1);
  // dish on the front
  const seg=10,d0=[],d1=[];
  for(let i=0;i<seg;i++){const t=i/seg*Math.PI*2;d0.push([Math.cos(t)*.30,.30+Math.sin(t)*.30,-bz-.05]);d1.push([Math.cos(t)*.10,.30+Math.sin(t)*.10,-bz-.34])}
  for(let i=0;i<seg;i++){const j=(i+1)%seg;quad(d0[i],d0[j],d1[j],d1[i],[0,0,-1],5)}
  // antenna
  quad([.05,-.05,bz+.05],[.05,.9,bz+.05],[.09,.9,bz+.09],[.09,-.05,bz+.09],[1,0,0],1);
 }
 return new Float32Array(v);
}
