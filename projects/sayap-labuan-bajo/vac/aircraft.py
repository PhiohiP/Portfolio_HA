"""N219-class amphibian: geometry, mass, sized stiffness, beam model, panels. Published data and assumptions are kept apart."""
import copy, numpy as np
from .beamfe import Frame
from .part23 import parameters
from .panel import allowable
G0 = 9.80665
# ---- published (source in model/SOURCES.md)
PUB = dict(S=41.5, b=19.5, cr=2.800, ct=1.456, sweep_c4=-0.79, dihedral=3.0, St=10.88, bt=7.5, ctr=1.9, ctt=1.0, sweep_t=3.43, Sv=8.34, bv=3.7, cvr=3.0, cvt=1.51, sweep_v=30.95,
           length=16.49, mtow=7030., mlw=6940., oew_land=4309., fuel=1600., gear_removed=365.56, float_len=9.4, float_vol=6.8, float_spacing=4.21, step_frac=0.54, vso_kt=59.)
# ---- assumed: nominal, low, high (uniform in the uncertainty study)
ASM = dict(tc=(0.17, 0.15, 0.19), sig_ult=(280e6, 240e6, 330e6), box_w=(0.45, 0.40, 0.50), t_min=(1.6e-3, 1.3e-3, 2.0e-3), skin_share=(0.60, 0.5, 0.7), ea=(0.38, 0.34, 0.42), wing_cg=(0.43, 0.40, 0.46),
           wing_mass=(1.0, 0.85, 1.15), y_eng=(2.55, 2.35, 2.75), x_eng=(-1.45, -1.75, -1.15), m_eng=(370., 320., 430.), k_mount=(1.0, 0.5, 2.0), float_net=(600., 372., 800.), lh=(8.6, 8.2, 9.0), x_cg=(0.25, 0.18, 0.32),
           fuel_y=(6.5, 5.5, 7.5), clmax=(1.6, 1.45, 1.75), k_tail=(1.0, 0.6, 1.6), k_fus=(1.0, 0.6, 1.6))
NOM = {k: v[0] for k, v in ASM.items()}
E_AL, G_AL, RHO_AL = 72e9, 27e9, 2780.
chord = lambda y: PUB['cr'] + (PUB['ct'] - PUB['cr']) * np.abs(y) / (PUB['b'] / 2)
MAC = 2/3 * PUB['cr'] * (1 + .52 + .52**2) / 1.52


def wing_group_mass(p, n_lim):
    """Raymer's general-aviation wing weight equation, cantilever, returned in kg."""
    S, A, q = PUB['S']*10.764, PUB['b']**2/PUB['S'], .5*.0023769*(190*1.68781)**2
    return p['wing_mass'] * .45359 * .036 * S**.758 * (PUB['fuel']*2.2046)**.0035 * A**.6 * q**.006 * .52**.04 * (100*p['tc'])**-.3 * (1.5*n_lim*PUB['mtow']*2.2046)**.49


PANEL = False     # True: compression allowable from the stiffened panel (vac/panel.py), never above sig_ult; False: sig_ult everywhere (phase 3 and the N219 comparisons)
PLATE = 1.12      # design plate thickness over what ultimate load needs, for strength reserve and fatigue life
FAT_KG = 0.       # plate mass this adds to the empty aircraft, over the sig_ult box


def cases(p):
    oew = PUB['oew_land'] + p['float_net'] + FAT_KG; crew = 170.
    zf = min(PUB['mtow'], oew + crew + 1300.)
    return {'A1 light, no fuel': (oew + crew, 0., 0.), 'A2 payload, no fuel': (zf, 1300., 0.), 'A3 MTOW, payload': (PUB['mtow'], 1300., PUB['mtow'] - zf), 'A4 MTOW, full fuel': (PUB['mtow'], PUB['mtow'] - oew - crew - PUB['fuel'], PUB['fuel'])}


def gust_n(W, p, a):
    q = parameters(PUB['mtow'], PUB['mlw'], PUB['S'], PUB['b'], PUB['vso_kt'], p['clmax'], 20.)
    ws, c = W*2.2046226/(PUB['S']*10.7639), PUB['S']/PUB['b']*3.28084; mu = 2*ws/(.0023769*c*a*32.174)
    return 1 + .88*mu/(5.3+mu)*50*q['VC_kt']*a/(498*ws), q['n_pos']


M_ENV = None      # (y, limit bending) from the phase 4 loads loop; None = preliminary Schrenk estimate


def size_wing(p, a=5.15, n=40):
    """Box sized for the worst of the four mass cases (Schrenk lift, inertia relief). Preliminary: symmetric up-bending only."""
    y = np.linspace(0, PUB['b']/2, n+1); ym = (y[1:]+y[:-1])/2; dy = y[1]-y[0]; c = chord(ym)
    sch = .5*(c/PUB['S'] + 4/np.pi/PUB['b']*np.sqrt(1-(2*ym/PUB['b'])**2)); sch /= 2*sch.sum()*dy
    C = cases(p); nmax = max(max(gust_n(W, p, a)) for W, _, _ in C.values()); mw = wing_group_mass(p, nmax)
    wm = c**1.5; wm = wm/wm.sum()*mw/2; fm = np.where((ym > .9) & (ym < p['fuel_y']), c**2, 0.); fm /= fm.sum(); M = np.zeros(n); Q = np.zeros(n)
    for W, _, fu in C.values():
        nz = max(gust_n(W, p, a)); f = nz*G0*(1.03*W*sch*dy - wm - fm*fu/2)                       # 3% tail download
        pe = -nz*G0*p['m_eng']; m = np.array([(f[i:]*(ym[i:]-ym[i])).sum() + (pe*(p['y_eng']-ym[i]) if p['y_eng'] > ym[i] else 0) for i in range(n)]); M = np.maximum(M, m)
    if M_ENV is not None: M = np.interp(ym, *M_ENV)
    h, w = .85*p['tc']*c, p['box_w']*c; teq = np.maximum(p['t_min'], 1.5*M/(h*p['sig_ult'])/w)
    if PANEL:
        N = 1.5*M/(h*w); t0 = teq; tt = np.linspace(1.2e-3, 9e-3, 400); cap = tt*np.minimum(p['sig_ult'], allowable(tt)); teq = PLATE*np.maximum(p['t_min'], np.interp(N, cap, tt)); wm = wm + 2*RHO_AL*w*dy*(teq-t0); mw = 2*wm.sum()
    tsk = np.maximum(1.0e-3, p['skin_share']*teq); web = np.full(n, 1.5e-3)
    EIv = E_AL*(2*teq*w*(h/2)**2 + 2*web*h**3/12); EIh = E_AL*(2*teq*w**3/12 + 2*web*h*(w/2)**2 + 2*.8e-3*(.3*c)*(.35*c)**2); GJ = G_AL*4*(w*h)**2/(2*w/tsk + 2*h/web)
    box = 2*RHO_AL*dy*((2*teq*w + 2*web*h).sum())
    return dict(ym=ym, dy=dy, M=M, teq=teq, EIv=EIv, EIh=EIh, GJ=GJ, wing_mass=mw, box_mass=box, n=nmax, wm=wm)


def lifting_surfaces(p):
    s = lambda d: np.tan(np.radians(d)); zw, x0 = .95, 5.60 + .25*PUB['cr']
    out = []
    for sg in (1, -1): out.append(dict(name='wing'+'LR'[sg > 0], root=(x0, 0, zw), span=PUB['b']/2, cr=PUB['cr'], ct=PUB['ct'], sw=s(PUB['sweep_c4']), dir=np.array([0, sg*np.cos(np.radians(3.)), np.sin(np.radians(3.))]), ns=18, nc=6, sg=sg))
    xt = x0 + p['lh']
    for sg in (1, -1): out.append(dict(name='htp'+'LR'[sg > 0], root=(xt, 0, 1.75), span=PUB['bt']/2, cr=PUB['ctr'], ct=PUB['ctt'], sw=s(PUB['sweep_t']), dir=np.array([0, sg, 0.]), ns=9, nc=5, sg=sg))
    out.append(dict(name='vtp', root=(xt-1.6, 0, .85), span=PUB['bv'], cr=PUB['cvr'], ct=PUB['cvt'], sw=s(PUB['sweep_v']), dir=np.array([0, 0, 1.]), ns=8, nc=5, sg=1))
    return out


def panels(p, nc=None):
    """PanelAero grid; the normal is lift-up for wing and tail, +y for the fin. nc: chordwise boxes per surface type."""
    g = {k: [] for k in ('offset_P1', 'offset_P3', 'offset_j', 'offset_l', 'offset_k', 'N', 'A', 'l', 'surf', 'eta')}
    for s in lifting_surfaces(p):
        s['nc'] = (nc or {}).get(s['name'][:3], s['nc'])
        e = np.linspace(0, 1, s['ns']+1); r = np.array(s['root'])
        P = lambda eta, xc: r + eta*s['span']*(s['dir'] + np.array([s['sw'], 0, 0])) + np.array([(xc-.25)*(s['cr']+(s['ct']-s['cr'])*eta), 0, 0])
        N = np.cross([1, 0, 0], s['dir']); N = N*(1 if s['name'] == 'vtp' and N[1] > 0 or N[2] > 0 else -1)
        for i in range(s['ns']):
            a, b = (e[i], e[i+1]) if s['sg'] > 0 and s['name'] != 'vtp' else (e[i+1], e[i]); m = (a+b)/2; cm = s['cr']+(s['ct']-s['cr'])*m
            for j in range(s['nc']):
                x = (j+.25)/s['nc']; g['offset_P1'].append(P(a, x)); g['offset_P3'].append(P(b, x)); g['offset_l'].append(P(m, x)); g['offset_k'].append(P(m, (j+.5)/s['nc'])); g['offset_j'].append(P(m, (j+.75)/s['nc']))
                g['N'].append(N); g['l'].append(cm/s['nc']); g['A'].append(cm/s['nc']*(e[i+1]-e[i])*s['span']); g['surf'].append(s['name']); g['eta'].append(m)
    g = {k: np.array(v) for k, v in g.items()}; g['r'] = g['offset_P3']-g['offset_P1']; n = g['n'] = len(g['A'])
    for q in 'jlk': g['set_'+q] = np.arange(6*n).reshape(n, 6)
    return g


def build(p, case, config='amphibian', cantilever=False, engine=True, ne=18):
    """Beam model. Returns frame, node lists per surface, mass data. case: (weight, payload, fuel)."""
    W, pay, fuel = case; F = Frame(); S = size_wing(p); node = {}; surf = {s['name']: s for s in lifting_surfaces(p)}
    def line(s, xc, ne): return [np.array(s['root']) + e*s['span']*(s['dir']+np.array([s['sw'], 0, 0])) + np.array([(xc-.25)*(s['cr']+(s['ct']-s['cr'])*e), 0, 0]) for e in (np.linspace(0, 1, ne+1) if np.isscalar(ne) else ne)]
    ee = p['y_eng']/(PUB['b']/2); n1 = max(2, int(round(ne*ee))); st = np.r_[np.linspace(0, ee, n1+1), np.linspace(ee, 1, ne-n1+1)[1:]]          # a node exactly at the engine
    wr = F.node(line(surf['wingR'], p['ea'], st)[0]); at = lambda q, y: np.interp(y, S['ym'], q)
    for nm in ('wingR',) + (() if cantilever else ('wingL',)):
        s = surf[nm]; L = line(s, p['ea'], st); ids = [wr]+[F.node(q) for q in L[1:]]; node[nm] = ids; yy = st*PUB['b']/2
        for i in range(ne): y = (yy[i]+yy[i+1])/2; F.beam(ids[i], ids[i+1], E_AL*5e-3, at(S['EIv'], y), at(S['EIh'], y), at(S['GJ'], y))
        fy = np.where((S['ym'] > .9) & (S['ym'] < p['fuel_y']), chord(S['ym'])**2, 0.); fy /= fy.sum()
        for y, mw, mf in zip(S['ym'], S['wm'], fy*fuel/2):
            i0 = min(int(np.searchsorted(yy, y))-1, ne-1); u = (y-yy[i0])/(yy[i0+1]-yy[i0])
            for i, wt in ((i0, 1-u), (i0+1, u)):                                           # share each strip between its two nodes
                yn = yy[i]; c = chord(yn); a = F.xyz[ids[i]]; q = wt*mw
                F.lump(ids[i], q, a+np.array([(p['wing_cg']-p['ea'])*c, 0, 0]), np.diag([0, q*(.25*c)**2, q*(.25*c)**2])); q = wt*mf
                if q > 0: F.lump(ids[i], q, a+np.array([(.375-p['ea'])*c, 0, 0]), np.diag([0, q*(p['box_w']*c)**2/12, q*(p['box_w']*c)**2/12]))
        if not engine: continue
        i = int(np.argmin(np.abs(yy-p['y_eng']))); a = F.xyz[ids[i]]; e = F.node(a+np.array([p['x_eng'], 0, -.35])); k = p['k_mount']
        F.beam(ids[i], e, 1e9, 1.2e7*k, 1.2e7*k, 8e6*k); F.lump(e, p['m_eng'], None, p['m_eng']*np.diag([.35, .55, .55]))
        node['eng'+nm[-1]] = [e]
    if cantilever: return F, node, dict(size=S, root=wr)
    # fuselage, tail
    xs = np.linspace(.8, PUB['length']-1.2, 21); fus = [F.node((x, 0, 0)) for x in xs]; node['fus'] = fus; tap = np.interp(xs, [.8, 3, 9.5, PUB['length']], [.5, 1, 1, .35])
    for i in range(20): t = (tap[i]+tap[i+1])/2; k = p['k_fus']*t**3; F.beam(fus[i], fus[i+1], 7e8, 3.4e8*k, 3.4e8*k, 2.2e8*k)
    near = lambda x: fus[int(np.argmin(np.abs(xs-x)))]; F.beam(near(F.xyz[wr][0]), wr, 5e9, 5e8, 5e8, 5e8, up=(1, 0, 0))
    v = surf['vtp']; Lv = line(v, .40, 8); nb = near(Lv[0][0]); vid = [F.node(q) for q in Lv]; node['vtp'] = vid; F.beam(nb, vid[0], 5e9, 3e8, 3e8, 3e8, up=(1, 0, 0))
    kt = p['k_tail']; cv = np.linspace(v['cr'], v['ct'], 9)
    def box(c, tc, t): w, h = .45*c, .85*tc*c; return E_AL*2*t*w*(h/2)**2, E_AL*2*t*w**3/6, G_AL*4*(w*h)**2/(2*(w+h)/t)
    for i in range(8): a, b, g = box((cv[i]+cv[i+1])/2, .12, p.get("fin_plate", 1.6e-3)); F.beam(vid[i], vid[i+1], 3e8, a*kt, b*kt, g*kt, up=(0, 1, 0))
    mv, mt = 9.5*PUB['Sv'], 9.5*PUB['St']
    for i in vid: F.lump(i, mv/9, F.xyz[i]+[.12, 0, 0], np.diag([0, 0, mv/9*.35]))
    hr = min(vid, key=lambda i: abs(F.xyz[i][2]-surf['htpR']['root'][2])); h0 = F.node(line(surf['htpR'], .40, 8)[0]); F.beam(hr, h0, 5e9, 1.5e8*kt, 1.5e8*kt, 1.5e8*kt)
    for nm in ('htpR', 'htpL'):
        s = surf[nm]; ids = [h0]+[F.node(q) for q in line(s, .40, 8)[1:]]; node[nm] = ids; ct = np.linspace(s['cr'], s['ct'], 9)
        for i in range(8): a, b, g = box((ct[i]+ct[i+1])/2, .12, p.get("tail_plate", 1.4e-3)); F.beam(ids[i], ids[i+1], 3e8, a*kt, b*kt, g*kt)
        for i, c in zip(ids, ct): F.lump(i, mt/2*c/ct.sum(), F.xyz[i]+[.05*c, 0, 0], np.diag([0, mt/2*c/ct.sum()*(.25*c)**2]*1+[mt/2*c/ct.sum()*(.25*c)**2]))
    gear = PUB['gear_removed']; mf = gear+p['float_net'] if config == 'amphibian' else 0.; xw = surf['wingR']['root'][0]; ybar = PUB['b']/6*(1+2*.52)/1.52
    xcg = xw + ybar*surf['wingR']['sw'] + (p['x_cg']-.25)*MAC                                       # target CG
    if mf:
        xstep = xw + ybar*surf['wingR']['sw'] + .35; xf = xstep+(.5-PUB['step_frac'])*PUB['float_len']; J = mf/2*PUB['float_len']**2/16
        for sg in (1, -1): F.lump(near(xcg), mf/2, (xf, sg*PUB['float_spacing']/2, -2.0), np.diag([mf/2*.15, J, J]))
    elif config == 'landplane': F.lump(near(xcg), gear, (xcg+.4, 0, -1.3), np.diag([gear*2., gear*3., gear*4.]))
    tot = sum(q[1] for q in F.mass); mx = sum(q[1]*q[2][0] for q in F.mass); rest = W-tot; xr = (W*xcg-mx)/rest          # cabin, systems, crew, payload
    base = np.where((xs > 1) & (xs < 13.5), 1., .15)
    d = xs-xs.mean(); lo, hi = -2., 2.
    for _ in range(80):                                                                        # exponential tilt keeps every lump positive
        k = (lo+hi)/2; w = base*np.exp(k*d); w /= w.sum(); lo, hi = (k, hi) if (w*xs).sum() < xr else (lo, k)
    for i, u in zip(fus, w): m = rest*u; F.lump(i, m, F.xyz[i]+[0, 0, -.1], np.diag([m*.6, m*.35, m*.35]))
    return F, node, dict(size=S, xcg=xcg, xw=xw, rest=rest, tilt=k, float_mass=mf)


def spline(g, F, node):
    """Rows: panel point translation (3n) and rotation (3n) from nodal displacements, linear along each beam."""
    n, N = g['n'], 6*len(F.xyz); T = {}; R = np.zeros((3*n, N)); Z = {q: np.zeros((3*n, N)) for q in 'jl'}
    for i in range(n):
        if g['surf'][i] not in node: continue
        ids = node[g['surf'][i]]; X = np.array([F.xyz[a] for a in ids]); d = X[-1]-X[0]; t = np.clip((g['offset_k'][i]-X[0])@d/(d@d), 0, 1); sn = (X-X[0])@d/(d@d); a = min(max(int(np.searchsorted(sn, t))-1, 0), len(ids)-2); w = (t-sn[a])/(sn[a+1]-sn[a]); w = (1-w, w)
        for u, j in zip(w, (ids[a], ids[a+1])):
            R[3*i:3*i+3, 6*j+3:6*j+6] += u*np.eye(3)
            for q in 'jl':
                r = g['offset_'+q][i]-F.xyz[j]; s = np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]]); Z[q][3*i:3*i+3, 6*j:6*j+3] += u*np.eye(3); Z[q][3*i:3*i+3, 6*j+3:6*j+6] += -u*s
    Nd = np.zeros((n, 3*n)); X1 = np.zeros((n, 3*n))
    for i in range(n): Nd[i, 3*i:3*i+3] = g['N'][i]; X1[i, 3*i:3*i+3] = -np.cross([1, 0, 0], g['N'][i])      # incidence = -d(n.u)/dx
    return X1@R, -Nd@Z['j'], Nd@Z['l']


def use_phase4_sizing(path='data/m_env.npz', fatigue=True):
    """Switch the wing box from the preliminary estimate to the converged phase 4 bending envelope, with the fatigue thickening unless told otherwise."""
    global M_ENV, PANEL, FAT_KG
    z = np.load(path); M_ENV = (z['y'], z['M']); PANEL, FAT_KG = False, 0.
    if fatigue: m0 = size_wing(NOM)['wing_mass']; PANEL = True; FAT_KG = float(size_wing(NOM)['wing_mass']-m0)
