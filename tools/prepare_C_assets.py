"""Offline build: source textures and CC BY scanned hand -> bounded mobile assets."""
from pathlib import Path
import numpy as np, trimesh, json, base64
from PIL import Image
R=Path(__file__).resolve().parents[1]; A=R/'assets'; O=A/'originals'
files=['8k_earth_daymap.jpg','8k_moon.jpg','8k_mars.jpg','8k_jupiter.jpg','8k_saturn.jpg','8k_mercury.jpg','8k_venus_surface.jpg','2k_neptune.jpg']
atlas=Image.new('RGB',(4096,2048))
for i,n in enumerate(files):atlas.paste(Image.open(O/n).convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS),(i%4*1024,i//4*1024))
atlas.save(A/'planet_atlas.jpg',quality=92)
for n,out,size in [('8k_stars_milky_way.jpg','galaxy.jpg',(4096,2048)),('8k_earth_clouds.jpg','clouds.jpg',(2048,1024)),('8k_earth_nightmap.jpg','night.jpg',(2048,1024))]:
 Image.open(O/n).convert('RGB').resize(size,Image.Resampling.LANCZOS).save(A/out,quality=90)
m=trimesh.load(O/'hand-scan/Hand.ply/Hand.ply')
mesh=m.simplify_quadric_decimation(face_count=50000);v=mesh.vertices.copy()
# Anchor the real index fingertip at zero, wrist below; millimetres -> canvas units.
x=v[:,0];y=v[:,1];z=v[:,2]
mesh.vertices=np.column_stack(((x+28)*1.45+(96-y)*.35,(96-y)*1.45,(z-20)*1.45))
mesh.invert() # y-axis coordinate conversion reverses handedness
mesh.visual=trimesh.visual.ColorVisuals(mesh=mesh,vertex_colors=np.tile([188,137,112,255],(len(mesh.vertices),1)))
for side in ['right','left']:
 copy=mesh.copy()
 if side=='left':copy.apply_transform(np.diag([-1,1,1,1]))
 copy.metadata.update(source='Hand by Artec 3D',license='CC BY 3.0',changes='Decimated, transformed, uniform skin material; left mirrored')
 (A/f'hand_scan_{side}.glb').write_bytes(copy.export(file_type='glb'))
# triangles already < 65536 vertices. Interleaved POS NORMAL MAT (same mesh as GLB).
v=np.column_stack((mesh.vertices,mesh.vertex_normals,np.zeros(len(mesh.vertices)))).astype('<f4')
parts=[dict(v=base64.b64encode(v.tobytes()).decode(),i=base64.b64encode(mesh.faces.astype('<u2').tobytes()).decode(),count=int(mesh.faces.size))]
(A/'hand_scan_mesh.json').write_text(json.dumps(parts,separators=(',',':')))
(A/'hand-scan-info.json').write_text(json.dumps(dict(original_triangles=len(m.faces),runtime_triangles=len(mesh.faces),runtime_vertices=len(mesh.vertices),bounds=mesh.bounds.tolist(),textures=False,rigged=False),indent=2))
print('Prepared',len(mesh.faces),'triangles; atlas 4096x2048')
