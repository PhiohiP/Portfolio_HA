"""CAD model of the study aircraft in OpenCASCADE. Metres: x aft from the nose, y right, z up. Wing, tail and float geometry is the study geometry; fuselage shape, cabin and systems are drawn by eye."""
import numpy as np, cadquery as cq, os
from scipy.interpolate import PchipInterpolator as PCH
V, S = cq.Vector, cq.Solid; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
PUB = dict(S=41.5, b=19.5, cr=2.800, ct=1.456, sw=-0.79, dih=3.0, bt=7.5, ctr=1.9, ctt=1.0, swt=3.43, bv=3.7, cvr=3.0, cvt=1.51, swv=30.95, L=16.49)
XW, XCG, XSTEP, ZKEEL, YF = 6.3, 6.24, 6.59, -2.65, 2.105; YE = 2.55
AF = np.genfromtxt(os.path.join(ROOT, 'airfoil/n219_section.csv'), delimiter=',', skip_header=1)
OUT = []                                                                     # (id, name, group, material, shape, info)
def add(i, name, group, mat, shape, **info): OUT.append((i, name, group, mat, shape, info)); return shape

def spl(P, closed=False): return cq.Edge.makeSpline([V(*p) for p in P], periodic=closed)
def lin(a, b): return cq.Edge.makeLine(V(*a), V(*b))
def loft(ws, ruled=False): return S.makeLoft(ws, ruled)
def box(x0, x1, y0, y1, z0, z1): return S.makeBox(x1-x0, y1-y0, z1-z0, V(x0, y0, z0))
def prism(P, d):                                                              # planar polygon P swept by vector d
    return S.extrudeLinear(cq.Wire.makePolygon([V(*p) for p in P], close=True), [], V(*d))
def rprism(cx, cz, w, h, r, y0, y1):                                          # rounded rectangle in the x-z plane, swept in y
    return cq.Workplane('XZ', origin=(cx, y0, cz)).sketch().rect(w, h).vertices().fillet(r).finalize().extrude(-(y1-y0)).val()
def cyl(p, d, r, h): return S.makeCylinder(r, h, V(*p), V(*d))
def cone(p, d, r1, r2, h): return cyl(p, d, r1, h) if abs(r1-r2) < 1e-6 else S.makeCone(r1, r2, h, V(*p), V(*d))
def fuse(a, *b): return a.fuse(*b) if b else a
def tube(P, r):
    out = []
    for a, b in zip(P, P[1:]): d = np.subtract(b, a); L = np.linalg.norm(d); out.append(cyl(a, d/L, r, L))
    return cq.Compound.makeCompound(out+[S.makeSphere(r, V(*p), V(0, 0, 1), -90, 90, 360) for p in P[1:-1]])
def mirror(s): return s.mirror('XZ')

# ---------------------------------------------------------------- lifting surfaces
def section(c, tc=None, inset=0.):
    """Closed section in chord axes: list of (x, z) upper from trailing edge to nose, then lower back. tc None = N219 section."""
    if tc is None: x, u, l = AF.T
    else: x = .5*(1-np.cos(np.linspace(0, np.pi, 41))); t = 5*tc*(.2969*np.sqrt(x)-.126*x-.3516*x**2+.2843*x**3-.1015*x**4); u, l = t+.001, -t-.001
    k = np.unique(np.r_[0, 2, 5, 8, 12, 16, 21, 27, 33, 40, 47, 54, 61, 68, 74, 80]) if tc is None else np.arange(0, 41, 3)[:-1].tolist()+[40]
    x, u, l = x[k]*c, u[k]*c, l[k]*c
    if inset > 0:                                                                 # move along the normal, drop the trailing 6%
        def off(z, s): g = np.gradient(z, x+1e-9*np.arange(len(x))); n = np.hypot(1, g); return x-s*(-g)/n*0, z-s*inset*np.minimum(n, 2.2)
        _, u = off(u, 1); _, l = off(l, -1); m = (u-l > .002) & (x > inset*1.3) & (x < .97*c); x, u, l = x[m], u[m], l[m]
    return np.c_[x[::-1], u[::-1]], np.c_[x, l]

def wire(pts, place):
    U, L = pts; P = [place(*p) for p in U]; Q = [place(*p) for p in L]
    e = []
    if np.linalg.norm(np.subtract(P[-1], Q[0])) < 2e-3: e = [spl(P+Q[1:])]
    else: e = [spl(P), lin(P[-1], Q[0]), spl(Q)]
    if np.linalg.norm(np.subtract(P[0], Q[-1])) > 1e-6: e.append(lin(Q[-1], P[0]))
    return cq.Wire.assembleEdges(e)

class Surf:
    """Straight-tapered surface. place(eta, chord fraction, height) gives a point."""
    def __init__(s, x25, z0, y0, span, cr, ct, sweep, dih=0., inc=0., tc=None, fin=False): s.__dict__.update(locals()); s.t = np.tan(np.radians(sweep))
    def c(s, e): return s.cr+(s.ct-s.cr)*e
    def pt(s, e, x, z):
        c = s.c(e); i = np.radians(s.inc); X = x-.25*c; X, z = X*np.cos(i)+z*np.sin(i), z*np.cos(i)-X*np.sin(i); xx = s.x25+s.t*e*s.span+X
        return (xx, z, s.z0+e*s.span) if s.fin else (xx, s.y0+e*s.span, s.z0+e*s.span*np.tan(np.radians(s.dih))+z)
    def solid(s, e0=0., e1=1., inset=0.): return loft([wire(section(s.c(e), s.tc, inset), lambda x, z, e=e: s.pt(e, x, z)) for e in (e0, e1)], True)
    def zone(s, a, b, e0=0., e1=1., side=0, h=.6):
        """Region between chord fractions a and b (a pair of root, tip values is allowed), spanwise e0 to e1; side +1 upper, -1 lower half."""
        A = a if np.iterable(a) else (a, a); B = b if np.iterable(b) else (b, b); f = lambda q, e: (q[0]+(q[1]-q[0])*e)*s.c(e)
        z0, z1 = {0: (-h, h), 1: (0, h), -1: (-h, 0)}[side]; P = [s.pt(e, f(q, e), 0) for e, q in ((e0, A), (e1, A), (e1, B), (e0, B))]
        if s.fin: return prism([(p[0], z0, p[2]) for p in P], (0, z1-z0, 0))
        w = [cq.Wire.makePolygon([V(p[0], p[1], p[2]+z) for p in P], close=True) for z in (z0, z1)]; return loft(w, True)
    def slab(s, e, t):                                                         # rib plane
        p = s.pt(e, 0, 0); return box(p[0]-3, p[0]+5, -1, 1, p[2]-t/2, p[2]+t/2) if s.fin else box(p[0]-2, p[0]+5, p[1]-t/2, p[1]+t/2, -2, 4)

def ribs(s, inner, es, a, b, pre, name, group, holes=True, info=None):
    core = inner.intersect(s.zone(a, b))
    for k, e in enumerate(es):
        r = core.intersect(s.slab(e, .012 if not s.fin else .01)); c = s.c(e)
        if holes:
            for f, d in ((.24, .036), (.34, .044), (.44, .044), (.535, .036)) if s.tc is None else ((.28, .02), (.40, .024), (.52, .02)):
                p = s.pt(e, f*c, (.026 if s.tc is None else 0)*c); r = r.cut(cyl((p[0], p[1]-.2, p[2]), (0, 1, 0), d*c, .4) if not s.fin else cyl((p[0], p[1], p[2]-.2), (0, 0, 1), d*c, .4))
        add(f'{pre}{k+1}', f'{name} {k+1}', group, 'al', r, **(dict(eta=float(e)) | (info or {})))

def wing():
    W = Surf(XW, .95, 0., PUB['b']/2, PUB['cr'], PUB['ct'], PUB['sw'], PUB['dih'], 2.0); outer, inner = W.solid(), W.solid(inset=.014); shell = outer.cut(inner)
    ey = lambda y: y/(PUB['b']/2); g = 'wing'; root = ey(1.02)
    spans = [(root, ey(2.1)), (ey(2.1), ey(3.0)), (ey(3.0), ey(5.4)), (ey(5.4), ey(7.6)), (ey(7.6), .975)]
    for k, (a, b) in enumerate(spans):
        a_, b_ = a+.0004, b-.0004; n = k+1; ym = (a+b)/2
        add(f'W-US{n}', f'Upper skin panel {n}', g, 'skin', shell.intersect(W.zone(.152, .618, a_, b_, 1)), y=ym*9.75, box=1); add(f'W-LS{n}', f'Lower skin panel {n}', g, 'skin', shell.intersect(W.zone(.152, .618, a_, b_, -1)), y=ym*9.75, box=1)
        add(f'W-LE{n}', f'Leading edge {n}', g, 'skin', shell.intersect(W.zone(-.05, .148, a_, b_)), y=ym*9.75); add(f'W-SH{n}', f'Trailing edge shroud {n}', g, 'skin', shell.intersect(W.zone(.622, .715 if k > 0 else .72, a_, b_)), y=ym*9.75)
    c = [('W-CU', 'Centre box upper skin', 1), ('W-CL', 'Centre box lower skin', -1)]
    for i, n, sd in c: q = shell.intersect(W.zone(.152, .618, 0, root-.0004, sd)); add(i, n, g, 'skin', q.fuse(mirror(q)), y=.3, box=1, once=1)
    for i, n, a_, b_ in (('W-CLE', 'Centre leading edge', -.05, .148), ('W-CTE', 'Centre trailing edge', .622, 1.05)): q = shell.intersect(W.zone(a_, b_, 0, root-.0004)); add(i, n, g, 'skin', q.fuse(mirror(q)), y=.3, once=1)
    for i, n, f, t in (('W-FS', 'Front spar', .15, .0055), ('W-RS', 'Rear spar', .62, .0065)): add(i, n, g, 'spar', inner.intersect(W.zone(f-t, f+t, 0, .97)), y=0., box=1, web=1)
    for i, n, x0, x1 in (('W-FC', 'Front spar caps', .156, .178), ('W-RC', 'Rear spar caps', .592, .612)):
        k = inner.cut(W.solid(inset=.034)); add(i, n, g, 'spar', k.intersect(W.zone(x0, x1, 0, .97)), y=0., box=1)
    st = inner.cut(W.solid(inset=.036)); strs = [st.intersect(W.zone(f-.0018, f+.0018, .012, .93, sd)) for f in (.22, .27, .32, .37, .42, .47, .52, .57) for sd in (1, -1)]
    add('W-STU', 'Upper stringers', g, 'al', cq.Compound.makeCompound(strs[0::2]), y=0., box=1); add('W-STL', 'Lower stringers', g, 'al', cq.Compound.makeCompound(strs[1::2]), y=0., box=1)
    es = [ey(y) for y in (.98, 1.5, 2.05, 2.55, 3.05, 3.55, 4.05, 4.55, 5.05, 5.55, 6.05, 6.55, 7.05, 7.55, 8.05, 8.55, 9.05, 9.5)]; ribs(W, inner, es, .157, .612, 'W-R', 'Rib', g)
    nr = inner.intersect(W.zone(.0, .143)); add('W-NR', 'Nose ribs', g, 'al', cq.Compound.makeCompound([nr.intersect(W.slab(e, .008)) for e in es]), y=0.)
    e0, e1 = .62, .95; hinge = .735
    ctl = lambda a, b: outer.intersect(W.zone(hinge, 1.05, a, b)); add('W-F1', 'Inboard flap', g, 'ctl', ctl(ey(1.12), ey(3.4)), hinge=[W.pt(ey(1.12), hinge*W.c(ey(1.12)), 0), W.pt(ey(3.4), hinge*W.c(ey(3.4)), 0)]); add('W-F2', 'Outboard flap', g, 'ctl', ctl(ey(3.42), e0-.002), hinge=[W.pt(ey(3.42), hinge*W.c(ey(3.42)), 0), W.pt(e0, hinge*W.c(e0), 0)])
    add('W-A', 'Aileron', g, 'ctl', ctl(e0, e1), hinge=[W.pt(e0, hinge*W.c(e0), 0), W.pt(e1, hinge*W.c(e1), 0)], aileron=1)
    bw = [cyl(np.array(W.pt(e, (hinge-.035)*W.c(e), .01))-[0, .17, 0], (0, 1, 0), .02, .34) for e in (.66, .78, .90)]; add('W-AB', 'Aileron balance weights', g, 'lead', cq.Compound.makeCompound(bw), aileron=1)
    add('W-TE', 'Fixed trailing edge, outboard', g, 'skin', outer.intersect(W.zone(.722, 1.05, e1+.002, .975)))
    tip = [wire(section(W.c(1)*k, None), lambda x, z, k=k, d=d: (W.pt(1, 0, 0)[0]+W.c(1)*(1-k)*.55+x, 9.75*.976+d, W.pt(1, 0, 0)[2]+z*q)) for k, d, q in ((1.018, 0, 1), (.97, .12, .9), (.82, .2, .62), (.6, .238, .3))]
    add('W-TIP', 'Wing tip', g, 'comp', loft(tip)); add('W-TK', 'Integral fuel tank', g, 'fuel', W.solid(inset=.045).intersect(W.zone(.17, .60, ey(1.55), ey(6.5))), y=4.)
    return W

def tail():
    H = Surf(14.9, 1.75, .0, PUB['bt']/2, PUB['ctr'], PUB['ctt'], PUB['swt'], 0, 0, .12); o, i = H.solid(), H.solid(inset=.010); sh = o.cut(i); g = 'tail'
    for k, (a, b) in enumerate(((.045, .36), (.36, .68), (.68, .98))):
        for sd, n in ((1, 'upper'), (-1, 'lower')): add(f'H-{"UL"[sd < 0]}{k+1}', f'Tailplane {n} skin {k+1}', g, 'skin', sh.intersect(H.zone(-.05, .642, a+.001, b-.001, sd)))
    for n, f in (('front', .16), ('rear', .63)): add(f'H-S{n[0]}', f'Tailplane {n} spar', g, 'spar', i.intersect(H.zone(f-.006, f+.006, 0, .96)))
    ribs(H, i, np.linspace(.05, .95, 9), .168, .622, 'H-RB', 'Tailplane rib', g); add('H-E', 'Elevator', g, 'ctl', o.intersect(H.zone(.667, 1.05, .05, .98)), hinge=[H.pt(.05, .667*H.c(.05), 0), H.pt(.98, .667*H.c(.98), 0)])
    tp = [wire(section(H.c(1)*k, .12), lambda x, z, k=k, d=d: (H.pt(1, 0, 0)[0]+H.c(1)*(1-k)*.5+x, 3.675+d, 1.75+z*q)) for k, d, q in ((1.02, 0, 1), (.93, .06, .8), (.72, .1, .35))]; add('H-T', 'Tailplane tip', g, 'comp', loft(tp))
    F = Surf(13.3, .85, 0, PUB['bv'], PUB['cvr'], PUB['cvt'], PUB['swv'], 0, 0, .12, fin=True); o, i = F.solid(), F.solid(inset=.010); sh = o.cut(i); lo = [dict(once=1)]
    for k, (a, b) in enumerate(((.03, .36), (.36, .68), (.68, .97))):
        for sd, n in ((1, 'right'), (-1, 'left')): add(f'V-{"RL"[sd < 0]}{k+1}', f'Fin {n} skin {k+1}', g, 'skin', sh.intersect(F.zone(-.05, .642, a+.001, b-.001, sd)), once=1)
    for n, f in (('front', .16), ('rear', .63)): add(f'V-S{n[0]}', f'Fin {n} spar', g, 'spar', i.intersect(F.zone(f-.005, f+.005, -.0, .95)), once=1)
    ribs(F, i, np.linspace(.04, .94, 8), .168, .622, 'V-RB', 'Fin rib', g, info=dict(once=1)); add('V-RU', 'Rudder', g, 'ctl', o.intersect(F.zone(.667, 1.05, .10, .97)), once=1, hinge=[F.pt(.10, .667*F.c(.1), 0), F.pt(.97, .667*F.c(.97), 0)])
    tp = [wire(section(F.c(1)*k, .12), lambda x, z, k=k, d=d: (F.pt(1, 0, 0)[0]+F.c(1)*(1-k)*.55+x, z*q, .85+3.7*.971+d)) for k, d, q in ((1.03, 0, 1), (.94, .07, .8), (.7, .12, .35))]; add('V-T', 'Fin tip', g, 'comp', loft(tp), once=1)
    df = [wire(section(c, .5*w), lambda x, z, X=X, Z=Z: (X+x, z, Z)) for c, w, X, Z in ((3.4, .10, 10.3, .92), (2.4, .11, 11.35, 1.18), (1.3, .16, 12.55, 1.62))]; add('V-D', 'Dorsal fin', g, 'comp', loft(df).cut(o), once=1)
    return H, F

# ---------------------------------------------------------------- fuselage
FX = np.array([.03, .10, .28, .70, 1.30, 1.75, 2.25, 2.75, 3.3, 9.6, 10.6, 12., 13.5, 15., 16.0, 16.35])
FT_, FB_, FW_ = (PCH(FX, q) for q in (
    [-.24, -.14, .0, .17, .35, .62, .92, 1.03, 1.05, 1.05, 1.05, 1.04, 1.01, .97, .93, .90], [-.40, -.51, -.64, -.82, -.96, -1.01, -1.04, -1.05, -1.05, -1.05, -.97, -.60, -.10, .34, .60, .70], [.09, .2, .38, .62, .83, .92, .98, 1.01, 1.02, 1.02, 1.0, .86, .61, .34, .16, .09]))
FE = PCH([0, 1, 3, 10, 13, 16.4], [2.05, 2.3, 2.9, 2.9, 2.4, 2.05])
def fpt(x, a, inset=0.):
    t, b, w, e = float(FT_(x))-inset, float(FB_(x))+inset, float(FW_(x))-inset, float(FE(x)); r = lambda q: np.sign(q)*np.abs(q)**(2/e); return (float(x), w*r(np.cos(a)), (t+b)/2+(t-b)/2*r(np.sin(a)))
STA = np.r_[.03, .06, .10, .18, .28, .45, .70, 1., 1.3, 1.55, 1.8, 2.05, 2.3, 2.6, 3., 3.6, 4.5, 6., 7.5, 8.8, 9.6, 10.2, 10.8, 11.5, 12.2, 13., 13.8, 14.6, 15.4, 16., 16.35]
def stations(x0, x1): return np.r_[x0, [x for x in STA if x0+.04 < x < x1-.04], x1]
def ring_wire(x, inset): return cq.Wire.assembleEdges([spl([fpt(x, a, inset) for a in np.linspace(-np.pi/2, 1.5*np.pi, 44, endpoint=False)], True)])
def fsolid(inset, x0, x1): return loft([ring_wire(x, inset) for x in stations(x0, x1)])
def fpan(x0, x1, a0, a1, i0=0., i1=.016, n=15):
    """Skin panel between two stations and two section angles (degrees), built from its own sections."""
    ws = []; A = np.radians(np.linspace(a0, a1, n))
    for x in stations(x0, x1): o = [fpt(x, a, i0) for a in A]; q = [fpt(x, a, i1) for a in A[::-1]]; ws.append(cq.Wire.assembleEdges([spl(o), lin(o[-1], q[0]), spl(q), lin(q[-1], o[0])]))
    return loft(ws)
def frame(x, t, i0, i1): f = lambda k: ring_wire(x-t/2, k); return S.extrudeLinear(f(i0), [f(i1)], V(t, 0, 0))

def fuselage(W, F):
    g = 'fuselage'; wo = W.solid(0, .2, -.004); wo = wo.fuse(mirror(wo)); wbox = box(5.45, 8.75, -1.2, 1.2, .66, 2); wins = []; cabin = []
    for s in (1, -1):
        y = lambda a, b: (a, b) if s > 0 else (-b, -a)
        fr = prism([(1.40, 0, .30), (1.40, 0, 1.2), (2.16, 0, 1.2), (2.22, 0, .80), (1.52, 0, .36)], (0, .60, 0)).moved(cq.Location(V(0, .025 if s > 0 else -.625, 0))); wins.append((f'F-WS{"RL"[s < 0]}', 'Windshield, '+('right' if s > 0 else 'left'), fr, s))
        y0 = .66 if s > 0 else -1.3; wins.append((f'F-CW{"RL"[s < 0]}', 'Cockpit side window, '+('right' if s > 0 else 'left'), prism([(1.62, y0, .12), (1.80, y0, .50), (2.42, y0, .56), (2.62, y0, .52), (2.62, y0, .12)], (0, .64, 0)), s))
        for k in range(8):
            if s < 0 and k == 7: continue
            cabin.append((f'F-W{"RL"[s < 0]}{k+1}', f'Cabin window {"right" if s > 0 else "left"} {k+1}', 3.62+.78*k, s))
    dr = {-1: (9.12, .84, 1.56), 1: (9.15, .84, 1.50)}; dtool = lambda s, m=0.: rprism(dr[s][0], -.06, dr[s][1]-m, dr[s][2]-m, .12, *((.5, 1.4) if s > 0 else (-1.4, -.5)))
    side = {1: (-30, 25.5), -1: (154.5, 210)}; wt = lambda x, s: rprism(x, .24, .36, .44, .12, *((.5, 1.4) if s > 0 else (-1.4, -.5)))
    for i_, n, x, s in cabin: add(i_, n, g, 'glass', fpan(x-.25, x+.25, -4 if s > 0 else 156, 24 if s > 0 else 184, .004, .012, 9).intersect(wt(x, s)), once=1)
    ck = {(s): fpan(1.30, 2.75, *side[s]) for s in (1, -1)}; crown = fpan(1.30, 2.40, 24, 156, n=25)
    for i_, n, t, s in wins: add(i_, n, g, 'glass', (crown if 'WS' in i_ else ck[s]).intersect(t), once=1)
    for s, i_, n in ((-1, 'F-DL', 'Passenger door'), (1, 'F-DR', 'Baggage door')): add(i_, n, g, 'skin', fpan(8.62, 9.66, *((-62, 48) if s > 0 else (132, 242))).intersect(dtool(s, .015)), once=1)
    bays = [(.03, .95, 'Radome and nose'), (.95, 3.0, 'Cockpit section'), (3.0, 4.9, 'Forward cabin section'), (4.9, 6.8, 'Centre section, forward'), (6.8, 8.66, 'Centre section, aft'), (8.66, 10.2, 'Aft cabin section'), (10.2, 12.4, 'Tail section, forward'), (12.4, 14.6, 'Tail section, aft'), (14.6, 16.35, 'Tail cone')]
    for k, (a, b, n) in enumerate(bays):
        a_, b_ = a+.002, b-.002
        if k in (0, 8): add(f'F-B{k}', n, g, 'comp' if k == 0 else 'skin', fsolid(0, a_, b_).cut(fsolid(.016, a_+(.03 if k == 0 else 0), b_)), once=1, x=(a+b)/2); continue
        for t, m, a0, a1 in (('T', 'crown skin', 25.7, 154.3), ('R', 'right side skin', *side[1]), ('L', 'left side skin', *side[-1]), ('B', 'belly skin', 210.2, 329.8)):
            p = fpan(a_, b_, a0, a1, n=25 if t in 'TB' else 13)
            if k == 1 and t in 'TRL':
                for i_, _, w, s in wins:
                    if t == 'T' or s == (1 if t == 'R' else -1): p = p.cut(w)
            if k in (2, 3, 4, 5) and t in 'RL':
                for _, _, x, s in cabin:
                    if s == (1 if t == 'R' else -1) and a-.2 < x < b+.2: p = p.cut(wt(x, s))
            if k == 5: p = p.cut(dtool(1), dtool(-1))
            if t in 'TRL' and k in (3, 4, 5): p = p.cut(wo)
            if t == 'T' and k in (6, 7): p = p.cut(F.solid())
            add(f'F-{t}{k}', f'{n}, {m}', g, 'skin', p, once=1, x=(a+b)/2)
    fx = [.95, 1.45, 1.95, 2.45, 3.0, 3.24, 4.02, 4.64, 4.9, 5.58, 6.35, 6.8, 7.44, 7.92, 8.66, 9.62, 10.2, 10.9, 11.6, 12.4, 13.1, 13.8, 14.6, 15.2]
    for k, x in enumerate(fx):
        main = x in (4.64, 7.44); p = frame(x, .05 if main else .022, .017, .10 if main else .07 if x < 13 else .045)
        if 5.45 < x < 8.75: p = p.cut(wbox)
        if x < 3:
            for w in wins: p = p.cut(w[2])
        add(f'F-F{k+1}', ('Float strut frame ' if main else 'Frame ')+str(k+1), g, 'spar' if main else 'al', p, once=1, x=x)
    st = []
    for a in (-75, -60, -45, -22, -9, 33, 45, 58, 72, 90, 108, 122, 135, 147, 189, 202, 225, 240, 255, 270):
        for x0, x1 in (((1.0, 5.40), (8.80, 14.5)) if 25 < a < 155 else ((1.0, 8.55), (9.70, 14.5)) if (-60 < a < 25 or 155 < a < 240) else ((1.0, 14.5),)):
            if 24 < a < 156 and x0 < 2.4: x0 = 2.45
            if (-15 < a < 24 or 156 < a < 195) and x0 < 3: x0 = 2.70
            da = np.degrees(.007/.95); st.append(loft([cq.Wire.makePolygon([V(*fpt(x, np.radians(a+u), i)) for u, i in ((-da, .017), (da, .017), (da, .043), (-da, .043))], close=True) for x in stations(x0, x1)], True))
    add('F-ST', 'Stringers', g, 'al', cq.Compound.makeCompound(st), once=1)
    fw = lambda x, z: float(FW_(x)-.05)*(1-abs((z-(FT_(x)+FB_(x))/2)/((FT_(x)-FB_(x))/2-.05))**float(FE(x)))**(1/float(FE(x)))
    plate = lambda x0, x1, z0, z1, m=0.: S.extrudeLinear(cq.Wire.makePolygon([V(x, fw(x, z0)-m, z0) for x in np.linspace(x0, x1, 16)]+[V(x, -fw(x, z0)+m, z0) for x in np.linspace(x1, x0, 16)], close=True), [], V(0, 0, z1-z0))
    add('F-FL', 'Cabin floor', g, 'floor', plate(1.35, 10.14, -.79, -.765), once=1)
    add('F-FB', 'Floor beams', g, 'al', cq.Compound.makeCompound([box(x-.01, x+.01, -fw(x, -.93), fw(x, -.93), -.93, -.795) for x in np.arange(1.6, 10.1, .5)]+[box(1.5, 10.1, y-.01, y+.01, -.90, -.795) for y in (-.36, .1, .36)]), once=1)
    disc = lambda x, t, m: S.extrudeLinear(ring_wire(x, m), [], V(t, 0, 0))
    add('F-BK', 'Cockpit partition', g, 'comp', disc(3.02, .02, .08).intersect(box(2.9, 3.2, -2, 2, -.76, .95)).cut(box(2.9, 3.2, -.27, .27, -.76, .72)), once=1); add('F-PB', 'Aft cabin bulkhead', g, 'comp', disc(10.15, .015, .07), once=1); fs = []
    for x, h, w in ((4.75, .02, .25), (5.2, .16, .62), (5.8, .27, .80), (6.8, .30, .84), (7.9, .25, .80), (8.8, .14, .64), (9.6, .02, .28)):
        a = np.linspace(0, np.pi, 13); q = [(x, w*np.sign(np.cos(t))*abs(np.cos(t))**.6, 1.0+(h+.05)*np.sin(t)**.7) for t in a]; fs.append(cq.Wire.assembleEdges([spl(q), lin(q[-1], (x, -w, .84)), lin((x, -w, .84), (x, w, .84)), lin((x, w, .84), q[0])]))
    add('F-WF', 'Wing fairing', g, 'comp', loft(fs).cut(fsolid(.0, 4.6, 9.8)).cut(wo), once=1)

# ---------------------------------------------------------------- engines
def ring(x, y, z, r, h, r2=None): return cone((x, y, z), (1, 0, 0), r, r2 or r, h)
def engine():
    g = 'engine'; ZE = .82; st = [(3.86, .235, .235, .0), (3.98, .31, .32, -.01), (4.3, .36, .40, -.02), (4.9, .40, .45, -.03), (5.5, .41, .44, -.02), (6.2, .36, .36, .0), (6.9, .24, .24, .02), (7.5, .07, .07, .05)]
    def nac(k): return loft([cq.Wire.assembleEdges([spl([(x, YE+(w-k)*np.sign(np.cos(a))*abs(np.cos(a))**.85, ZE+dz+(h-k)*np.sign(np.sin(a))*abs(np.sin(a))**.85) for a in np.linspace(0, 2*np.pi, 28, endpoint=False)], True)]) for x, w, h, dz in st])
    o, i = nac(0), nac(.014); sh = o.cut(i); intake = cq.Workplane('YZ', origin=(3.7, YE, ZE-.27)).sketch().rect(.30, .13).vertices().fillet(.055).finalize().extrude(.7).val(); sh = sh.cut(intake)
    W = Surf(XW, .95, 0., PUB['b']/2, PUB['cr'], PUB['ct'], PUB['sw'], PUB['dih'], 2.0); w = W.solid(.12, .45)
    ex = [cyl((4.52, YE+s*.30, ZE+.10), (.35, s, .05), .085, .24).cut(cyl((4.50, YE+s*.29, ZE+.10), (.35, s, .05), .07, .4)) for s in (1, -1)]
    for i_, n, bb in (('E-CU', 'Upper cowling', box(3, 5.45, 0, 5, ZE, 3)), ('E-CL', 'Lower cowling', box(3, 5.45, 0, 5, -1, ZE-.003)), ('E-NA', 'Nacelle fairing', box(5.46, 9, 0, 5, -1, 3))): add(i_, n, g, 'skin', sh.intersect(bb).cut(w))
    add('E-IN', 'Air intake duct', g, 'comp', cq.Workplane('YZ', origin=(3.88, YE, ZE-.27)).sketch().rect(.32, .15).vertices().fillet(.06).finalize().extrude(.95).cut(cq.Workplane('YZ', origin=(3.8, YE, ZE-.27)).sketch().rect(.29, .12).vertices().fillet(.05).finalize().extrude(1.0)).val())
    y, z = YE, ZE; add('E-GB', 'Reduction gearbox', g, 'steel', fuse(ring(3.90, y, z, .10, .12, .15), ring(4.02, y, z, .15, .16, .17), ring(4.18, y, z, .19, .025)))
    add('E-EX', 'Exhaust case and stubs', g, 'hot', fuse(ring(4.205, y, z, .17, .20, .205), ring(4.405, y, z, .205, .22, .19), *ex)); add('E-GG', 'Gas generator case', g, 'steel', fuse(ring(4.625, y, z, .215, .03), ring(4.655, y, z, .20, .24, .22), ring(4.895, y, z, .235, .025), ring(4.92, y, z, .18, .2), *[cyl((4.66, y+.225*np.cos(a), z+.225*np.sin(a)), (1, 0, 0), .012, .24) for a in np.arange(0, 6.28, .449)]))
    add('E-AG', 'Accessory gearbox', g, 'steel', fuse(ring(5.12, y, z, .215, .11), cyl((5.23, y+.08, z+.08), (1, 0, 0), .06, .14), cyl((5.23, y-.09, z+.02), (1, 0, 0), .05, .16), cyl((5.23, y, z-.1), (1, 0, 0), .055, .1)))
    fw = i.intersect(box(5.42, 5.435, 0, 5, -1, 3)); add('E-FW', 'Firewall', g, 'steel', fw)
    mt = [tube([(4.76, y+.24*np.cos(a), z+.24*np.sin(a)), (5.42, y+.30*np.cos(b), z+.30*np.sin(b))], .014) for a, b in ((.6, .8), (.6, 0), (2.54, 2.34), (2.54, 3.14), (-.7, -.8), (-.7, 0), (3.84, 3.94), (3.84, 3.14))]; add('E-MT', 'Engine mount truss', g, 'spar', cq.Compound.makeCompound(mt))
    sp = cq.Workplane('XZ').moveTo(3.35, 0).spline([(3.40, .085), (3.52, .165), (3.70, .215), (3.85, .228)], includeCurrent=True).lineTo(3.85, 0).close().revolve(360, (3.35, 0), (4, 0)).val().moved(cq.Location(V(0, y, z))); add('E-SP', 'Spinner', g, 'metal', sp, prop=1)
    add('E-HB', 'Propeller hub', g, 'steel', fuse(ring(3.72, y, z, .11, .16), *[cyl((3.76, y, z), (0, np.cos(a), np.sin(a)), .05, .23) for a in np.arange(4)*np.pi/2]), prop=1)
    def blade():
        ws = []
        for r, c, t, b in ((.20, .085, .082, 58), (.32, .13, .055, 50), (.55, .205, .034, 40), (.85, .225, .024, 31), (1.12, .195, .017, 25), (1.29, .13, .011, 22), (1.35, .06, .006, 21)):
            a = np.linspace(0, 2*np.pi, 20, endpoint=False); u = c/2*np.cos(a)+.02*(1-(r/.8)**2)*0; v = t/2*np.sin(a)*(1+.35*np.cos(a)); q = np.radians(b); ws.append(cq.Wire.assembleEdges([spl([(3.76+u_*np.sin(q)+v_*np.cos(q), y+u_*np.cos(q)-v_*np.sin(q), z+r) for u_, v_ in zip(u, v)], True)]))
        return loft(ws)
    B = blade()
    for k in range(4): add(f'E-P{k+1}', f'Propeller blade {k+1}', g, 'prop', B.rotate(V(3.76, y, z), V(4.76, y, z), 90*k+45), prop=1)

# ---------------------------------------------------------------- floats, drawn on the hydrostatics lines of vac/hydro.py
LF, LA, BM, HF, DR = 5.076, 4.324, 1.28, 1.125, np.tan(np.radians(20.))
def fline(x, rnd=.10, inset=0.):
    if x < 0: u = np.clip((-x-.30*LF)/(.70*LF), 0, 1); w = BM/2*np.sqrt(1-.85*u*u); k = .55*HF*u**2.2
    else: u = np.clip((x-.35*LA)/(.65*LA), 0, 1); w = BM/2*(1-.35*u**1.5); k = .06+np.tan(np.radians(6.))*x
    top = HF-.12*HF*(u if x > 0 else 0); w -= inset; k += inset*1.15; top -= inset; return w, k, top, rnd*HF
def hsec(x, inset=0.):
    w, k, top, r = fline(x, inset=inset); X = XSTEP+x; P = lambda y, z: (X, YF+y, ZKEEL+z); ch = k+DR*w; D = [P(q*w, top-r*q*q) for q in np.linspace(1, -1, 9)]
    return cq.Wire.assembleEdges([lin(P(0, k), P(w, ch)), lin(P(w, ch), D[0]), spl(D), lin(D[-1], P(-w, ch)), lin(P(-w, ch), P(0, k))])
def hull(inset=0.):
    e = inset; fb = loft([hsec(x, inset) for x in np.r_[-LF+e, np.linspace(-LF*.93, -.30*LF, 10), -.8, -1e-4-0*e]]); ab = loft([hsec(x, inset) for x in np.r_[1e-4, .8, np.linspace(.35*LA, LA*.97, 7), LA-e]]); return fb, ab
EDGE = {10: [-5.076, -3.576, -2.776, -2.076, -1.476, -.776, -.176, .624, 1.424, 2.424, 4.324]}
def floats(edges):
    g = 'float'; EDGE.update({int(k): v for k, v in edges.items()}); fb, ab = hull(); fi, ai = hull(.011); sf, sa = fb.cut(fi), ab.cut(ai.fuse(ai.moved(cq.Location(V(-.02, 0, 0))))); X = lambda x: XSTEP+x; E = EDGE[10]
    well = rprism(XCG+.62, ZKEEL+.95, .86, .75, .1, YF-.17, YF+.17)
    for k in range(10):
        a, b = X(E[k])+(.0015 if k else -.1), X(E[k+1])-(.0015 if k < 9 else -.1); q = [s.intersect(box(a, b, 0, 5, -4, 0)) for s in (sf, sa)]; q = [s for s in q if s.Volume() > 1e-7]; q = q[0].fuse(q[1]) if len(q) > 1 else q[0]
        zc = lambda x: ZKEEL+fline(x)[1]
        for t, n, bb in (('D', 'deck', box(a, b, 0, 5, ZKEEL+.93, 0)), ('H', 'hull plating', box(a, b, 0, 5, -4, ZKEEL+.9285))):
            p = q.intersect(bb).cut(well); add(f'FL-{t}{k+1}', f'Float {n}, bay {k+1}', g, 'skin', p, fx=(E[k]+E[k+1])/2, bay=k)
    inn = [hull(.013)[0], hull(.013)[1]]
    for n, ed in EDGE.items():
        for k, x in enumerate(ed[1:-1]):
            p = inn[0 if x < 0 else 1].intersect(box(X(x)-.005, X(x)+.005, 0, 5, -4, 0)); add(f'FL-B{n}-{k+1}', f'Watertight bulkhead {k+1}', g, 'spar', p.cut(well), variant=n, fx=x)
    for k, s in ((8, .3), (9, .7)):
        q = hull(.03)[1].intersect(box(X(E[k])+.015, X(E[k+1])-.03, 0, 5, -4, 0)); lo, hi = -4., 0.; V0 = q.Volume()
        for _ in range(18): m = (lo+hi)/2; lo, hi = (m, hi) if q.intersect(box(0, 20, 0, 5, m, 1)).Volume() > s*V0 else (lo, m)
        add(f'FL-FO{k+1}', f'Foam, compartment {k+1}, {int(s*100)}% full', g, 'foam', q.intersect(box(0, 20, 0, 5, m, 1)), variant='foam', bay=k)
    kl = [S.extrudeLinear(cq.Wire.makePolygon([V(X(x), YF-.02, ZKEEL+fline(x)[1]-.0), V(X(x), YF, ZKEEL+fline(x)[1]-.022), V(X(x), YF+.02, ZKEEL+fline(x)[1])], close=True), [], V(.001, 0, 0)) for x in (0,)]
    ks = loft([cq.Wire.makePolygon([V(X(x), YF-.022, ZKEEL+fline(x)[1]+.012), V(X(x), YF, ZKEEL+fline(x)[1]-.02), V(X(x), YF+.022, ZKEEL+fline(x)[1]+.012)], close=True) for x in np.r_[np.linspace(-LF+.1, -.3*LF, 9), -.02]], True); add('FL-K', 'Keel strip', g, 'spar', ks, fx=-1)
    w, k, top, r = fline(-LF); bp = cq.Workplane('YZ', origin=(X(-LF)-.10, YF, ZKEEL+(k+top)/2+.03)).sketch().rect(2*w+.05, top-k-.10).vertices().fillet(.12).finalize().extrude(.16).edges('<X').fillet(.05).val(); add('FL-BU', 'Bow bumper', g, 'rubber', bp, fx=-LF)
    wr = prism([(X(LA)-.02, YF-.012, ZKEEL+.52), (X(LA)+.34, YF-.012, ZKEEL+.42), (X(LA)+.36, YF-.012, ZKEEL+.02), (X(LA)+.10, YF-.012, ZKEEL+.02)], (0, .024, 0)); add('FL-WR', 'Water rudder', g, 'ctl', wr, fx=LA)
    def wheel(x, z, r, w, name, i): t = S.makeTorus(r*.68, r*.32, V(x, YF, z), V(0, 1, 0)); add(i, name+' tyre', g, 'rubber', t); add(i+'H', name+' hub', g, 'metal', fuse(cyl((x, YF-w*.4, z), (0, 1, 0), r*.45, w*.8), cyl((x, YF-w*.55, z), (0, 1, 0), r*.12, w*1.1)))
    xm, zm = XCG+.62, ZKEEL+1.0; wheel(xm, zm, .33, .2, 'Main wheel', 'G-M'); add('G-ML', 'Main gear leg', g, 'steel', fuse(cyl((xm, YF+.13, zm), (-1, 0, -.35), .035, .62), cyl((xm, YF-.13, zm), (-1, 0, -.35), .035, .62)))
    zn = ZKEEL+HF+.16; xn = XCG-3.9; wheel(xn, zn, .19, .12, 'Nose wheel', 'G-N'); add('G-NL', 'Nose gear leg', g, 'steel', fuse(cyl((xn, YF+.10, zn), (1, 0, -.12), .024, .62), cyl((xn, YF-.10, zn), (1, 0, -.12), .024, .62), box(xn+.52, xn+.72, YF-.13, YF+.13, zn-.17, zn-.02)))
    def strut(p, q, c=.16, t=.055, n=None):
        p, q = np.array(p, float), np.array(q, float); d = q-p; L = np.linalg.norm(d); d /= L; ex = np.array([1, 0, 0])-d*d[0]; ex /= np.linalg.norm(ex); ey = np.cross(d, ex); a = np.linspace(0, 2*np.pi, 18, endpoint=False)
        return loft([cq.Wire.assembleEdges([spl([tuple(o+ex*(c/2*np.cos(k)+.02*np.sin(k)**2)+ey*t/2*np.sin(k)) for k in a], True)]) for o in (p, q)], True)
    zd = ZKEEL+HF-.05; A = [(4.64, .80, -.86), (7.44, .80, -.86)]; B = [(4.64, YF, zd), (7.44, YF, zd)]
    for i_, n, p, q in (('S-F', 'Front strut', A[0], B[0]), ('S-A', 'Aft strut', A[1], B[1]), ('S-D', 'Diagonal strut', A[0], (7.20, YF, zd))): add(i_, n, 'struts', 'metal', strut(p, q, *((.16, .055) if i_ != 'S-D' else (.10, .04))))
    for i_, n, x in (('S-SF', 'Front spreader bar', 4.64), ('S-SA', 'Aft spreader bar', 7.44)): add(i_, n, 'struts', 'metal', strut((x, -YF+.35, ZKEEL+.80), (x, YF-.35, ZKEEL+.80), .14, .05), once=1)
    for k, x in enumerate((4.64, 7.44)): add(f'S-FT{k+1}', f'Deck fitting {k+1}', 'struts', 'steel', cyl((x, YF, zd-.02), (0, 0, 1), .11, .09))

# ---------------------------------------------------------------- cabin and systems
def seat(crew=False):
    w = .46; f = cq.Workplane('XY').box(.46, w, .10).edges('|Y').fillet(.04).edges('>Z').fillet(.02).val().moved(cq.Location(V(.0, 0, .40)))
    b = cq.Workplane('XY').box(.10, w, .66).edges('>Z').fillet(.045).edges('|Z').fillet(.03).val().rotate(V(0, 0, 0), V(0, 1, 0), 12).moved(cq.Location(V(.29, 0, .76))); h = cq.Workplane('XY').box(.08, .26, .17).edges().fillet(.035).val().rotate(V(0, 0, 0), V(0, 1, 0), 12).moved(cq.Location(V(.385, 0, 1.14)))
    fr = [tube([(-.17, y, .0), (-.17, y, .35), (.2, y, .35), (.24, y, 0)], .014) for y in (-.18, .18)]; return cq.Compound.makeCompound([f, b, h]), cq.Compound.makeCompound(fr)
def cabin():
    zf = -.765; c, f = seat(); P = []
    for r in range(6): P += [(3.75+.80*r, y, zf) for y in (-.62, .22, .69)]
    P.append((8.6, .69, zf)); P = P[:19]
    mv = lambda s, p: s.moved(cq.Location(V(*p)))
    for k, p in enumerate(P): add(f'C-S{k+1}', f'Passenger seat {k+1}', 'cabin', 'fabric', mv(c, p), once=1); add(f'C-SF{k+1}', f'Seat frame {k+1}', 'cabin', 'steel', mv(f, p), once=1)
    for n, y, i_ in (('Captain seat', -.45, 'L'), ('First officer seat', .45, 'R')): add(f'C-C{i_}', n, 'cabin', 'fabric2', mv(c, (2.48, y, zf)), once=1); add(f'C-CF{i_}', n+' frame', 'cabin', 'steel', mv(f, (2.48, y, zf)), once=1)
    ip = fsolid(.05, 1.35, 1.9).intersect(prism([(1.42, -1, -.18), (1.50, -1, .30), (1.62, -1, .345), (1.80, -1, .33), (1.72, -1, .26), (1.64, -1, -.18)], (0, 2, 0))); add('C-IP', 'Instrument panel', 'cabin', 'panel', ip, once=1)
    d = [box(1.655+.012, 1.72, y-.13, y+.13, .0, .20) for y in (-.62, -.32, .32, .62)]+[box(1.66, 1.72, -.12, .12, .0, .20)]; add('C-DS', 'Displays', 'cabin', 'screen', cq.Compound.makeCompound(d), once=1)
    pd = prism([(1.62, -.15, -.76), (1.62, -.15, -.10), (1.80, -.15, -.12), (2.12, -.15, -.36), (2.12, -.15, -.76)], (0, .30, 0)); lv = [cyl((1.93, y, -.22), (-.2, 0, 1), .009, .17) for y in (-.09, -.05, .0, .04, .09)]+[S.makeSphere(.02, V(1.896, y, -.05), V(0, 0, 1), -90, 90, 360) for y in (-.09, -.05, .0, .04, .09)]
    add('C-PD', 'Centre pedestal', 'cabin', 'panel', pd, once=1); add('C-LV', 'Power, propeller and condition levers', 'cabin', 'steel', cq.Compound.makeCompound(lv), once=1)
    for n, y, i_ in (('Captain', -.45, 'L'), ('First officer', .45, 'R')): add(f'C-Y{i_}', n+' control wheel', 'cabin', 'panel', cq.Compound.makeCompound([cyl((1.66, y, -.08), (1, 0, .05), .02, .30), tube([(1.97, y-.15, .06), (1.97, y-.13, -.09), (1.97, y+.13, -.09), (1.97, y+.15, .06)], .016)]), once=1, control='wheel'); add(f'C-R{i_}', n+' rudder pedals', 'cabin', 'steel', cq.Compound.makeCompound([box(1.42, 1.45, y+s*.1-.05, y+s*.1+.05, -.66, -.50) for s in (1, -1)]), once=1)
def systems(W):
    g = 'systems'; p = lambda y, f, dz=0: (lambda q: (q[0], q[1], q[2]+dz))(W.pt(y/9.75, f*W.c(y/9.75), 0))
    add('Y-CA', 'Aileron cable', g, 'red', tube([(1.95, .45, -.70), (4.9, .30, -.86), (7.78, .25, -.86), (7.80, .55, .70), p(1.0, .655), p(7.6, .655), p(7.65, .70)], .007)); add('Y-CE', 'Elevator cables', g, 'yellow', cq.Compound.makeCompound([tube([(1.95, y, -.72), (10.6, y, -.88), (12.6, y*.6, -.30), (14.2, y*.3, .45), (14.75, y*.3, 1.66)], .007) for y in (.06, -.06)]), once=1)
    add('Y-CR', 'Rudder cables', g, 'green', cq.Compound.makeCompound([tube([(1.50, y, -.72), (10.6, y, -.90), (12.6, y*.6, -.25), (14.2, y*.35, .42), (14.5, y*.4, .95)], .007) for y in (.16, -.16)]), once=1)
    add('Y-FU', 'Fuel line', g, 'orange', tube([p(1.6, .5, -.05), p(2.3, .5, -.02), p(2.55, .14, -.02), (5.38, YE, .80)], .013)); add('Y-BA', 'Batteries', g, 'panel', fuse(box(.95, 1.25, -.30, -.05, -.60, -.36), box(.95, 1.25, .05, .30, -.60, -.36)), once=1); add('Y-AV', 'Avionics rack', g, 'steel', fuse(box(10.35, 10.75, -.45, .45, -.42, -.38), *[box(10.36, 10.74, -.42+.22*k, -.24+.22*k, -.38, -.16) for k in range(4)]), once=1)
