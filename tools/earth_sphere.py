from pathlib import Path
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1];N=2048
# Orthographic sphere, real Earth colour/cloud maps. Camera longitude +25 degrees.
a=np.asarray(Image.open(R/'assets/originals/8k_earth_daymap.jpg').resize((4096,2048)),dtype=np.float32)/255
c=np.asarray(Image.open(R/'assets/originals/8k_earth_clouds.jpg').convert('L').resize((4096,2048)),dtype=np.float32)/255
q=(np.arange(N,dtype=np.float32)+.5)/N*2-1;x,y=np.meshgrid(q,q);r=x*x+y*y;z=np.sqrt(np.maximum(0,1-r))
u=(np.arctan2(x,z)/(2*np.pi)+.5+25/360)%1;v=.5+np.arcsin(np.clip(y,-1,1))/np.pi
i=(u*4095).astype(int);j=np.clip((v*2047).astype(int),0,2047);cloud=np.clip((c[j,i]-.18)/.65,0,1)[...,None]*.8
col=a[j,i]*(1-cloud)+cloud*.92;diff=np.clip(-x*.45-y*.45+z*.77,0,1)
col=col*(.16+.84*diff[...,None])+np.power(1-z,4)[...,None]*np.array([.05,.14,.30]);rgb=np.uint8(np.clip(col*255,0,255));rgba=np.dstack((rgb,np.uint8(r<=1)*255));Image.fromarray(rgba).save(R/'assets/earth_real.png')
