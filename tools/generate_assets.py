from pathlib import Path
import numpy as np, trimesh, base64, json
from scipy.ndimage import gaussian_filter, zoom
from skimage.measure import marching_cubes
from PIL import Image
root=Path(__file__).resolve().parents[1]; out=root/'assets'; out.mkdir(exist_ok=True)
# Sculpted implicit surface in screen-like coordinates: index points away from wrist.
lo=np.array([-45,-10,-65.]); hi=np.array([220,300,65.]); step=1.7
xs,ys,zs=[np.arange(a,b+step,step,dtype=np.float32) for a,b in zip(lo,hi)]
X,Y,Z=np.meshgrid(xs,ys,zs,indexing='ij',sparse=True)
def capsule(a,b,r0,r1,depth=.85):
 a=np.array(a); b=np.array(b); d=b-a; qx=X-a[0]; qy=Y-a[1]; qz=(Z-a[2])/depth; dz=d[2]/depth
 t=np.clip((qx*d[0]+qy*d[1]+qz*dz)/(d[0]**2+d[1]**2+dz**2),0,1)
 return np.sqrt((qx-t*d[0])**2+(qy-t*d[1])**2+(qz-t*dz)**2)-(r0+(r1-r0)*t)
def ell(c,r):
 return (np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2)-1)*min(r)
def sm(a,b,k):
 h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
f=ell((67,126,0),(48,56,23))
for a,b,r0,r1,k,d in [((66,143,0),(124,241,-4),34,43,14,.72),((38,90,5),(20,52,8),16,13,9,.88),((20,52,8),(8,28,10),13,11,5,.9),((8,28,10),(0,12,10),11,10,4,.9),((65,91,4),(83,103,18),17,15,7,.9),((83,103,18),(74,122,28),15,12,5,.9),((89,104,2),(104,123,18),15,14,6,.9),((104,123,18),(94,139,24),14,12,5,.9),((108,122,-3),(120,141,12),14,12,6,.88),((120,141,12),(108,153,19),12,11,5,.9),((26,133,4),(17,111,19),17,13,8,.9),((17,111,19),(37,102,28),13,12,5,.9)]:
 f=sm(f,capsule(a,b,r0,r1,d),k)
f=gaussian_filter(f, .65); v,faces,n,_=marching_cubes(f,0,spacing=(step,)*3,gradient_direction='ascent'); v+=lo
m=trimesh.Trimesh(vertices=v,faces=faces,process=True); m.fix_normals(); print('mesh',len(m.vertices),len(m.faces),m.is_watertight)
# Nail plate as ellipsoid, separately coloured; visible on dorsal side.
nail=trimesh.creation.uv_sphere(radius=1,count=[24,16]); nail.apply_scale([6.9,11,2]); angle=-.43; T=trimesh.transformations.rotation_matrix(angle,[0,0,1]); nail.apply_transform(T); nail.apply_translation([1.5,17,18.4]);
# position/normal and material index packed for browser GPU.
meshes=[m,nail]; scene=trimesh.Scene(); parts=[]
for i,mesh in enumerate(meshes):
 mesh.visual.vertex_colors=[193,135,111,255] if i==0 else [223,174,164,255]
 # GLB coordinate convention, mm-scale approximation
 export=mesh.copy(); export.apply_transform(np.diag([.001,-.001,.001,1])); scene.add_geometry(export,node_name=['skin','nail'][i]);
 p=np.asarray(mesh.vertices,dtype=np.float32); normals=np.asarray(mesh.vertex_normals,dtype=np.float32); dat=np.column_stack((p,normals,np.full(len(p),i,dtype=np.float32))).astype('<f4'); parts.append({'v':base64.b64encode(dat.tobytes()).decode(),'i':base64.b64encode(np.asarray(mesh.faces,dtype='<u2').tobytes()).decode(),'count':int(mesh.faces.size)})
scene.export(out/'hand_right.glb'); left=scene.copy(); left.apply_transform(np.diag([-1,1,1,1])); left.export(out/'hand_left.glb'); (out/'hand_mesh.json').write_text(json.dumps(parts,separators=(',',':')))
# Orthographic raycast from same implicit model for devices without WebGL.
mask=f<=0; idx=mask.shape[2]-1-np.argmax(mask[:,:,::-1],axis=2); hit=mask.any(2); surf=zs[idx]; g=np.gradient(f,step); normals=np.stack([a[np.arange(len(xs))[:,None],np.arange(len(ys))[None,:],idx] for a in g],axis=-1); normals/=np.maximum(np.linalg.norm(normals,axis=-1,keepdims=True),1e-6)
light=np.array([-.4,-.55,.73]); d=np.maximum(0,normals@light); rim=(1-np.maximum(0,normals[:,:,2]))**2; spec=np.maximum(0,normals@np.array([-.21,-.29,.93]))**32
rng=np.random.default_rng(42); skin=np.array([.75,.49,.40]); rgb=skin[None,None,:]*(.39+.67*d[:,:,None])+spec[:,:,None]*.15+rim[:,:,None]*np.array([.10,.18,.29]); rgb+=rng.normal(0,.009,hit.shape)[:,:,None];
# nail overlay in same projection
xx,yy=np.meshgrid(xs,ys,indexing='ij'); u=(xx-1.5)*np.cos(angle)+(yy-17)*np.sin(angle); vv=-(xx-1.5)*np.sin(angle)+(yy-17)*np.cos(angle); nn=(u/6.9)**2+(vv/11)**2; nailmask=(nn<1)&hit; rgb[nailmask]=np.array([.86,.65,.60])*(.85+.15*np.sqrt(np.maximum(0,1-nn[nailmask,None])))
rgba=np.concatenate([np.clip(rgb*255,0,255).astype('uint8'),(hit*255).astype('uint8')[:,:,None]],axis=2).transpose(1,0,2); Image.fromarray(rgba).resize((len(xs)*3,len(ys)*3),Image.Resampling.LANCZOS).save(out/'hand_fallback.png')
# Original nebula: multi-scale noise with filamentary dust, no third-party image.
w,h=1536,1024; rng=np.random.default_rng(303); Y2,X2=np.mgrid[-1:1:complex(h),-1.5:1.5:complex(w)]; noise=np.zeros((h,w));
for n,a in [(5,.38),(12,.27),(30,.16),(75,.10),(180,.06),(400,.03)]:
 small=rng.random((n,int(n*1.5))); noise+=zoom(small,(h/small.shape[0],w/small.shape[1]),order=3)[:h,:w]*a
band=np.exp(-((Y2+.46*X2+.15*np.sin(X2*3)+.28*(noise-.5))*2.15)**2); dens=np.maximum(noise-.28,0)**1.6*band; dust=np.clip((noise-.44)*5,0,1); c=np.zeros((h,w,3)); c[:]=[3,5,15]; c+=dens[:,:,None]*np.stack([150+120*np.sin(X2*2)**2,105+85*np.cos(X2*1.3)**2,np.full_like(X2,300)],-1); c*=1-dust[:,:,None]*band[:,:,None]*.45; c+=rng.random((h,w,1))*2; Image.fromarray(np.clip(c,0,255).astype('uint8')).save(out/'nebula.jpg',quality=91)
# Fictional procedural Earth-like globe, high-resolution spherical map (not NASA imagery).
n=1024; yy,xx=np.mgrid[-1:1:complex(n),-1:1:complex(n)]; rr=xx*xx+yy*yy; zz=np.sqrt(np.maximum(0,1-rr)); rng=np.random.default_rng(511)
noise=np.zeros((n,n)); cloud=np.zeros((n,n))
for k,a in [(5,.42),(12,.25),(25,.16),(60,.10),(140,.05),(320,.02)]:
 noise+=zoom(rng.random((k,k)),(n/k,n/k),order=3)[:n,:n]*a
 cloud+=zoom(rng.random((k,k)),(n/k,n/k),order=3)[:n,:n]*a
land=np.clip((noise-.48)*25,0,1); desert=np.clip((noise-.54)*10,0,1); ocean=np.stack([.018+noise*.045,.10+noise*.16,.25+noise*.32],-1); ground=np.stack([.12+desert*.33,.25+desert*.15,.105+desert*.12],-1); col=ocean*(1-land[:,:,None])+ground*land[:,:,None]; cl=np.clip((cloud-.48)*3.8,0,.87); col=col*(1-cl[:,:,None])+np.array([.78,.86,.94])*cl[:,:,None]; diff=np.maximum(0, -.28*xx-.75*yy+.6*zz); col*= (.25+.86*diff[:,:,None]); rim=(1-zz)**3; col+=rim[:,:,None]*np.array([.07,.25,.46]); rgba=np.dstack([np.clip(col*255,0,255).astype('uint8'),(rr<=1).astype('uint8')*255]); Image.fromarray(rgba).save(out/'earth_procedural.png')
