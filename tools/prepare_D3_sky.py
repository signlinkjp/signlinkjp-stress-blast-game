"""Local 8K artistic sky derivative (not new astronomical photography).
Galaxy source: Solar System Scope CC BY 4.0, see ATTRIBUTION.md.
"""
from pathlib import Path
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1]; A=R/'assets'; W,H=8192,4096
rng=np.random.default_rng(3122026)
# Compute a multiscale cloud field at 4K, then upscale the field and add fine texture at 8K.
w,h=W//2,H//2
field=np.zeros((h,w),np.float32)
for k,amp in [(12,.37),(30,.24),(70,.16),(156,.10),(340,.07),(720,.04)]:
 a=Image.fromarray(rng.integers(0,256,(k//2,k),dtype=np.uint8)).resize((w,h),Image.Resampling.BICUBIC);field+=np.asarray(a,dtype=np.float32)*amp/255
x=np.linspace(-1,1,w,dtype=np.float32)[None,:];y=np.linspace(-1,1,h,dtype=np.float32)[:,None]
curve=.33*np.sin(x*4.1)+.17*np.sin(x*9.0)-.05
band=np.exp(-((y-curve)/(.20+.13*field))**2)
cloud=np.clip((field-.28)*2.7,0,1)**2*band
filament=np.exp(-abs(field-.56)*15)*band*cloud
rgb=np.empty((h,w,3),np.float32)
blue=np.exp(-((x+.45)**2+(y+.25)**2)/.6);red=np.exp(-((x-.43)**2+(y-.22)**2)/.58)
for c,(b,r) in enumerate([(0.12,.77),(.34,.19),(.88,.46)]):rgb[:,:,c]=(cloud*(b*blue+r*red)*.9+filament*(.18 if c==0 else .30 if c==1 else .47))
cloud_im=Image.fromarray(np.uint8(np.clip(rgb,0,1)*255));del field,cloud,filament,rgb,band
base=Image.open(A/'galaxy.jpg').convert('RGB').resize((W,H),Image.Resampling.LANCZOS)
cloud_im=cloud_im.resize((W,H),Image.Resampling.BICUBIC)
# Add with saturation in strips to limit transient memory.
output=Image.new('RGB',(W,H))
for top in range(0,H,256):
 box=(0,top,W,min(H,top+256));b=np.asarray(base.crop(box),np.float32);c=np.asarray(cloud_im.crop(box),np.float32);fine=rng.normal(0,.65,b.shape[:2]).astype(np.float32)
 out=np.clip(b*.98+c+fine[:,:,None],0,255).astype(np.uint8);output.paste(Image.fromarray(out),(0,top))
output.save(A/'sky_d3_8k.jpg',quality=92,optimize=True);output.resize((4096,2048),Image.Resampling.LANCZOS).save(A/'sky_d3.jpg',quality=92,optimize=True)
print('Local artistic sky: 8192x4096 master and 4096x2048 runtime')
