import json, numpy as np
from vac.flutter import ModalModel, crossing, strip_gaf
d = np.load('data/dc3_modal.npz'); M, K, b, kf = d['M'], d['K'], d['c_ref']/2, d['k_fine']
same = [list(kf).index(k) for k in d['k_lk']]
err = max(np.abs(d['Q_M050'][i]-d['Q_lk'][j]).max()/np.abs(d['Q_lk'][j]).max() for j,i in enumerate(same))
print('AIC recomputation vs Loads Kernel, max rel diff: %.1e' % err)
a0 = 340.294; V = np.arange(20, 300.1, 1.0); res = {}
def run(name, zeta, k, Q, rho=1.225, f0=9.885):
    m = ModalModel(M, K, zeta, b, k, Q, rho); p = m.pk_branch(f0, V); g = 2*p.real/np.abs(p)
    vc = crossing(V, g); w = np.interp(vc, V, p.imag) if vc else None
    vn, fn = m.neutral_point(vc, w) if vc else (None, None)
    r = dict(V_pk=vc, V_neutral=vn, f_neutral=fn, V_g03=crossing(V, g, .03), V_g04=crossing(V, g, .04))
    res[name] = r; res[name+'_curve'] = dict(f=(p.imag/2/np.pi).tolist(), g=g.tolist())
    print(f'{name:34s}', {q: None if x is None else round(float(x),2) for q,x in r.items()}); return r
run('LK AIC M0.5, zeta 0', 0.0, d['k_lk'], d['Q_lk'])
run('LK AIC M0.5, zeta 0.015', .015, d['k_lk'], d['Q_lk'])
run('LK AIC M0.5, zeta 0.02', .02, d['k_lk'], d['Q_lk'])
for z in (0., .015, .02): run(f'fine AIC M0.5, zeta {z}', z, kf, d['Q_M050'])
for z in (0., .015, .02):
    run(f'M0.2, zeta {z}', z, kf, d['Q_M020']); run(f'M0.6, zeta {z}', z, kf, d['Q_M060'])
# matched point: interpolate Q in Mach until M = V/a
Ms = np.array([.2,.5,.6]); Qs = np.array([d['Q_M020'],d['Q_M050'],d['Q_M060']])
def Qm(Ma):   # quadratic in beta-like variable
    c = np.array([np.prod([(Ma-Ms[j])/(Ms[i]-Ms[j]) for j in range(3) if j!=i]) for i in range(3)]); return np.tensordot(c, Qs, 1)
for z in (0., .015, .02):
    Ma = .5
    for _ in range(25):
        m = ModalModel(M, K, z, b, kf, Qm(Ma)); p = m.pk_branch(9.885, V); vc = crossing(V, p.real)
        vn, fn = m.neutral_point(vc, np.interp(vc, V, p.imag)); new = vn/a0
        if abs(new-Ma) < 1e-7: break
        Ma = new
    run(f'matched, zeta {z}', z, kf, Qm(Ma)); res[f'matched, zeta {z}']['Mach'] = Ma; print('   Mach', round(Ma,4))
# independent aerodynamics: Theodorsen strips
S = [dict(b=x,dy=y,z=q,th=t) for x,y,q,t in zip(d['s_b'],d['s_dy'],d['s_z'],d['s_th'])]
for r in (1.0, .8):
    Q = np.array([strip_gaf(S, k, b, r) for k in kf])
    for z in (0., .02): run(f'Theodorsen strips x{r}, zeta {z}', z, kf, Q)
# is the in-plane mode real? its aerodynamic coupling, compared with the torsion mode
wn = np.sqrt(np.diag(K)/np.diag(M))/2/np.pi; i5, i9 = 7, 11
Q5 = np.array(d['Q_M050'])[6]
res['inplane'] = dict(f=wn[i5], Q_diag=float(abs(Q5[i5,i5])/M[i5,i5]), Q_diag_torsion=float(abs(Q5[i9,i9])/M[i9,i9]))
print(wn[[5,6,7,8,9,10,11]], res['inplane'])
for z in (0.,.02):
    m = ModalModel(M, K, z, b, d['k_lk'], d['Q_lk']); p = m.pk_branch(7.208, V); g=2*p.real/abs(p); print('in-plane g range zeta',z, g.min(), g.max(), crossing(V,g)); res[f'inplane_g_{z}']=[g.min(),g.max()]
res['V']=V.tolist(); json.dump(res, open('results/flutter.json','w'), indent=1, default=float)
