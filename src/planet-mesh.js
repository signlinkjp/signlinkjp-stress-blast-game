// No.001-D: reusable triangulated spherical crust sectors with solid interior walls.
// Each sector shares one radial centroid, so the faces separate coherently in 3D.
function createPlanetGeometry(lon=32,lat=16){
 const shell=[],inside=[],rings=[];
 const unit=(i,j)=>{const a=i/lon*Math.PI*2,b=j/lat*Math.PI;return [Math.sin(b)*Math.cos(a),Math.cos(b),Math.sin(b)*Math.sin(a)]};
 const norm=v=>{const l=Math.hypot(...v)||1;return v.map(x=>x/l)};
 const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
 const sub=(a,b)=>a.map((v,i)=>v-b[i]);
 const emit=(out,a,b,c,center,kind,smooth=false)=>{let n=norm(cross(sub(b,a),sub(c,a)));for(const p of [a,b,c])out.push(...p,...(smooth?norm(p):n),...center,kind)};
 for(let j=0;j<lat;j+=2)for(let i=0;i<lon;i+=2){
   const center=unit(i+1,j+1),core=center.map(x=>x*.22);
   for(let y=j;y<j+2;y++)for(let x=i;x<i+2;x++){
     const a=unit(x,y),b=unit(x+1,y),c=unit(x+1,y+1),d=unit(x,y+1);
     emit(shell,a,b,c,center,0,true);emit(shell,a,c,d,center,0,true);
   }
   const edge=[unit(i,j),unit(i+1,j),unit(i+2,j),unit(i+2,j+1),unit(i+2,j+2),unit(i+1,j+2),unit(i,j+2),unit(i,j+1)];
   for(let k=0;k<edge.length;k++)emit(inside,edge[k],edge[(k+1)%edge.length],core,center,1);
 }
 for(let i=0;i<64;i++){const a=i/64*6.2831853,b=(i+1)/64*6.2831853;const pos=(r,t)=>{const x=r*Math.cos(t),z=r*Math.sin(t);return [x*.921-z*.39*.34,x*.39+z*.921*.34,z*.94]};const c=norm(pos(1.5,(a+b)/2));emit(rings,pos(1.22,a),pos(2.04,a),pos(2.04,b),c,2);emit(rings,pos(1.22,a),pos(2.04,b),pos(1.22,b),c,2);}
 return {shell:new Float32Array(shell),inside:new Float32Array(inside),rings:new Float32Array(rings),sectors:lon*lat/4};
}
