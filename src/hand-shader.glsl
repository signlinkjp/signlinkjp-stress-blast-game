precision highp float;
varying vec3 N,P;varying float M;uniform float energy;
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
float smoothNoise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
void main(){
 vec3 n=normalize(N),l=normalize(vec3(-.45,-.6,.8)),v=vec3(0.,0.,1.),hv=normalize(l+v);
 // Geometry is an Artec scan; pore colour/roughness below is procedural, not photographed skin.
 float grain=smoothNoise(P.xy*.15);float fine=smoothNoise(P.xy*2.7);float pores=smoothstep(.77,.98,fine);
 float ridge=pow(.5+.5*sin(P.x*1.8+P.y*.55+smoothNoise(P.xy*.09)*8.),7.);
 float nail=exp(-pow(abs(P.x/9.),4.)-pow(abs((P.y-13.)/13.),4.))*smoothstep(.12,.65,n.z);float rough=mix(.43+pores*.18+ridge*.07,.24,nail*.75),alpha=pow(rough,4.),nh=max(dot(n,hv),0.),nv=max(n.z,.001),nl=max(dot(n,l),0.);
 float D=alpha/(3.141593*pow(nh*nh*(alpha-1.)+1.,2.));float k=pow(rough+1.,2.)/8.;
 float G=(nl/(nl*(1.-k)+k))*(nv/(nv*(1.-k)+k));vec3 F=vec3(.035)+.965*pow(1.-max(dot(v,hv),0.),5.);
 vec3 skin=mix(vec3(.39,.18,.12),vec3(.55,.30,.20),grain)*(.98-pores*.09-ridge*.035);
 skin=mix(skin,vec3(.66,.39,.33),nail*.7);float fingertip=exp(-length(P.xy)/24.);skin=mix(skin,skin*vec3(1.12,.88,.91),fingertip*.55);
 float wrap=clamp((dot(n,l)+.35)/1.35,0.,1.);vec3 sss=vec3(.14,.034,.017)*wrap*(1.-nl);
 vec3 col=skin*(.31+.94*nl)+D*G*F/max(4.*nl*nv,.001)*nl+sss;
 float bounce=exp(-length(P.xy)/80.)*energy;col+=bounce*vec3(.08,.34,.75)*(max(0.,dot(n,normalize(vec3(-P.xy,60.))))+.18);
 col+=pow(1.-max(0.,n.z),3.)*vec3(.02,.045,.08);
 gl_FragColor=vec4(max(col,0.),1.);
}
