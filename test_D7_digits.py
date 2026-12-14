from pathlib import Path
import base64,struct,sys,math,json
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'tools'))
from refine_D7_digits import refine_assets
p=R/'assets/hand_d7_mesh.json'
a=json.loads(p.read_text())[0]
b,png,report=refine_assets(p);b=b[0]
assert a['i']==b['i'] and a['count']==b['count']==150000
x=list(struct.iter_unpack('<11f',base64.b64decode(a['v'])))
y=list(struct.iter_unpack('<11f',base64.b64decode(b['v'])))
assert len(x)==len(y)==25002
assert 0<report['adjusted_vertices']<10000
assert report['max_displacement']<8
assert report['face_flips']==0
assert .4<=report['min_area_ratio']<=report['max_area_ratio']<=3.
assert all(v==w for v,w in zip(x,y) if v[1]<=15 or v[1]>=190)
assert all(v[6:]==w[6:] for v,w in zip(x,y))
assert all(math.isfinite(c) for v in y for c in v)
assert png.startswith(b'\x89PNG')
print(report)
