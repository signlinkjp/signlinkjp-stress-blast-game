"""No.001-D7 hand: rig the raw Artec scan, pose it and bake the shading attributes.

  python3 tools/prepare_D7_hand.py            # D7 relaxed open pose  -> hand_d7_rigged_mesh.json
  python3 tools/prepare_D7_hand.py --pose d5  # shipped hand          -> hand_d7_mesh.json

The second mode is the one the app ships. It keeps the D5/D6 hand exactly as it was
(`assets/hand_d2_mesh.json` — the pointing hand the game had before D7, same 25,002
vertices and 50,000 triangles in the same order) and only brings the D7 skin work:
the fragment-shader bake, and the nail / along / side / crease masks, which are
anatomical labels of each scan vertex and therefore carry over by vertex index from
the rigged mesh. Ambient occlusion is measured again on the pointing pose, because
that is the one thing that depends on how the fingers sit.

Base: `assets/hand_scan_mesh.json` — the Artec 3D hand scan (CC BY 3.0) decimated to
50,000 triangles. The scan is an open right hand seen from the back with the wrist at
the top. D7 turns it so the fingers point up and the back of the hand faces the
camera, then poses it with a real digit rig (MCP / PIP / DIP chains with weights that
fade across each joint), the way a hand actually rests:

    index  - extended, a gentle natural curve
    middle, ring, pinky - relaxed half-curl, brought slightly together
    thumb  - resting outward

It then mirrors and scales the result into the layout box the app's layout maths
expects (fingertip at the origin, wrist at y = 250.8), measures the scan's own
features and writes `assets/hand_d7_mesh.json`: same 50,000 triangles, 25,002
vertices, 11 floats per vertex.

    pos(3) normal(3) ao(1) nail(1) along(1) side(1) crease(1)

* `ao`     - ambient occlusion from a point-cloud ray test (creases, finger valleys)
* `nail`   - the scan's own nail plates: distal, dorsal and smooth
* `along`  - normalised distance from the fingertip (0 at the tip, 1 at the knuckle)
* `side`   - how much the surface faces away from the palm (1 = back of the hand)
* `crease` - knuckle and finger-fold lines, so the shader darkens where skin folds
"""
from pathlib import Path
import base64
import json
import sys

import numpy as np
import trimesh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

R = Path(__file__).resolve().parents[1]
A = R / 'assets'
SRC = A / 'hand_scan_mesh.json'
DST_RIG = A / 'hand_d7_rigged_mesh.json'   # D7 open-hand rig: the source of the masks
DST = A / 'hand_d7_mesh.json'              # what tools/build.py packs into the app
POSE_SRC = A / 'hand_d2_mesh.json'         # D5/D6 hand: the pointing pose the game ships

# Pose in degrees. MCP / PIP / DIP, positive curls toward the palm.
POSE = {
    'index': (4.0, 8.0, 5.0),
    'middle': (10.0, 16.0, 8.0),
    'ring': (12.0, 18.0, 9.0),
    'pinky': (14.0, 18.0, 10.0),
    'thumb': (8.0, 12.0, 0.0),
}
# Degrees of adduction (toward the middle finger), applied at the knuckle.
ADDUCT = {'index': 0.0, 'middle': -5.0, 'ring': -11.0, 'pinky': -17.0, 'thumb': 3.0}

TARGET_HEIGHT = 250.8   # layout box of the app (see handRect in src/renderer.js)


def load_mesh(path, stride):
    part = json.loads(Path(path).read_text())[0]
    v = np.frombuffer(base64.b64decode(part['v']), '<f4').reshape(-1, stride).astype(np.float64)
    f = np.frombuffer(base64.b64decode(part['i']), '<u2').reshape(-1, 3).astype(np.int64)
    return v, f


def load():
    v, f = load_mesh(SRC, 7)
    return v[:, :3].copy(), v[:, 3:6].copy(), f


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def vertex_normals(p, f):
    tri = p[f]
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    vn = np.zeros_like(p)
    for k in range(3):
        np.add.at(vn, f[:, k], fn)
    ln = np.linalg.norm(vn, axis=1)
    ln[ln == 0] = 1
    return vn / ln[:, None]


def adjacency(p, f):
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    e = np.unique(np.sort(e, axis=1), axis=0)
    w = np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1) + 1e-6
    n = len(p)
    rows = np.concatenate([e[:, 0], e[:, 1]])
    cols = np.concatenate([e[:, 1], e[:, 0]])
    ws = np.concatenate([w, w])
    return coo_matrix((ws, (rows, cols)), shape=(n, n)).tocsr()


def rotate180x(p, n):
    p = p.copy()
    p[:, 1] *= -1
    p[:, 2] *= -1
    n = n.copy()
    n[:, 1] *= -1
    n[:, 2] *= -1
    return p, n


def find_tips(p, adj):
    wrist = int(np.argmin(p[:, 1]))
    d = dijkstra(adj, directed=False, indices=[wrist])[0]
    bands = [(-16, 22), (22, 62), (70, 102), (110, 152)]
    tips = [int(np.where((p[:, 0] > lo) & (p[:, 0] < hi))[0][
                 np.argmax(d[(p[:, 0] > lo) & (p[:, 0] < hi)])]) for lo, hi in bands]
    thumb_sel = np.where(p[:, 0] < -30)[0]
    return tips, int(thumb_sel[np.argmax(d[thumb_sel])])


def chain_from_tip(p, adj, tip, reach):
    d = dijkstra(adj, directed=False, indices=[tip])[0]
    sel = np.where(d < reach)[0]
    din = d[sel]
    pts, dists = [], []
    for a in np.arange(0, reach - 4, 4.0):
        m = sel[(din >= a) & (din < a + 4.0)]
        if len(m) < 6:
            continue
        pts.append(p[m].mean(0))
        dists.append(a + 2.0)
    return np.array(pts), np.array(dists), d


def joints(ch_pts, ch_d, fracs):
    d = ch_d / ch_d[-1]
    return [np.array([np.interp(fr, d, ch_pts[:, k]) for k in range(3)]) for fr in fracs]


def rot_about(pts, ang, pivot, axis):
    c, sn = np.cos(ang), np.sin(ang)
    q = pts - pivot
    out = q * c + np.cross(axis, q) * sn + np.outer(q @ axis, axis) * (1 - c)
    return out + pivot


def pose_digit(p, d_tip, j0, j1, j2, angles, digit_len, adduct=0.0, palm=np.array([0.0, 0.0, -1.0])):
    a0, a1, a2 = [np.deg2rad(v) for v in angles]
    fwd = (j1 - j0) / (np.linalg.norm(j1 - j0) or 1)
    lateral = np.cross(fwd, palm)
    lateral /= np.linalg.norm(lateral) or 1
    t1 = float(np.linalg.norm(j1 - j0))
    t2 = float(np.linalg.norm(j2 - j0))
    s = (p - j0) @ fwd
    mask = 1 - smoothstep(digit_len * .92, digit_len + 26, d_tip)
    w0 = smoothstep(-12, 12, s) * mask
    w1 = smoothstep(t1 - 13, t1 + 13, s) * mask
    w2 = smoothstep(t2 - 13, t2 + 13, s) * mask

    q = p.copy()
    if abs(adduct) > 1e-6:                       # swing the digit across the hand
        ang = np.deg2rad(adduct)
        q = q + (rot_about(p, ang, j0, np.array([0.0, 0.0, 1.0])) - p) * w0[:, None]
        j1 = rot_about(j1[None, :], ang, j0, np.array([0.0, 0.0, 1.0]))[0]
        j2 = rot_about(j2[None, :], ang, j0, np.array([0.0, 0.0, 1.0]))[0]
    # joint positions follow the earlier rotations
    J1 = rot_about(j1[None, :], a0, j0, lateral)[0]
    J2 = rot_about(rot_about(j2[None, :], a0, j0, lateral), a1, J1, lateral)[0]
    q = q + (rot_about(q, a0, j0, lateral) - q) * w0[:, None]
    q = q + (rot_about(q, a1, J1, lateral) - q) * w1[:, None]
    q = q + (rot_about(q, a2, J2, lateral) - q) * w2[:, None]
    return q


def ambient_occlusion(p, nrm, tree):
    dirs = []
    for i in range(16):
        z = 1 - 2 * (i + .5) / 16
        r = np.sqrt(max(0., 1 - z * z))
        th = i * 2.399963
        dirs.append([r * np.cos(th), r * np.sin(th), z])
    dirs = np.array(dirs)
    radii = [4.0, 6.5, 9.5, 13.5, 18.5, 25.0]
    occl = np.zeros(len(p))
    total = np.zeros(len(p))
    for d in dirs:
        w = np.clip(nrm @ d, 0, 1) ** 1.4
        total += w
        hit = np.zeros(len(p))
        for r in radii:
            dist, _ = tree.query(p + d * r, k=1)
            hit = np.maximum(hit, (dist < 1.5) * (1 - (r - radii[0]) / (radii[-1] * 1.25)))
        occl += w * hit
    ao = 1 - np.clip(occl / np.maximum(total, 1e-6) * 2.1, 0, 1)
    return np.clip(ao ** 1.15, 0.08, 1)


def normal_variation(nrm, adj):
    """Mean angular difference to the neighbours: nails and nail folds are smooth."""
    nb = adj @ nrm
    ln = np.linalg.norm(nb, axis=1)
    ln[ln == 0] = 1
    cosang = np.clip((nb / ln[:, None] * nrm).sum(1), -1, 1)
    return np.arccos(cosang)


def render_fallback(p, f, nrm, ao, nail):
    """Canvas-fallback sprite of the same pose, drawn into the box the 2D hand uses."""
    from PIL import Image, ImageDraw
    left, top, ww, hh, K = -115, -30, 320, 340, 2
    img = Image.new('RGBA', (ww * K, hh * K), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    light = np.array([-.45, .60, .75]); light /= np.linalg.norm(light)
    depth = p[f].mean(1)[:, 2]
    order = np.argsort(depth)
    for i in order:
        a, b, c = f[i]
        n = nrm[[a, b, c]].mean(0); n /= (np.linalg.norm(n) or 1)
        lam = max(0.0, float(n @ light))
        shade = .18 + .95 * lam
        ao_f = float(ao[[a, b, c]].mean())
        nail_f = float(nail[[a, b, c]].mean())
        base = np.array([.62, .40, .33]) * shade * (.35 + .65 * ao_f)
        base = base + np.array([.16, .13, .12]) * nail_f
        col = tuple(int(max(0, min(1, v)) * 255) for v in base) + (255,)
        pts = [( (p[v][0] - left) * K, (p[v][1] - top) * K ) for v in (a, b, c)]
        dr.polygon(pts, fill=col)
    img.save(A / 'hand_d7_fallback.png')
    print('wrote', A / 'hand_d7_fallback.png')


def main():
    p0, n0, f = load()
    p, n = rotate180x(p0, n0)
    nrm = vertex_normals(p, f)
    adj = adjacency(p, f)
    tips, thumb = find_tips(p, adj)
    names = ['index', 'middle', 'ring', 'pinky']
    tip_of = {}
    out = p.copy()
    for nm, tip in zip(names, tips):
        pts, dd, d_tip = chain_from_tip(p, adj, tip, 122.0)
        j3, j2, j1, j0 = joints(pts, dd, [0.0, 0.28, 0.60, 0.995])
        L = float(np.linalg.norm(j0 - p[tip]))
        out = pose_digit(out, d_tip, j0, j1, j2, POSE[nm], L, ADDUCT[nm])
        tip_of[nm] = (tip, d_tip, L)
    pts, dd, d_tip = chain_from_tip(p, adj, thumb, 78.0)
    j3, j2, j1, j0 = joints(pts, dd, [0.0, 0.26, 0.58, 0.995])
    L = float(np.linalg.norm(j0 - p[thumb]))
    out = pose_digit(out, d_tip, j0, j1, j2, POSE['thumb'], L, ADDUCT['thumb'], palm=np.array([0.0, 0.0, 1.0]))
    tip_of['thumb'] = (thumb, d_tip, L)

    # soften the deformed joints a little (skin folds, not creases)
    mesh = trimesh.Trimesh(vertices=out, faces=f, process=False)
    trimesh.smoothing.filter_taubin(mesh, lamb=0.28, nu=-0.30, iterations=1)
    out = np.asarray(mesh.vertices, dtype=np.float64)

    # Layout box: fingertip at the origin, wrist at +250.8, mirrored so +y is down
    # the screen exactly like the app's projection expects.
    ix = tips[0]
    y_top = out[ix, 1]
    k = TARGET_HEIGHT / (y_top - out[:, 1].min())
    out = out.copy()
    out[:, 0] = (out[:, 0] - out[ix, 0]) * k
    out[:, 1] = (y_top - out[:, 1]) * k
    out[:, 2] = out[:, 2] * k
    f = f[:, ::-1].copy()          # mirror flips the winding
    nrm = vertex_normals(out, f)
    print('layout bounds', np.round(out.min(0), 1), np.round(out.max(0), 1))

    adj = adjacency(out, f)
    tree = cKDTree(out)
    ao = ambient_occlusion(out, nrm, tree)
    var = normal_variation(nrm, adj)

    along = np.ones(len(out))
    side = np.zeros(len(out))
    nail = np.zeros(len(out))
    crease = np.zeros(len(out))
    palm_dir = nrm[out[:, 1] > out[:, 1].max() - 26].mean(0)
    palm_dir /= np.linalg.norm(palm_dir) or 1
    for nm, (tip, d_tip, L) in tip_of.items():
        sel = np.where(d_tip < L + 30)[0]
        u = np.clip(d_tip[sel] / (L + 6), 0, 1)
        along[sel] = np.minimum(along[sel], u)
        dorsal = nrm[sel][u < .4].mean(0)
        dorsal /= np.linalg.norm(dorsal) or 1
        if np.dot(dorsal, palm_dir) < 0:
            dorsal = -dorsal
        s = np.clip(nrm[sel] @ dorsal, 0, 1)
        side[sel] = np.maximum(side[sel], s)
        # Nail plate: an ellipse on the dorsal face of the distal phalanx, measured in
        # the digit's own frame (fwd = tip toward the knuckle).
        pt = out[tip]
        fwd = out[sel][np.argmax(u)] - pt
        fwd /= np.linalg.norm(fwd) or 1
        across = np.cross(fwd, dorsal)
        across /= np.linalg.norm(across) or 1
        rel = out[sel] - pt
        a = rel @ fwd
        b = rel @ across
        Ra = max(L * .20, 12.0)
        Rb = max(np.percentile(np.abs(b[u < .5]), 92), 7.0) * 1.02
        r = np.sqrt(((a - Ra * .55) / Ra) ** 2 + (b / Rb) ** 2)
        plate = (1 - smoothstep(.78, 1.0, r)) * smoothstep(.30, .55, s)
        nail[sel] = np.maximum(nail[sel], plate)
        for c, wd, amp in ((.30, .05, .55), (.58, .055, .5), (.82, .06, .4)):
            crease[sel] = np.maximum(crease[sel], np.exp(-((1 - u - c) / wd) ** 2) * amp * smoothstep(.05, .5, s))

    data = np.column_stack([out, nrm, ao, nail, along, side, crease]).astype('<f4')
    DST_RIG.write_text(json.dumps([dict(v=base64.b64encode(data.tobytes()).decode(),
                                        i=base64.b64encode(f.astype('<u2').tobytes()).decode(),
                                        count=f.size)], separators=(',', ':')))
    meta = {
        'source': 'Artec 3D hand scan (CC BY 3.0), decimated to 50,000 triangles; D7 relaxed pose',
        'triangles': int(len(f)), 'vertices': int(len(out)), 'stride_float': 11,
        'attributes': ['position', 'normal', 'ao', 'nail', 'along', 'side', 'crease'],
        'bounds': [np.round(out.min(0), 2).tolist(), np.round(out.max(0), 2).tolist()],
        'pose': POSE, 'adduct': ADDUCT,
        'ao_mean': round(float(ao.mean()), 4),
        'nail_vertices': int((nail > .35).sum()),
        'crease_vertices': int((crease > .15).sum()),
    }
    (A / 'hand_d7_rigged_meta.json').write_text(json.dumps(meta, indent=2))
    if '--fallback' in sys.argv:
        render_fallback(out, f, nrm, ao, nail)
    print(json.dumps(meta, indent=2))


def pose_d5():
    """Ship the D5/D6 pointing hand with the D7 skin attributes."""
    geo, f = load_mesh(POSE_SRC, 7)
    rig, rig_f = load_mesh(DST_RIG, 11)
    if not np.array_equal(f, rig_f):
        raise SystemExit('the pointing mesh and the rigged mesh must share the same faces')
    p = geo[:, :3].copy()
    nrm = geo[:, 3:6].copy()
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1)[:, None], 1e-9)
    tree = cKDTree(p)
    ao = ambient_occlusion(p, nrm, tree)
    nail, along = rig[:, 7].copy(), rig[:, 8].copy()
    # `along` is normalised per digit (0 at the fingertip, 1 at the knuckle) and is a label of
    # the scan vertex, so it carries over. `side` and `crease` are measured again: in this pose
    # the whole back of the hand faces the camera, and the crease rings have to sit on that side.
    dorsal = nrm[p[:, 1] > p[:, 1].max() - 26].mean(0)
    dorsal /= np.linalg.norm(dorsal) or 1
    if dorsal[2] < 0:
        dorsal = -dorsal
    side = np.clip(nrm @ dorsal, 0, 1) ** 1.15
    bend = np.clip((side - .05) / .45, 0, 1)
    crease = np.zeros(len(p))
    for c, wd, amp in ((.30, .05, .55), (.58, .055, .5), (.82, .06, .4)):
        crease = np.maximum(crease, np.exp(-((1 - along - c) / wd) ** 2) * amp * bend)
    data = np.column_stack([p, nrm, ao, nail, along, side, crease]).astype('<f4')
    DST.write_text(json.dumps([dict(v=base64.b64encode(data.tobytes()).decode(),
                                    i=base64.b64encode(f.astype('<u2').tobytes()).decode(),
                                    count=f.size)], separators=(',', ':')))
    meta = {
        'source': 'Artec 3D hand scan (CC BY 3.0), decimated to 50,000 triangles; '
                  'D5/D6 pointing pose kept as-is, D7 skin attributes',
        'triangles': int(len(f)), 'vertices': int(len(p)), 'stride_float': 11,
        'attributes': ['position', 'normal', 'ao', 'nail', 'along', 'side', 'crease'],
        'bounds': [np.round(p.min(0), 2).tolist(), np.round(p.max(0), 2).tolist()],
        'pose': 'D5/D6 pointing hand (assets/hand_d2_mesh.json), unchanged',
        'ao_mean': round(float(ao.mean()), 4),
        'side_mean': round(float(side.mean()), 4),
        'nail_vertices': int((nail > .35).sum()),
        'crease_vertices': int((crease > .15).sum()),
    }
    (A / 'hand_d7_meta.json').write_text(json.dumps(meta, indent=2))
    render_fallback(p, f, nrm, ao, nail)
    print(json.dumps(meta, indent=2))


if __name__ == '__main__':
    if '--pose' in sys.argv and sys.argv[sys.argv.index('--pose') + 1].lower() in ('d5', 'd6', 'd2'):
        pose_d5()
    else:
        main()
