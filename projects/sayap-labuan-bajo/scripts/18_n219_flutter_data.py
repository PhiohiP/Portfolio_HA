"""Phase 6a: the half wing against published N219 data: tunnel flutter with root springs, vibration tests, full-scale Nastran table."""
import json, numpy as np
from vac import aircraft as ac; from vac.halfwing import *
ac.use_phase4_sizing('data/m_env_base.npz', fatigue=False); out = {}; p0 = dict(NOM)
# 1:6 tunnel model (IOP Conf. Ser. 1005 012040; Warta Ardhia 42(4)): speeds as V/(b w_bending)
T = {'moderate': (8.62/3.19, 40.5, 40.8, 3.19), 'soft': (6.20/3.23, 24.0, 25.7, 3.23)}; bm = B/6
out['tunnel'] = []
for nm, (ratio, vt, vf, fb) in T.items():
    for fu in (0., 1600.):
        for ea in (.34, .38, .42):
            p = dict(p0, ea=ea, wing_cg=ea+.05); k = spring_for(p, ratio, fuel=fu); m, f, kd = model(p, k_root=k, fuel=fu); r = first_instability(m); fl = first_instability(m, what='flutter')
            i = lambda v: v/(B*2*np.pi*f[0]); out['tunnel'].append(dict(spring=nm, fuel=fu, ea=ea, k=k, f=f[:5].tolist(), first=r, flutter=fl and fl[0], index=r and i(r[0]), index_flutter=fl and i(fl[0]), tunnel=vt/(bm*2*np.pi*fb), tunnel_fem=vf/(bm*2*np.pi*fb))); z = out['tunnel'][-1]; print(nm, 'fuel', fu, 'ea', ea, np.round(f[:4], 2), r, 'index %.1f flutter %s | tunnel %.1f' % (z['index'], z['index_flutter'] and round(z['index_flutter'], 1), z['tunnel']), flush=True)
# full-scale Nastran frequencies, Sari et al. 2021: 4.43 bending, 7.98 engine, 14.9 torsion
def lowest(kind, f, k): z = [a for a, b in zip(f, k) if b == kind]; return z[0] if z else np.nan
out['full'] = []
for nm, gj, km, ei in (('nominal', 1., 1., 1.), ('torsion as tunnel ratio', .80, .60, .87), ('torsion lowered to 14.9 Hz', None, .60, .87)):
    if gj is None:
        lo, hi = .05, .8
        for _ in range(25): gj = (lo+hi)/2; f, k, *_ = modes(p0, engine=True, gj=gj, ei=ei, n=12); lo, hi = (gj, hi) if lowest('T', f, k) < 14.875 else (lo, gj)
    for fu in (0., 400., 1600.):
        q = dict(p0, k_mount=km); f, k, *_ = modes(q, engine=True, gj=gj, ei=ei, fuel=fu, n=12); row = dict(case=nm, gj=gj, fuel=fu, f=np.round(f[:9], 2).tolist(), kind=k[:9])
        for lab, rho, Ma in (('sea level M0.1', 1.225, .1), ('sea level M0.3', 1.225, .3), ('10000 ft M0.3', .9046, .3), ('-58000 ft M0.41', 1.225*4.17, .41)):
            m, *_ = model(q, rho=rho, Ma=Ma, engine=True, gj=gj, ei=ei, fuel=fu, n=10); r = first_instability(m, lo=30. if rho > 2 else 60.); row[lab] = r
        out['full'].append(row); print(row, flush=True)
json.dump(out, open('results/n219_flutter_data.json', 'w'), indent=1, default=float)
