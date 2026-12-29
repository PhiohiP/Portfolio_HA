"""Phase 5: water and ground loads on the aircraft and on the floats. About 2 minutes."""
import json, csv, sys, numpy as np
from vac import aircraft as ac, water as wt
from vac.loads import *
from vac.ground import *
ac.use_phase4_sizing(); VSO, VS1 = 59., 68.; BETA = float(sys.argv[1]) if len(sys.argv) > 1 else 20.; ENV = json.load(open('results/loads.json')); rows, hist = [], {}; g = None; tb = np.tan(np.radians(BETA)); info = {}; keep = {}
st0 = cases(NOM); MLW = PUB['mlw']
sts = dict(st0); sts['L1 landing weight, payload'] = (MLW, 1300., MLW-st0['A2 payload, no fuel'][0]); sts['L2 landing weight, most fuel'] = (MLW, max(0., MLW-st0['A1 light, no fuel'][0]-PUB['fuel']), min(PUB['fuel'], MLW-st0['A1 light, no fuel'][0]))
def record(kind, name, cg, v, W, dyn, peak=None, extra=''):
    rows.append((kind, name, cg, W, dyn, extra, v))
for nm, case in sts.items():
    W = case[0]; landing = W <= MLW+1
    for xc in (.18, .25, .32):
        p = dict(NOM); p['x_cg'] = xc; L = Loads(p, case, g=g); g = L.g; dcg = (xc-.25)*ac.MAC; x0 = L.cg[0]-dcg; I = Impact(L, x0); ys = PUB['float_spacing']/2; f0 = W*G0
        q_ry = np.sqrt(I.Mr[4, 4]/W)
        base = L.trim(1.2*VSO*KT, 0., 2/3)['F']; zero = np.zeros_like(base); cgx = dcg-STEP                     # CG measured aft of the step
        sym = lambda x, z, Fz, Fx=0.: [((x, sg*ys, z), (Fx, 0, Fz/2)) for sg in (1, -1)]
        ns = wt.nw(W, VSO, BETA)
        cs = {}
        if landing:
            for k, xs in (('step', cgx), ('bow', -.8*wt.LF), ('stern', .85*wt.LA)):                              # 23.529(a)(1): step resultant acts through the CG
                kk = 1. if k == 'step' else .8*float(wt.k1(xs, cgx)); rx = 0. if k == 'step' else (xs-cgx)/q_ry; n = wt.nw(W, VSO, BETA, kk, rx); cs['Water '+k] = (sym(STEP+xs, Z_KEEL, n*f0), n, base, 'water')
            side = .25*tb*ns*f0/2
            for sg in (1, -1): cs['Water unsymmetrical, side on '+('right' if sg > 0 else 'left')] = ([((STEP+cgx, s*ys, Z_KEEL), (0, 0, .75*ns*f0/2)) for s in (1, -1)]+[((STEP+cgx, sg*ys, Z_KEEL+.1), (0, -sg*side, 0))], .75*ns, base, 'water')
        nt = wt.n_takeoff(W, VS1, BETA); cs['Water takeoff, no lift'] = (sym(dcg, Z_KEEL, nt*f0), nt, zero, None)
        # ground
        xm, xn, zg = GEAR['x_main'], GEAR['x_nose'], GEAR['z_ground']; h = L.cg[2]-zg; a_, b_ = dcg-xn, xm-dcg; n = 3.0; Lr = 2/3; K = float(k_drag(W)); V = (n-Lr)*f0; K_ = max(K*n/(n-Lr), .25); D = K_*V
        if landing:
            Vn = V*(b_+K_*h)/(a_+b_); Vm = V-Vn                                                                    # drag opposes the pitch moment in the three-point attitude
            cs['Ground level, three-point'] = (sym(xm, zg, Vm, K_*Vm)+[((xn, sg*ys, zg), (K_*Vn/2, 0, Vn/2)) for sg in (1, -1)], n, base, 'ground')
            cs['Ground level, nose clear'] = (sym(xm, zg, V, D), n, base, 'ground')
            sp = [spin_up(V/2, VSO, .1)*2, 1]; info['spin_up_ratio'] = sp[0]/V
            cs['Ground spin-up'] = (sym(xm, zg, V, sp[0]), n, base, None); cs['Ground spring-back'] = (sym(xm, zg, V, -sp[0]), n, base, None)
            cs['Ground tail-down'] = (sym(xm, zg, V), n, base, 'ground')
            for sg in (1, -1): cs['Ground one wheel '+('right' if sg > 0 else 'left')] = ([((xm, sg*ys, zg), (D/2, 0, V/2))], (n-Lr)/2+Lr, base, 'ground')
        for sg in (1, -1): cs['Ground side '+('right' if sg > 0 else 'left')] = ([((xm, ys, zg), (0, sg*(-.5 if sg > 0 else -.33)*f0*1, 1.33*f0/2)), ((xm, -ys, zg), (0, sg*(-.33 if sg > 0 else -.5)*f0, 1.33*f0/2))], 1.33, zero, None)
        Vn = 1.33*f0*(b_+.8*h)/(a_+b_+.8*h); Vm = 1.33*f0-Vn; cs['Ground braked roll'] = (sym(xm, zg, Vm, .8*Vm)+[((xn, sg*ys, zg), (0, 0, Vn/2)) for sg in (1, -1)], 1.33, zero, None)
        for c, (ld, n_, bs, dy) in cs.items():
            v, qa = I.static(ld, bs); record('static', c, xc, v, nm, 1., extra=(n_, ld, list(qa)))
            if not dy: continue
            if dy == 'water': pul = []; [pul.append((tr, *wt.impact(W/2, wt.sink_for(ns, W/2, 1.2*VSO*KT, tr, BETA), 1.2*VSO*KT, tr, BETA)[:2])) for tr in (3, 6, 9)]
            else: tr_ = 2*stroke(3., W)/sink(W); t = np.linspace(0, 2*tr_, 200); pul = [('half sine', t, np.sin(np.pi*t/t[-1]))]
            for tr, t, pp in pul:
                T, H = I.dynamic(ld, bs, t, pp/pp.max()); record('dynamic', c, xc, np.array([H.max(0), H.min(0)]), nm, tr, extra=(n_, None, None))
                if c == 'Water step' and nm.startswith('L2') and xc == .25 and tr == 6: ir = 3*next(i for i, q in enumerate(L.names) if q[0] == 'WR'); keep = dict(t=T.tolist(), M=(H[:, ir+1]/1e3).tolist(), p=np.interp(T, t, pp/pp.max(), right=0.).tolist(), static=float(rows[-2][-1][ir+1]/1e3) if rows[-2][0] == 'static' else float(I.static(ld, bs)[0][ir+1]/1e3), base=float((L.S@bs)[ir+1]/1e3))
    print(nm, 'done', flush=True)
N = L.names; out = dict(keep=keep, info=info, cases=len(rows)); ix = lambda k: [i for i, q in enumerate(N) if q[0].startswith(k)]
print('groups', sorted({q[0] for q in N}))
def hi_lo(sel, i, comp):
    b = [(float(np.max(r[-1][..., 3*i+comp])), r) for r in sel]; c = [(float(np.min(r[-1][..., 3*i+comp])), r) for r in sel]; return max(b, key=lambda q: q[0]), min(c, key=lambda q: q[0])
wr = ix('WR'); out['y'] = [float(N[i][1]) for i in wr]
for fam in ('Water', 'Ground'):
    for kind in ('static', 'dynamic', 'all'):
        sel = [r for r in rows if r[1].startswith(fam) and (kind == 'all' or r[0] == kind)]; out[f'{fam} {kind}'] = {q: [[hi_lo(sel, i, c)[k][0] for i in wr] for k in (0, 1)] for q, c in (('shear', 0), ('bending', 1), ('torsion', 2))}
    sel = [r for r in rows if r[1].startswith(fam)]
    for grp in sorted({q[0] for q in N}):
        for c, q in enumerate(('shear', 'bending', 'torsion')):
            z = [hi_lo(sel, i, c) for i in ix(grp)]; H, Lw = max((a[0] for a in z), key=lambda w: w[0]), min((a[1] for a in z), key=lambda w: w[0]); out[f'{fam} {grp} {q}'] = dict(max=H[0], cmax=list(H[1][:5]), min=Lw[0], cmin=list(Lw[1][:5])); print(fam, grp, q, '%.1f' % (H[0]/1e3), H[1][:5], '%.1f' % (Lw[0]/1e3), Lw[1][:5])
b = {}
for r in rows:
    i = wr[0]; k = (r[1], r[0]); m = r[-1][..., 3*i+1]; q = b.setdefault(k, [-1e9, 1e9]); q[0] = max(q[0], float(m.max())); q[1] = min(q[1], float(m.min()))
out['root_by_case'] = {f'{k[0]}|{k[1]}': v for k, v in b.items()}
for k, v in out['root_by_case'].items(): print(k, np.round(np.array(v)/1e3, 1))
out['factors'] = {r[1]+' | '+r[3]+' | '+str(r[2]): r[5][0] for r in rows if r[0] == 'static'}
ld = [r for r in rows if r[0] == 'static']; leg = {}
for r in ld:
    for p_, f_ in r[5][1]:
        k = ('nose' if abs(p_[0]-GEAR['x_nose']) < 1e-6 else 'main') if r[1].startswith('Ground') else 'float'; q = leg.setdefault((k, r[1]), [0, 0, 0]); [q.__setitem__(j, max(q[j], abs(float(f_[j])))) for j in range(3)]
out['leg'] = {f'{k[0]}|{k[1]}': v for k, v in leg.items()}
for k, v in out['leg'].items(): print(k, np.round(np.array(v)/1e3, 1))
out['stroke'] = {n: stroke(n, MLW) for n in (2.67, 3., 3.5)}; out['sink'] = sink(MLW); print(out['stroke'], out['sink'], info)
json.dump(out, open('results/water_ground.json' if BETA == 20. else f'results/water_deadrise_{BETA:.0f}.json', 'w'), default=float)
