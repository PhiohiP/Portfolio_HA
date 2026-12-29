"""Build every part, mirror the right-hand ones, tessellate, write web/model.glb and a STEP file.  python build.py [step]"""
import json, struct, sys, time, numpy as np, cadquery as cq
sys.path.insert(0, '.'); import parts as P
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopLoc import TopLoc_Location
from OCP.BRep import BRep_Tool
from OCP.BRepLib import BRepLib
from OCP.BRepGProp import BRepGProp_Face
from OCP.gp import gp_Pnt, gp_Vec
t0 = time.time(); D = json.load(open('../web/study.json')); lap = lambda s: print(f'{time.time()-t0:6.0f}s {s} {len(P.OUT)}', flush=True)
W = P.wing(); lap('wing'); H, F = P.tail(); lap('tail'); P.fuselage(W, F); lap('fuselage'); P.engine(); lap('engine'); P.floats(D['float']['edges']); lap('floats'); P.cabin(); P.systems(W); lap('cabin')

def mesh(sh, tol, ang):
    BRepMesh_IncrementalMesh(sh.wrapped, tol, False, ang, False); V, N, I, n0 = [], [], [], 0
    for f in sh.Faces():
        loc = TopLoc_Location(); T = BRep_Tool.Triangulation_s(f.wrapped, loc)
        if T is None: continue
        tr = loc.Transformation(); rev = f.wrapped.Orientation().name.endswith('REVERSED'); g = BRepGProp_Face(f.wrapped); m = T.NbNodes(); v = np.empty((m, 3)); nn = np.zeros((m, 3)); uv = T.HasUVNodes()
        for k in range(m):
            q = T.Node(k+1).Transformed(tr); v[k] = q.X(), q.Y(), q.Z()
            if uv:
                a = T.UVNode(k+1); pt, ve = gp_Pnt(), gp_Vec(); g.Normal(a.X(), a.Y(), pt, ve); L = ve.Magnitude(); nn[k] = (ve.X()/L, ve.Y()/L, ve.Z()/L) if L > 1e-12 else (0, 0, 0)
        tri = np.array([T.Triangle(k+1).Get() for k in range(T.NbTriangles())])-1
        if rev: tri = tri[:, [0, 2, 1]]
        c = np.cross(v[tri[:, 1]]-v[tri[:, 0]], v[tri[:, 2]]-v[tri[:, 0]]); acc = np.zeros((m, 3)); [np.add.at(acc, tri[:, j], c) for j in range(3)]; bad = np.linalg.norm(nn, axis=1) < .5; nn[bad] = acc[bad]
        s = np.sign((nn*acc).sum(1)); nn *= np.where(s == 0, 1, s)[:, None]; nn /= np.linalg.norm(nn, axis=1)[:, None]+1e-12; V.append(v); N.append(nn); I.append(tri+n0); n0 += m
    return np.vstack(V), np.vstack(N), np.vstack(I)

def edges(sh, tol):
    seg = []; seen = set()
    for e in sh.Edges():
        if e.geomType() == 'OTHER' and e.Length() < 1e-4: continue
        c = BRepAdaptor_Curve(e.wrapped); fs = None
        try: q = GCPnts_QuasiUniformDeflection(c, tol); p = np.array([(q.Value(i+1).X(), q.Value(i+1).Y(), q.Value(i+1).Z()) for i in range(q.NbPoints())])
        except Exception: continue
        if len(p) < 2: continue
        key = tuple(np.round(p[len(p)//2], 4)); 
        if key in seen: continue
        seen.add(key); seg.append(np.stack([p[:-1], p[1:]], 1).reshape(-1, 3))
    return np.vstack(seg) if seg else np.zeros((0, 3))

TOL = dict(cabin=(.006, .45), systems=(.004, .8), engine=(.003, .35), fuselage=(.003, .22), float=(.003, .25)); parts = []; buf = b''; acc = []; bv = []; meshes = []; nodes = []; tot = 0
def push(a, target, ctype, atype, norm=False, mm=False):
    global buf
    buf += b'\0'*(-len(buf) % 4); st = {'VEC3': 4 if a.dtype == np.int8 else 8}.get(atype)
    if atype == 'VEC3': a = np.c_[a, np.zeros(len(a), a.dtype)]                    # keep 4-byte alignment
    b = a.tobytes(); bv.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(b), target=target, **({'byteStride': st} if st else {}))); buf += b
    A = dict(bufferView=len(bv)-1, componentType=ctype, count=len(a), type=atype, **({'normalized': True} if norm else {}))
    if mm: A |= dict(min=a[:, :3].min(0).tolist(), max=a[:, :3].max(0).tolist())
    acc.append(A); return len(acc)-1
fail = []
for i, name, grp, mat, sh, info in P.OUT:
    tol, ang = TOL.get(grp, (.003, .25))
    try: v, n, tri = mesh(sh, tol, ang)
    except Exception as e: fail.append((i, str(e)[:60])); continue
    ed = edges(sh, tol*1.5) if grp != 'systems' else np.zeros((0, 3)); vol = abs(sh.Volume())
    for side in ((1,) if info.get('once') else (1, -1)):
        vv, nn, tt, ee = (v, n, tri, ed) if side > 0 else (v*[1, -1, 1], n*[1, -1, 1], tri[:, [0, 2, 1]], ed*[1, -1, 1]); lo, hi = vv.min(0), vv.max(0); c, s = (lo+hi)/2, max((hi-lo).max()/2, 1e-3)/32767
        q = np.round((vv-c)/s).astype(np.int16); pi = push(q, 34962, 5122, 'VEC3', mm=True); ni = push(np.round(nn*127).astype(np.int8), 34962, 5120, 'VEC3', True); ix = tt.reshape(-1); ix = ix.astype(np.uint16 if len(vv) < 65535 else np.uint32); ii = push(ix, 34963, 5123 if ix.dtype == np.uint16 else 5125, 'SCALAR')
        pr = [dict(attributes=dict(POSITION=pi, NORMAL=ni), indices=ii)]
        if len(ee): pr.append(dict(attributes=dict(POSITION=push(np.round((ee-c)/s).clip(-32767, 32767).astype(np.int16), 34962, 5122, 'VEC3', mm=True)), mode=1))
        ex = {k: (float(x) if isinstance(x, (np.floating, np.integer)) else np.round(np.array(x, float), 4).tolist() if k == 'hinge' else x) for k, x in info.items() if k != 'once'}
        if side < 0 and 'hinge' in ex: ex['hinge'] = [[a, -b, d] for a, b, d in ex['hinge']]
        pid = i if info.get('once') else i+('.R' if side > 0 else '.L'); meshes.append(dict(primitives=pr)); nodes.append(dict(mesh=len(meshes)-1, name=pid, translation=c.tolist(), scale=[float(s)]*3, extras=dict(title=name+('' if info.get('once') else ', right' if side > 0 else ', left'), group=grp, mat=mat, side=0 if info.get('once') else side, vol=round(vol, 6), size=np.round(hi-lo, 3).tolist(), **ex))); tot += len(tt)
lap(f'meshed: {tot} triangles, failed {fail}')
G = dict(asset=dict(version='2.0', generator='OpenCASCADE via CadQuery'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, accessors=acc, bufferViews=bv, buffers=[dict(byteLength=len(buf))])
j = json.dumps(G, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4); buf += b'\0'*(-len(buf) % 4)
open('../web/model.glb', 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(j)+len(buf))+struct.pack('<II', len(j), 0x4E4F534A)+j+struct.pack('<II', len(buf), 0x004E4942)+buf); print('parts', len(nodes), 'MB', round((len(j)+len(buf))/1e6, 1))
if 'step' in sys.argv:
    A = cq.Assembly(name='N219_class_amphibian')
    for i, name, grp, mat, sh, info in P.OUT:
        if info.get('variant') in (4, 6, 8, '4', '6', '8'): continue
        A.add(sh, name=i)
        if not info.get('once'): A.add(P.mirror(sh), name=i+'_L')
    A.export('../../model/n219_class_amphibian.step'); lap('step')
import gzip, base64
z = base64.b64encode(gzip.compress(open('../web/model.glb', 'rb').read(), 9, mtime=0)); open('../web/model.txt', 'wb').write(z); print('packed for the page', round(len(z)/1e6, 1), 'MB')          # text, so any static host serves it
