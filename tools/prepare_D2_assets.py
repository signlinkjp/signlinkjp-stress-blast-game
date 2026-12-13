"""Derive dorsal pose from existing CC BY scan, bake matching fallback and procedural sky. Offline."""
from pathlib import Path
import numpy as np, json, base64, trimesh
from PIL import Image,ImageDraw,ImageFilter
R=Path(__file__).resolve().parents[1]; A=R/'assets'
m=json.loads((A/'hand_scan_mesh.json').read_text())[0]; data=np.frombuffer(base64.b64decode(m['v']),'<f4').reshape(-1,7).copy(); v=data[:,:3].astype(float); faces=np.frombuffer(base64.b64decode(m['i']),'<u2').reshape(-1,3).copy()
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
# Local joint-weighted bend. Non-index fingers curl toward palm; flip depth to view dorsum.
p=v.copy()
for lo,hi,by,angle in [(17,79,105,2.20),(65,119,115,2.26),(105,190,138,2.28)]:
 w=smooth(lo,lo+15,v[:,0])*(1-smooth(hi-14,hi,v[:,0])) if hi<190 else smooth(lo,lo+20,v[:,0]); q=np.maximum(0,by-v[:,1]); a=angle*smooth(0,58,q); weight=w*smooth(0,18,q)
 yy=p[:,1]-by; zz=p[:,2]; rot=np.column_stack([p[:,0],yy*np.cos(a)+zz*np.sin(a)+by,-yy*np.sin(a)+zz*np.cos(a)]); p+=(rot-p)*weight[:,None]
# Ease index off locked straight. Keep tip as anchor. Thumb relaxed inward slightly.
w=(1-smooth(10,28,v[:,0]))*smooth(0,28,105-v[:,1]) * smooth(-24,-5,v[:,0]); q=np.clip((100-v[:,1])/100,0,1);p[:,2]+=w*q*q*11;p[:,0]+=w*q*q*3
w=(1-smooth(-40,3,v[:,0]))*smooth(85,125,v[:,1])*(1-smooth(173,205,v[:,1]));p[:,0]+=w*25;p[:,2]+=w*18
# Use actual index-tip area as shared origin; a 180-degree view about vertical axis reveals the dorsal surface.
idx=np.flatnonzero((v[:,0]>-15)&(v[:,0]<18)&(v[:,1]<15)); tip=p[idx[np.argmin(p[idx,1])]].copy();p-=tip
# Reflect z (view from opposite side); reverse triangle winding to preserve normals.
p[:,2]*=-1; a=.13; xx=p[:,0].copy(); yy=p[:,1].copy(); p[:,0]=xx*np.cos(a)+yy*np.sin(a); p[:,1]=-xx*np.sin(a)+yy*np.cos(a); faces=faces[:,::-1].copy();mesh=trimesh.Trimesh(vertices=p,faces=faces,process=False);norm=mesh.vertex_normals
arr=np.column_stack([p,norm,np.zeros(len(p))]).astype('<f4');(A/'hand_d2_mesh.json').write_text(json.dumps([dict(v=base64.b64encode(arr.tobytes()).decode(),i=base64.b64encode(faces.astype('<u2').tobytes()).decode(),count=faces.size)],separators=(',',':')))
# Wrist projection from base ring; set lowest visible wrist section slightly past bottom of viewport.
z=np.clip(.85-p[:,2]*.0025,.32,1.5); pp=p[:,:2]*.85/z[:,None]; wrist=pp[v[:,1]>238]; bottom=float(np.percentile(wrist[:,1],12));print('pose projected bounds',pp.min(0),pp.max(0),'wrist crop anchor',bottom)
(A/'hand_d2_pose.json').write_text(json.dumps({'wristY':bottom,'triangles':len(faces),'tip':tip.tolist(),'source':'Artec scan, CC BY 3.0; derived dorsal view and joint-weighted static pose, not skeletal rig'},indent=2))
# Bake orthographic-equivalent perspective image with transparent background, same anchor and extent as WebGL.
left,top=-115,-30; ww,hh=320,340; K=2; im=Image.new('RGBA',(ww*K,hh*K));dr=ImageDraw.Draw(im); light=np.array([-.45,.6,.8]);light/=np.linalg.norm(light);n=norm[faces].mean(1);n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-8); lam=np.maximum(0,n@light);shade=.42+.58*lam; base=np.array([198,143,119]);colors=np.clip(shade[:,None]*base+np.array([15,10,15]),0,255).astype(int); pts=(pp-[left,top])*K
for i in np.argsort(z[faces].mean(1))[::-1]:
 dr.polygon([tuple(x) for x in pts[faces[i]]],fill=tuple(colors[i])+ (255,))
im.save(A/'hand_d2_fallback.png')
# 4K procedural nebula layer composited with licensed real sky; no downloaded or photographed nebula claim.
rng=np.random.default_rng(1912); W,H=4096,2048; x=np.linspace(-1,1,W,dtype=np.float32)[None,:];y=np.linspace(-1,1,H,dtype=np.float32)[:,None];cloud=np.zeros((H,W),np.float32)
for k,amp in [(8,.43),(20,.26),(46,.16),(105,.09),(240,.06)]:
 sm=Image.fromarray(rng.integers(0,256,(k//2,k),dtype=np.uint8)).resize((W,H),Image.Resampling.BICUBIC);cloud+=np.asarray(sm,dtype=np.float32)/255*amp
band=np.exp(-((y-.40*np.sin(x*3.1)-.08)/(.23+.16*cloud))**2); filament=np.clip((cloud-.24)*1.75,0,1)**2*band; blue=np.exp(-((x+.3)**2+(y+.35)**2)/.58);pink=np.exp(-((x-.46)**2+(y-.15)**2)/.48)
orig=np.asarray(Image.open(A/'galaxy.jpg').convert('RGB').resize((W,H)),dtype=np.float32)/255; rgb=np.empty_like(orig)
for c,(b,p) in enumerate([(0.17,.62),(.25,.11),(.65,.49)]):rgb[:,:,c]=np.clip(orig[:,:,c]*.93+filament*(b*blue+p*pink)*1.85,0,1)
Image.fromarray(np.uint8(rgb*255)).save(A/'sky_d2.jpg',quality=91,optimize=True)
print('Derived dorsal pose and 4096×2048 sky')
