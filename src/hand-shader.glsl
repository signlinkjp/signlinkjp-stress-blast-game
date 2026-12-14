precision highp float;
/* No.001-D7 skin shader — evaluated once per layout while the hand is baked into
   the cached HDR textures. The per-frame cost stays a single textured quad.
   mode 0: skin shading, mode 1: linear energy bounce, scaled by the energy uniform on the quad.

   The shading model is the one the D5/D6 hand used (the GGX + wrapped-diffuse key light that
   gave it its form), now evaluated per fragment instead of per vertex, with the D7 skin work
   on top: measured ambient occlusion, knuckle and finger folds, pores, veins, nails and a
   normal tilt so the folds catch the light. */
varying vec3 vPos,vNor;
varying float vAO,vNail,vAlong,vSide,vCrease;
uniform float energy,sign,mode;

float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.,1.)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<3;i++){s+=noise(p)*a;p=p*2.07+11.3;a*=.5;}return s;}
float ggx(float nh,float a){float a2=a*a;float d=nh*nh*(a2-1.)+1.;return a2/(3.141593*d*d);}

void main(){
 vec3 n=normalize(vNor);
 n.x*=sign;                              // mirror the shading with the hand
 vec3 N0=vec3(n.x,-n.y,n.z);             // screen space, +y up

 // ---- where we are on the hand --------------------------------------------------
 vec2 q=vPos.xy;
 float blotch=fbm(q*.048);
 float grain=noise(q*.15);
 float fine=noise(q*.42);
 float pores=smoothstep(.55,1.,noise(q*1.30));
 float wr=noise(vec2(vAlong*7.5,vSide*46.))*noise(vec2(vAlong*21.,vSide*9.));
 float wrinkle=smoothstep(.52,.92,wr)*smoothstep(.10,.55,vSide);
 float knuckle=vCrease*smoothstep(.05,.3,vSide);

 // ---- skin relief: a low-frequency height field tilting the normal a little, so the
 //      folds shade instead of only tinting the albedo
 float h0=blotch*.8+grain*.2;
 float hx=fbm((q+vec2(.55,0.))*.048)*.8+noise((q+vec2(.55,0.))*.15)*.2;
 float hy=fbm((q+vec2(0.,.55))*.048)*.8+noise((q+vec2(0.,.55))*.15)*.2;
 vec2 slope=vec2(h0-hx,h0-hy)*1.05;
 vec3 N=normalize(N0+vec3(-slope.x,slope.y,0.)*(.6+wrinkle*.9+knuckle*.8));

 // ---- light: the D5/D6 key, unchanged --------------------------------------------
 vec3 V=vec3(0.,0.,1.);
 vec3 L=normalize(vec3(-.45,.60,.80));
 vec3 H=normalize(L+V);
 float nl=max(dot(N,L),0.);
 float nv=max(N.z,.001);
 float nh=max(dot(N,H),0.);
 float nz=max(N.z,0.);
 float wrap=clamp((nl+.35)/1.35,0.,1.);
 float sss=1.-nl;

 // ---- albedo: D5/D6 skin, with the measured detail ---------------------------------
 vec3 base=mix(vec3(.390,.180,.120),vec3(.550,.300,.200),grain*.45+blotch*.55);
 base=mix(base,vec3(.470,.245,.175),vSide*.16);
 base*=1.-pores*.09-fine*.05-wrinkle*.06;
 base=mix(base,base*vec3(1.22,.72,.68),knuckle*.85);
 base*=1.-knuckle*.10;
 // fingertips are warmer, exactly where the scan's fingertip band is
 float tip=exp(-max(vAlong,0.)*9.);
 base=mix(base,base*vec3(1.16,.86,.88),tip*.55);
 // nails: the scan's own plates, with a bright free edge
 float nailEdge=smoothstep(.55,.72,vNail)*(1.-smoothstep(.82,.95,vNail));
 vec3 nailCol=mix(vec3(.480,.330,.300),vec3(.570,.420,.370),smoothstep(.3,.9,vNail));
 nailCol=mix(nailCol,vec3(.680,.560,.510),nailEdge*.38);
 base=mix(base,nailCol,smoothstep(.12,.55,vNail));

 float ao=mix(.55,1.,pow(vAO,1.25))*(1.-knuckle*.24);

 // ---- shading --------------------------------------------------------------------
 float rough=mix(.46,.29,smoothstep(.12,.65,vNail))-pores*.05+wrinkle*.05;
 float alphaR=rough*rough;
 float nhh=max(dot(H,V),0.);
 float F=.035+.965*pow(1.-nhh,5.);
 float k=(rough+1.)*(rough+1.)/8.;
 float G=(nl/(nl*(1.-k)+k))*(nv/(nv*(1.-k)+k));
 float spec=ggx(nh,alphaR)*G*F/max(4.*nl*nv,.001);
 float diffuse=.31+.94*nl;
 vec3 col=base*diffuse*ao+vec3(min(spec,1.6))*nl*ao*1.15+vec3(.14,.034,.017)*wrap*sss*ao;
 // veins under the skin of the back of the hand
 float vein=smoothstep(.88,.99,noise(vec2(q.x*.16+fbm(q*.05)*3.2,q.y*.42)));
 col+=base*vec3(.26,.02,.02)*vein*vSide*.22;
 // rim from the screen light, so the fingers keep an edge against the dark
 col+=vec3(.02,.045,.08)*pow(1.-nz,3.);

 // ---- energy bounce: linear, scaled by the energy uniform on the quad -------------
 float near=exp(-length(q-vec2(0.,4.))*.017);
 vec3 glowCol=(base*.65+vec3(.09,.24,.56))*near*.44
             +vec3(.12,.30,.72)*exp(-length(q-vec2(0.,2.))*.095)*.34
             +vec3(.55,.20,.05)*wrap*knuckle*.25;
 glowCol*=mix(.50,1.,vAO);

 float alpha=1.-smoothstep(226.,246.,vPos.y);        // wrist dissolves into the dark
 gl_FragColor=vec4(max(mode<.5?col:glowCol,0.),alpha);
}
