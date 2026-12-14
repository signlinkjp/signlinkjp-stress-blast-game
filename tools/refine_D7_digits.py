"""D7.1 local digit correction. Original topology, tip, wrist and layout are preserved."""
import base64, io, json, math, struct
from pathlib import Path
from PIL import Image, ImageDraw

def smooth(a,b,x):
    t=max(0.,min(1.,(x-a)/(b-a)))
    return t*t*(3.-2.*t)

def refine_point(x,y,z):
    center=0.31*y-5.
    wi=smooth(15.,31.,y)*(1.-smooth(87.,116.,y))*(1.-smooth(12.,25.,abs(x-center)))
    dx=(x-center)*.16*wi
    dy=-1.6*wi
    dz=1.5*wi
    wt=(1.-smooth(7.,32.,x))*smooth(115.,126.,y)*(1.-smooth(170.,190.,y))
    distal=1.-smooth(-25.,7.,x)
    dx+=wt*(2.8*distal+1.0*(1.-distal))
    dy+=wt*(-5.8*distal+2.4*(1.-distal))
    dz+=wt*1.2
    return x+dx,y+dy,z+dz

def normal(v):
    l=math.sqrt(sum(x*x for x in v)) or 1.
    return tuple(x/l for x in v)

def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])

def face_normal(points, tri):
    a,b,c=(points[i] for i in tri)
    return cross(tuple(b[k]-a[k] for k in range(3)),tuple(c[k]-a[k] for k in range(3)))

def length(v):
    return math.sqrt(sum(x*x for x in v))

def constrain_faces(old, proposed, faces):
    """Back off only problematic vertices and neighbours; check packed float32 geometry."""
    neighbours=[set() for _ in old]
    for a,b,c in faces:
        neighbours[a].update((b,c))
        neighbours[b].update((a,c))
        neighbours[c].update((a,b))
    base_normals=[face_normal(old,tri) for tri in faces]
    deltas=[tuple(b[k]-a[k] for k in range(3)) for a,b in zip(old,proposed)]
    scales=[1.]*len(old)
    for iteration in range(13):
        moved=[struct.unpack('<3f',struct.pack('<3f',*(a[k]+d[k]*s for k in range(3)))) for a,d,s in zip(old,deltas,scales)]
        bad=set()
        flips=0
        min_ratio,max_ratio=math.inf,0.
        for tri,a in zip(faces,base_normals):
            b=face_normal(moved,tri)
            l=length(a)
            if l<=1e-10: continue
            ratio=length(b)/l
            dot=sum(x*y for x,y in zip(a,b))
            min_ratio=min(min_ratio,ratio)
            max_ratio=max(max_ratio,ratio)
            if dot<=0: flips+=1
            if dot<=0 or ratio<.4 or ratio>3.: bad.update(tri)
        if not bad:
            return moved,dict(face_flips=flips,min_area_ratio=round(min_ratio,6),max_area_ratio=round(max_ratio,6),constraint_passes=iteration,locally_damped=sum(s<1. and math.dist(a,b)>1e-7 for s,a,b in zip(scales,old,moved)))
        adjacent=set().union(*(neighbours[i] for i in bad))-bad
        for i in adjacent: scales[i]*=.8
        for i in bad: scales[i]*=.5
    raise ValueError('D7.1 digit correction failed triangle safety bounds')

def refine_assets(path):
    original=json.loads(Path(path).read_text())
    if len(original)!=1: raise ValueError('Unexpected D7 mesh parts')
    m=original[0]
    v=[list(t) for t in struct.iter_unpack('<11f',base64.b64decode(m['v']))]
    f=list(struct.iter_unpack('<3H',base64.b64decode(m['i'])))
    if len(v)!=25002 or len(f)!=50000 or m['count']!=150000:
        raise ValueError('Unexpected D7 pointing mesh topology')
    old=[tuple(a[:3]) for a in v]
    moved,face_report=constrain_faces(old,[refine_point(*p) for p in old],f)
    changed=[math.dist(a,b)>1e-7 for a,b in zip(old,moved)]
    assert all(not c for c,p in zip(changed,old) if p[1]<=15 or p[1]>=190)
    accum=[[0.,0.,0.] for _ in v]
    for tri in f:
        a,b,c=(moved[i] for i in tri)
        n=cross(tuple(b[k]-a[k] for k in range(3)),tuple(c[k]-a[k] for k in range(3)))
        for i in tri:
            for k in range(3): accum[i][k]+=n[k]
    for i,a in enumerate(v):
        if not changed[i]: continue
        a[:3]=moved[i]
        n=normal(accum[i])
        if sum(n[k]*a[k+3] for k in range(3))<0: n=tuple(-x for x in n)
        a[3:6]=normal(tuple(.8*n[k]+.2*a[k+3] for k in range(3)))
    img=Image.new('RGBA',(640,680),(0,0,0,0)); draw=ImageDraw.Draw(img)
    light=normal((-.45,-.60,.80))
    for tri in sorted(f,key=lambda ids:sum(v[i][2] for i in ids)):
        pts=[v[i] for i in tri]
        n=normal(tuple(sum(a[k] for a in pts) for k in range(3,6)))
        lam=max(0.,sum(n[k]*light[k] for k in range(3)))
        ao=sum(a[6] for a in pts)/3.
        nail=smooth(.12,.55,sum(a[7] for a in pts)/3.)
        shade=(.31+.94*lam)*(.55+.45*ao)
        rgb=[min(255,max(0,round(255*((base*(1.-nail)+plate*nail)*shade)))) for base,plate in zip((.64,.40,.32),(.73,.58,.52))]
        draw.polygon([((a[0]+115)*2,(a[1]+30)*2) for a in pts],fill=tuple(rgb)+(255,))
    buf=io.BytesIO();img.save(buf,format='PNG')
    packed=b''.join(struct.pack('<11f',*a) for a in v)
    report={'vertices':len(v),'triangles':len(f),'adjusted_vertices':sum(changed),'max_displacement':round(max(math.dist(a,b) for a,b in zip(old,moved)),5),'tip_wrist_unchanged':True,**face_report}
    return [dict(m,v=base64.b64encode(packed).decode())],buf.getvalue(),report
