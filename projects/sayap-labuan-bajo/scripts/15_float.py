"""Phase 5: two-compartment flooding, float shell loads and pressures, nose gear, towing and jacking. About 6 minutes."""
import json, itertools, numpy as np
from multiprocessing import Pool
from vac.hydro import *
from vac import water as wt
from vac.ground import *
W, ZCG, out = PUB['mtow'], 2.65+.10, {}                                    # CG 0.10 m above the fuselage beam, keel 2.65 m below it
F = {q: Floats(lines=q, nx=62, ny=10, nz=16) for q in ('balanced', 'full_bow')}
def job(a): q, xcg, n, pr = a; return a, verdict(F[q].curve(W, (xcg, ZCG), pr, n, heel=np.radians(np.arange(0, 23, 2.))))
if __name__ == '__main__':
    for q, f in F.items(): r = f.curve(W, (-STEP, ZCG)); out['intact '+q] = dict(verdict(r), height=f.h, xc=float((f.v*f.p[:, 0]).sum()/f.v.sum()), curve=[[float(np.degrees(a[0])), float(a[1])] for a in r]); print(q, {k: v for k, v in out['intact '+q].items() if k != 'curve'})
    J = [(q, xc, n, pr) for q in F for xc in (-STEP-.154, -STEP, -STEP+.154) for n in range(4, 11) for pr in itertools.combinations(range(n), 2)]
    with Pool(2) as P: R = P.map(job, J, chunksize=8)
    T = {}
    for (q, xc, n, pr), v in R: d = T.setdefault(f'{q}|{xc+STEP:+.2f}|{n}', dict(pairs=0, lost=[], heel=0., arm=9.)); d['pairs'] += 1; d['lost'] += [] if v['floats'] else [pr]; (v['floats'] and (d.__setitem__('heel', max(d['heel'], v['heel'])), d.__setitem__('arm', min(d['arm'], v['max_arm']))))
    out['flood'] = T
    for k, d in T.items(): print(k, d['pairs'], 'lost', len(d['lost']), d['lost'][:8], 'heel %.1f arm %.2f' % (d['heel'], d['arm']))
    out['min_n_no_heel'] = 2/(1-W/(2*FLOAT['volume']*RHO_W)); print('capacity bound', out['min_n_no_heel'])
    # float as a beam on two struts; K1 not reduced for the float itself
    WL, VSO, VS1, ry = PUB['mlw'], 59., 68., None; cgx = -STEP; sx = [d-STEP for d in STRUT]; b = {}
    ry = 3.45                                                                # pitch gyration radius of the loads model

    for nm, xs in (('bow', -.8*LF), ('step', cgx), ('stern', .85*LA)):
        n = wt.nw(WL, VSO, 20., 1. if nm == 'step' else float(wt.k1(xs, cgx)), 0. if nm == 'step' else (xs-cgx)/ry); R_ = n*WL*wt.G0/2; P = float(wt.pressures(xs, WL, VSO, VS1)[2]); ell = R_/(P*FLOAT['beam']); arm = max(0, sx[0]-xs, xs-sx[1]); a, c = xs-sx[0], sx[1]-xs
        M = R_*arm if arm else R_*a*c/(a+c)-R_*min(ell, 2*min(a, c))/8; b[nm] = dict(n=n, load=R_, x=xs, M=M, min_pressure=P, spread=ell); print(nm, {k: round(v, 2) for k, v in b[nm].items()})
    out['float_beam'] = b; X = np.array([-LF, -.75*LF, -LF/2, -.25*LF, -1e-9, 1e-6, LA/2, LA]); p = wt.pressures(X, WL, VSO, VS1); out['pressure'] = dict(x=X.tolist(), keel=p[0].tolist(), chine=p[1].tolist(), frame=p[2].tolist()); print(np.round(np.array(p)/1e3, 1))
    # nose gear 23.499 (static load at forward CG), towing 23.509, jacking 23.507
    xm, xn = GEAR['x_main'], GEAR['x_nose']; dc = -.07*MAC; Ns = W*G0*(xm-dc)/(xm-xn)/2; Ms = W*G0*(.07*MAC-xn)/(xm-xn)/2; v = 2.25*Ns
    out['nose'] = dict(static=Ns, vertical=v, aft=.8*v, forward=.4*v, side=.7*v); out['main_static'] = Ms; out['tow'] = dict(main=.225*W*G0, nose=.3*W*G0, nose45=.15*W*G0); out['jack'] = dict(main_v=1.35*Ms, main_h=.4*Ms, nose_v=1.35*Ns, nose_h=.4*Ns); out['pivot'] = dict(vertical=W*G0/2, friction=.8*W*G0/2)
    print({k: out[k] for k in ('nose', 'main_static', 'tow', 'jack', 'pivot')}); json.dump(out, open('results/float.json', 'w'), default=float)
