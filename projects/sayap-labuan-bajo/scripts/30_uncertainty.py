"""How sure are the verdicts? Spread of wing margin, aileron flutter, safe life and flooded stability over the assumptions. About 15 minutes on two cores.
Ranges are engineering judgement unless a source is named in RANGES. A share of failures is a share of samples in these ranges, not a probability of failure of a real aircraft."""
import itertools, json, numpy as np
from multiprocessing import Pool
from vac import aircraft as ac; ac.use_phase4_sizing()
from vac.aircraft import *; from vac.loads import *; from vac import controls as ct
from vac.hydro import Floats, verdict; from vac.ground import STEP
rng = np.random.default_rng(23); A = json.load(open('results/loads.json')); C = cases(NOM)
RANGES = dict(allowable=(.90, 1.08, 'crippling curve against test, sheet minimum against typical'), fixity=(1., 2., 'panel end fixity at the ribs: 1 is pinned'), twist=(.85, 1.1, 'scatter on the stringer twist factor from the shell runs'), rib=(.95, 1.05, 'rib pitch as built'), height=(.97, 1.03, 'box height over the model'), slope=(.95, 1.05, 'lift curve slope'), body=(.5, 1.5, 'fuselage and float pitching moment'), mass=(.85, 1.15, 'wing mass, as in ASM'), EI=(.87, 1.05, 'wing stiffness; 0.87 matches the N219 tunnel wing'),
              gj=(.70, 1.0, 'wing torsion; 0.80 matches the published engine mode'), area=(7., 9., 'aileron kg/m2'), cg=(.38, .46, 'aileron CG, share of chord'), bal=(.95, 1.0, 'mass balance achieved'), gs=(.005, .02, 'structural damping'), mount=(.4, .8, 'engine mount stiffness'), stress=(.93, 1.07, 'fatigue stress'), cgz=(2.65, 2.95, 'CG height over the keel, m'), cgx=(-.154, .154, 'CG travel, m'), perm=(.95, 1., 'share of a flooded bay the sea can fill'))
lhs = lambda keys, n: {k: RANGES[k][0]+(rng.permutation(n)+rng.random(n))/n*(RANGES[k][1]-RANGES[k][0]) for k in keys}


def bend(v):
    """Up-bending curve of the critical gust with one or more assumptions changed."""
    p = dict(NOM, wing_mass=v.get('mass', 1.), x_cg=.32); L = Loads(p, C['A2 payload, no fuel']); keep = Loads.cache; old = ac.E_AL
    if 'EI' in v: L.k = L.k*v['EI']
    L.kb *= v.get('body', 1.)
    top = A['bending']['imax'][0]; V, h = top[3]*KT, top[4]; s = v.get('slope', 1.); L.A = L.A*s; S1 = L.loads(L.trim(V, h, 1.)['F']); D = DynGust(L, V, h); y = D.run(12.5*PUB['S']/PUB['b'], 50)[1].max(0); i = [3*k+1 for k, q in enumerate(L.names) if q[0] == 'WR']; return (S1+y)[i]


def aileron(a):
    v, n = a; ct.MASS.update(aileron=v['area'], cg=v['cg']); p = dict(NOM, k_mount=v['mount']); W = 999.
    for cn, h in (('A4 MTOW, full fuel', 6096.), ('A4 MTOW, full fuel', 3658.)):
        for fq in (.15, 3.25): r = ct.Free(p, C[cn], h, gj=v['gj'], gs=v['gs'], ctl={x: (fq, v['bal']) for x in ('aileronR', 'aileronL')}).first(lo=100., hi=min(W, 220.), tol=1.); W = min(W, r[0] or 999.)
    return W


if __name__ == '__main__':
    out = dict(ranges={k: dict(low=v[0], high=v[1], why=v[2]) for k, v in RANGES.items()}); ct.lattice(); [ct.Qtab(m) for m in {round(min(.80, 163.*np.sqrt(1.225/atmos(h)[0])/atmos(h)[1]), 2) for h in (3658., 6096.)}]
    # wing margin: linear response surface from one-at-a-time runs
    y = np.array(A['y']); base = bend({}); J = [(k, x) for k in ('slope', 'body', 'mass', 'EI') for x in RANGES[k][:2]]
    with Pool(2) as P: R = P.map(bend, [{k: x} for k, x in J])
    out['load_sensitivity'] = {f'{k} {x}': float(r[0]/base[0]-1) for (k, x), r in zip(J, R)}; print(out['load_sensitivity'], flush=True); n = 3000; v = lhs(('allowable', 'fixity', 'twist', 'rib', 'height', 'slope', 'body', 'mass', 'EI'), n); f = np.ones((n, len(y)))
    for k in ('slope', 'body', 'mass', 'EI'):
        a, b = [R[J.index((k, x))]/base-1 for x in RANGES[k][:2]]; lo, hi = RANGES[k][:2]; u = v[k][:, None]; f += np.where(u < 1, a*(1-u)/max(1-lo, 1e-9), b*(u-1)/max(hi-1, 1e-9))
    ms = np.array(json.load(open('results/strength.json'))['margins']['compression']); s = slice(0, 15); import sys; sys.path.insert(0, 'scripts'); PL = __import__('33_panel_layout'); m = np.empty((n, 15))
    for i in range(n): a = PL.allow(v['fixity'][i], rib=PL.RIB*v['rib'][i], scatter=v['twist'][i])[0]*v['allowable'][i]*v['height'][i]; m[i] = PL.with_shear(a/f[i, :15])
    m = m.min(1); q = lambda z: [float(t) for t in np.percentile(z, (5, 50, 95))]
    out['wing margin'] = dict(nominal=float(ms[s].min()), p5_50_95=q(m), worst=float(m.min()), share_failing=float((m < 0).mean()), n=n, rank={k: float(np.corrcoef(np.argsort(np.argsort(v[k])), np.argsort(np.argsort(m)))[0, 1]) for k in v}); print('margin', out['wing margin'], flush=True)
    if 'wing' in sys.argv: old = json.load(open('results/uncertainty.json')); old.update(ranges=out['ranges'], load_sensitivity=out['load_sensitivity']); old['wing margin'] = out['wing margin']; json.dump(old, open('results/uncertainty.json', 'w'), indent=1); sys.exit()
    # safe life
    F = json.load(open('results/fatigue.json')); X = np.array([.9, 1., 1.1]); Y = np.log([F['sens']['stress x 0.9'], F['worst']['safe_life_h'], F['sens']['stress x 1.1']]); u = lhs(('stress',), n)['stress']*v['slope']; L_ = np.exp(np.interp(u, X, Y)); out['safe life'] = dict(nominal=F['worst']['safe_life_h'], p5_50_95=q(L_)); print('life', out['safe life'], flush=True)
    # flooded stability, worst of 45 pairs
    fl = Floats(nx=60, ny=8, nz=12); n = 80; v = lhs(('cgz', 'cgx', 'perm'), n); foam = np.r_[np.zeros(8), .3, .7]; arm = []
    for i in range(n):
        w = 9.
        for pr in itertools.combinations(range(10), 2):
            r = verdict(fl.curve(PUB['mtow'], (-STEP+v['cgx'][i], v['cgz'][i]), pr, 10, foam=1-(1-foam)*v['perm'][i], heel=np.radians(np.arange(0, 17, 2.)))); w = min(w, r['max_arm'] if r['floats'] else -1.)
        arm.append(w)
    arm = np.array(arm); out['flooded arm'] = dict(p5_50_95=q(arm), worst=float(arm.min()), share_failing=float((arm < 0).mean()), n=n); print('arm', out['flooded arm'], flush=True)
    # aileron flutter
    n = 80; v = lhs(('gj', 'area', 'cg', 'bal', 'gs', 'mount'), n)
    with Pool(2) as P: W = np.array(P.map(aileron, [({k: float(v[k][i]) for k in v}, 0) for i in range(n)], 1))
    V12 = 1.2*A['speeds']['VD']*KT; W = np.minimum(W, 220.); out['aileron flutter'] = dict(required=V12, p5_50_95=q(W), worst=float(W.min()), share_failing=float((W < V12).mean()), n=n, samples={k: v[k].tolist() for k in v}, V=W.tolist(), rank={k: float(np.corrcoef(np.argsort(np.argsort(v[k])), np.argsort(np.argsort(W)))[0, 1]) for k in v}); print('flutter', {k: x for k, x in out['aileron flutter'].items() if k not in ('samples', 'V')}, flush=True)
    json.dump(out, open('results/uncertainty.json', 'w'), indent=1)
