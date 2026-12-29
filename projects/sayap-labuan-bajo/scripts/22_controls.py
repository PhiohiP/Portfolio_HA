"""Phase 6b: the 14.9 Hz question, then flutter with free or sprung ailerons, elevator and rudder. About 15 minutes on two cores."""
import json, sys, numpy as np
from multiprocessing import Pool
from vac import aircraft as ac; ac.use_phase4_sizing()
from vac.controls import *; from vac import halfwing as hw
C = cases(NOM); P0 = dict(NOM, k_mount=.60); VD = json.load(open('results/loads.json'))['speeds']['VD']*KT; V12 = 1.2*VD; ST = [(c, h) for c in ('A1 light, no fuel', 'A4 MTOW, full fuel') for h in (0., 3658., 6096.)]
def torsion(gj, out):
    f, k, P, F, node, I = hw.modes(P0, engine=True, gj=gj, ei=.87, n=12) if out == 1 else half_out(gj, out); w = node['wingR']; c = chord(np.array([F.xyz[j][1] for j in w]))
    r = [abs(P[:, i].reshape(-1, 6)[w, 4]*c*.5).max()/abs(P[:, i].reshape(-1, 6)[w, 2]).max() for i in range(12)]; j = [i for i in range(2, 12) if r[i] > 1]; return float(f[1]), float(f[j[0]]) if j else None, f
def half_out(gj, out):
    old = hw.build
    def bld(p, case, **k):
        F, n, I = old(p, case, **k); s = set(n['wingR']); F.el = [(i, j, EA, a, h, G*(out if i in s and j in s and min(abs(F.xyz[i][1]), abs(F.xyz[j][1])) > p['y_eng']-1e-6 else 1), u) for i, j, EA, a, h, G, u in F.el]; return F, n, I
    hw.build = bld
    try: return hw.modes(P0, engine=True, gj=gj, ei=.87, n=12)
    finally: hw.build = old
def worst(a):
    tag, kw, hi = a; best = (999., None, None, None)
    for c, h in ST:
        m = Free(P0, C[c], h, **kw); v, kind = m.first(hi=min(hi, best[0]) if best[0] < 900 else hi)
        if v is not None and v < best[0]: best = (v, kind, c, h)
    if best[0] < 900 and kw.get('ctl'): sh = Free(P0, C[best[2]], best[3], **kw).shape(best[0]+3)
    else: sh = None
    return tag, best, sh
FQ, BA = (.15, 3.25, 8., 16.), (0., .5, .75, .9, 1.); GRP = dict(aileron=('aileronR', 'aileronL'), elevator=('elevator',), rudder=('rudder',))
if __name__ == '__main__':
    out = dict(VD=VD, V12=V12); lo, hi = .02, 1.; ac.use_phase4_sizing('data/m_env_base.npz', fatigue=False)      # N219 comparison: box as sized for strength
    for _ in range(25): x = (lo+hi)/2; t = torsion(.8, x)[1]; lo, hi = (x, hi) if (t or 99) < 14.875 else (lo, x)
    e, t, f = torsion(.8, x); out['outboard'] = dict(factor=x, engine=e, torsion=t, f=f.tolist()); print('outboard GJ factor for 14.9 Hz', x, 'engine', e, np.round(f, 2), flush=True)
    ac.use_phase4_sizing()
    jobs = [('outboard soft, locked', dict(gj_out=x), 300.)]+[((g, fq, ba), dict(ctl={s: (fq, ba) for s in GRP[g]}), 200.) for g in GRP for fq in (FQ if g == 'aileron' else FQ[:2]) for ba in BA]
    jobs += [(('all', fq, ba), dict(ctl={s: (fq, ba) for s in SURF}), 200.) for fq, ba in ((.15, 1.), (3.25, 1.), (.15, .75), (3.25, .75), (12., 0.), (24., 0.))]
    jobs += [(('hm06', g, ba), dict(ctl={s: (.15, ba) for s in GRP[g]}, hm=.6), 200.) for g in ('aileron',) for ba in (.75, 1.)]
    with Pool(2) as P: R = [(print(r[0], round(r[1][0]), r[1][1:], r[2], flush=True), r)[1] for r in P.imap(worst, jobs)]
    out['runs'] = [dict(tag=t, V=b[0], kind=b[1], case=b[2], h=b[3], shape=s) for t, b, s in R]; json.dump(out, open('results/controls.json', 'w'), indent=1, default=float)
