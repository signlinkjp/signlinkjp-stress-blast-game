precision highp float;
/* No.001-D7 skin shader — evaluated once per layout while the hand is baked into
   the cached HDR textures. The per-frame cost stays a single textured quad.
   mode 0: skin shading, mode 1: linear energy bounce, scaled by the energy uniform on the quad. */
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
 vec3 N=vec3(n.x,-n.y,n.z);              // screen space, +y up
 vec3 V=vec3(0.,0.,1.);
 vec3 L=normalize(vec3(-.42,.56,.72));   // key light: upper left, from the viewer
 vec3 L2=normalize(vec3(.62,.12,.52));   // cool fill from the right
 vec3 H=normalize(L+V);
 vec3 H2=normalize(L2+V);

 float nz=max(N.z,0.);
 float nl=max(dot(N,L),0.);
 float nl2=max(dot(N,L2),0.);
 float nh=max(dot(N,H),0.);
 float nh2=max(dot(N,H2),0.);
 float nadj=clamp((dot(N,L)+.45)/1.45,0.,1.);   // wrapped diffuse
 float back=clamp((dot(N,L)+.75)/1.75,0.,1.);   // light travelling through the edge

 // ---- where we are on the hand --------------------------------------------------
 vec2 q=vPos.xy;
 float blotch=fbm(q*.055), fine=noise(q*.9), micro=noise(q*3.1);
 float pores=smoothstep(.62,1.,noise(q*4.3))*smoothstep(.35,1.,micro);
 float wr=noise(vec2(vAlong*7.5,vSide*46.))*noise(vec2(vAlong*21.,vSide*9.));
 float wrinkle=smoothstep(.52,.92,wr)*smoothstep(.10,.55,vSide);
 float knuckle=vCrease*smoothstep(.05,.3,vSide);

 // ---- albedo --------------------------------------------------------------------
 vec3 base=mix(vec3(.200,.082,.058),vec3(.300,.135,.100),blotch*.72+.28*fine);
 base=mix(base,vec3(.330,.160,.118),vSide*.18);
 base*=1.-pores*.14-fine*.07;
 base*=1.-wrinkle*.07;
 base=mix(base,base*vec3(1.22,.74,.70),knuckle*.85);
 base*=mix(.86,1.02,smoothstep(.55,1.,vAlong));
 float nailEdge=smoothstep(.55,.72,vNail)*(1.-smoothstep(.82,.95,vNail));
 vec3 nailCol=mix(vec3(.260,.165,.145),vec3(.330,.240,.215),smoothstep(.3,.9,vNail));
 nailCol=mix(nailCol,vec3(.420,.360,.340),nailEdge*.55);
 base=mix(base,nailCol,smoothstep(.05,.35,vNail));

 float ao=mix(.16,1.,vAO)*(1.-knuckle*.26);

 // ---- lighting ------------------------------------------------------------------
 vec3 scatter=vec3(.62,.13,.06);
 float key=mix(nadj*nadj,pow(max(dot(N,L),0.),.85),.55);
 vec3 col=base*(.045+1.02*key)*mix(.35,1.,ao);
 col+=vec3(.026,.034,.058)*mix(.4,1.,ao);            // cool ambient from the scene
 col+=base*nl2*.13*ao*vec3(.70,.82,1.08);
 col+=base*scatter*back*.36*ao;                      // subsurface warmth at the edge
 // faint veins under the skin of the back of the hand
 float vein=smoothstep(.86,.99,noise(vec2(q.x*.16+fbm(q*.05)*3.2,q.y*.42)));
 col+=base*vec3(.35,.02,.02)*vein*vSide*.35;
 float rough=mix(.52,.17,smoothstep(.1,.6,vNail))-pores*.05+wrinkle*.06;
 float a=rough*rough;
 float F=.028+.972*pow(1.-max(dot(H,V),0.),5.);
 float F2=.028+.972*pow(1.-max(dot(H2,V),0.),5.);
 col+=(ggx(nh,a)*F*nl+ggx(nh2,a*.8)*F2*nl2*.40)*.42;
 col+=base*pow(1.-nz,2.)*vec3(.34,.46,.78)*.38;      // rim from the screen light
 col+=pow(1.-nz,2.5)*vec3(.09,.15,.30)*.30;

 // ---- energy bounce: linear, scaled by the energy uniform on the quad -------------
 float near=exp(-length(q-vec2(0.,4.))*.017);
 vec3 glowCol=(base*1.15+vec3(.16,.44,1.0))*near*.75
             +vec3(.18,.48,1.0)*exp(-length(q-vec2(0.,2.))*.05)*.40
             +vec3(.55,.20,.05)*back*knuckle*.25;
 glowCol*=mix(.50,1.,vAO);

 float alpha=1.-smoothstep(236.,252.,vPos.y);        // wrist dissolves into the dark
 gl_FragColor=vec4(max(mode<.5?col:glowCol,0.),alpha);
}
