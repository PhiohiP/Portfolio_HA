"""Phase 3: nominal model, checks, comparison with published N219 data, and uncertainty study."""
import json, numpy as np
from scipy.stats import qmc, spearmanr
from vac.aircraft import *; from vac.aero import *; from vac.flutter import ModalModel, crossing; from vac.vlm import cp_matrix; from vac.part23 import parameters, N219_CLASS
p = NOM; C = cases(p); g = panels(p); b = MAC/2; out = {'cases': C}
# ---- static aerodynamics: two lattices
def static(Q, xcg):
    aa = g['N'][:, 2].copy(); aa[g['surf'] == 'vtp'] = 0; f = g['A']*(Q@aa)*g['N'][:, 2]; w = np.char.startswith(g['surf'], 'wing'); de = np.where((np.char.startswith(g['surf'], 'htp')) & (g['offset_j'][:, 0] > np.interp(np.abs(g['offset_j'][:, 1]), [0, 3.75], [g['offset_j'][np.char.startswith(g['surf'], 'htp'), 0].min()+1.05, g['offset_j'][np.char.startswith(g['surf'], 'htp'), 0].min()+.85])), 1., 0.)
    fe = g['A']*(Q@de)*g['N'][:, 2]; x = g['offset_l'][:, 0]
    return dict(CLa=f.sum()/PUB['S'], CLa_wing=f[w].sum()/PUB['S'], x_np=(f*x).sum()/f.sum(), CLde=fe.sum()/PUB['S'])
F, node, I = build(p, C['A3 MTOW, payload']); Ma = .3; beta = np.sqrt(1-Ma**2); Q1 = aics(g, Ma, [0.])[0].real; Q2 = cp_matrix(g['offset_P1'], g['offset_P3'], g['offset_j'], g['N'], g['l'], beta); s1 = static(Q1, 0); s2 = static(Q2, 0) if static(Q2, 0)['CLa'] > 0 else static(-Q2, 0)
# slender-body estimate for fuselage and floats: dCm/dalpha = 2 k V / (S c)
Vf = .75*2.0*1.9*(PUB['length']-1); dnp = 2*.9*(Vf+2*PUB['float_vol'])/(PUB['S']*MAC)/s1['CLa']
xc4 = I['xcg']-(p['x_cg']-.25)*MAC; np_ = lambda s: .25+(s['x_np']-xc4)/MAC
out['static'] = dict(panelaero=s1, own=s2, np_panelaero=np_(s1), np_own=np_(s2), sm_lattice=np_(s1)-p['x_cg'], body_shift=-dnp, sm=np_(s1)-dnp-p['x_cg']); print({k: (v if not isinstance(v, dict) else {a: round(float(c), 3) for a, c in v.items()}) for k, v in out['static'].items()})
# ---- modes, closure
out['modes'] = {}
for nm, c in C.items():
    F, node, I = build(p, c); f, P = F.modes(30); K, M = F.assemble(); R = F.rigid(np.zeros(3)); m = R.T@M@R; cg = m[1, 5]/m[0, 0]
    Rc = F.rigid(np.array([cg, 0, m[0, 4]/m[0, 0]])); J = np.diag(Rc.T@M@Rc)[3:]
    lab = []
    for i in range(6, 20):
        q = P[:, i].reshape(-1, 6); w = q[node['wingR']][:, :]; wl = q[node['wingL']]; a = dict(bend=abs(w[:, 2]).max(), inpl=abs(w[:, 0]).max(), twist=abs(w[:, 4]).max()*.9, htp=max(abs(q[node['htpR']][:, 2]).max(), 0), fin=abs(q[node['vtp']][:, 1]).max(), eng=abs(q[node['engR']][:, 2]).max())
        lab.append((round(float(f[i]), 2), max(a, key=a.get), 'sym' if w[-1, 2]*wl[-1, 2]+w[-1, 0]*wl[-1, 0]*.01 > 0 else 'anti'))
    out['modes'][nm] = dict(f=f[:20].tolist(), label=lab, mass=m[0, 0], cg=cg, inertia=J.tolist()); print(nm, round(m[0, 0]), 'cg err mm', round(1e3*(cg-I['xcg']), 3), 'Ixx Iyy Izz', np.round(J), lab[:8])
S = size_wing(p); out['size'] = {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in S.items()}
# ---- mesh convergence
out['mesh'] = {ne: build(p, C['A1 light, no fuel'], ne=ne)[0].modes(12)[0][6:12].tolist() for ne in (9, 18, 36, 72)}; print('mesh', {k: np.round(v, 3) for k, v in out['mesh'].items()})
# ---- half wing against published N219 wing results
sel = np.char.startswith(g['surf'], 'wing'); fw = {k: (v[sel] if isinstance(v, np.ndarray) else v) for k, v in g.items()}; nn = fw['n'] = len(fw['A'])
for q in 'jlk': fw['set_'+q] = np.arange(6*nn).reshape(nn, 6)
QQ = aics(fw, .3, b=b); r = np.where(fw['surf'] == 'wingR')[0]; l = np.where(fw['surf'] == 'wingL')[0]; mir = np.array([l[np.argmin(((fw['offset_l'][l]*[1, -1, 1]-fw['offset_l'][i])**2).sum(1))] for i in r]); Qs = QQ[:, r][:, :, r]+QQ[:, r][:, :, mir]
hw = {k: (v[r] if isinstance(v, np.ndarray) else v) for k, v in fw.items()}; hw['n'] = len(r); V = np.arange(30, 331, 3.)
def half(p, fu, eng, gj=1.):
    F, node, I = build(p, (0, 0, fu), cantilever=True, engine=eng)
    F.el = [(i, j, EA, a, h, GJ*(gj if EA < 1e9 else 1), up) for i, j, EA, a, h, GJ, up in F.el]; f, P = F.modes(8, fixed=(I['root'],)); X = P.reshape(-1, 6, 8)[node['wingR']]
    kind = ['T' if abs(X[-1, 4, i])*1.0 > max(abs(X[-1, 2, i]), abs(X[-1, 0, i])) else 'B' if abs(X[-1, 2, i]) > abs(X[-1, 0, i]) else 'I' for i in range(8)]
    D1, D2, Fz = spline(hw, F, node); m = ModalModel(np.eye(8), np.diag((2*np.pi*f)**2), 0., b, K_TAB, gafs(hw, Qs, D1, D2, Fz, P, b)); best = None
    for i in range(6):
        pp = m.pk_branch(f[i], V); gg = 2*pp.real/abs(pp); v = crossing(V, gg)
        if v and gg.max() > .005 and (best is None or v < best[0]): best = (float(v), float(f[i]))
    return f, kind, best
f, kind, bst = half(p, 0, False); B = [x for x, k in zip(f, kind) if k == 'B']; T = [x for x, k in zip(f, kind) if k == 'T']; H = [x for x, k in zip(f, kind) if k == 'I']
out['clean'] = dict(f=f.tolist(), kind=kind, r_b2=B[1]/B[0], r_t=T[0]/B[0], r_i=H[0]/B[0]); print('clean wing', np.round(f, 2), kind, out['clean']['r_b2'], out['clean']['r_t'], out['clean']['r_i'], 'GVT ratios', 13.2/3.2, 18.2/3.2, 5.09/3.2)
out['gj'] = []
for eng in (True, False):
    for gj in (1., .5, .3, .2, .12):
        z = [half(p, fu, eng, gj) for fu in (0, 400, 1600)]; vf = min([x[2][0] for x in z if x[2]] or [np.inf]); out['gj'].append(dict(engine=eng, gj=gj, vf=vf if np.isfinite(vf) else None, fT=[x for x, k in zip(z[0][0], z[0][1]) if k == 'T'][:1])); print(out['gj'][-1])
# ---- uncertainty: Latin hypercube
keys = list(ASM); X = qmc.LatinHypercube(len(keys), seed=7).random(300); rows = []
for u in X:
    q = {k: ASM[k][1]+(ASM[k][2]-ASM[k][1])*v for k, v in zip(keys, u)}
    F, node, I = build(q, cases(q)['A3 MTOW, payload']); ff, P = F.modes(18); w = P.reshape(-1, 6, 18); tw = lambda i: abs(w[node['wingR'], 2, i]).max(); i1 = next(i for i in range(6, 18) if abs(w[node['wingR'][-1], 2, i]) > .5*abs(w[:, :3, i]).max() and w[node['wingR'][-1], 2, i]*w[node['wingL'][-1], 2, i] > 0)
    fh, kh, _ = (lambda F, node, I: (*F.modes(6, fixed=(I['root'],)), 0))(*build(q, (0, 0, 0), cantilever=True, engine=False)); Xh = kh.reshape(-1, 6, 6); tors = next((fh[i] for i in range(6) if abs(Xh[-1, 4, i]) > max(abs(Xh[-1, 2, i]), abs(Xh[-1, 0, i]))), np.nan)
    rows.append([*[q[k] for k in keys], ff[i1], fh[0], tors, I['size']['M'][0]/1e3, I['size']['n'], I['size']['wing_mass'], I['size']['box_mass']])
A = np.array(rows, float); names = ['first symmetric bending, free aircraft MTOW [Hz]', 'first bending, clean cantilever [Hz]', 'first torsion, clean cantilever [Hz]', 'root bending moment, limit [kNm]', 'highest limit load factor', 'wing mass [kg]', 'box mass [kg]']; out['uq'] = {}
for j, nm in enumerate(names):
    y = A[:, len(keys)+j]; ok = np.isfinite(y); r = [abs(spearmanr(A[ok, i], y[ok])[0]) for i in range(len(keys))]; o = np.argsort(r)[::-1][:3]
    out['uq'][nm] = dict(p5=np.percentile(y[ok], 5), p50=np.percentile(y[ok], 50), p95=np.percentile(y[ok], 95), drivers=[(keys[i], round(float(r[i]), 2)) for i in o], missing=int((~ok).sum())); print(nm, out['uq'][nm])
np.savetxt('results/uq_samples.csv', A, delimiter=',', header=','.join(keys+names), comments='')
# ---- float checks
need = .5*PUB['mtow']*1.8; out['float'] = dict(needed_kg=need, volume_kg=PUB['float_vol']*1000, excess=PUB['float_vol']*1000/(.5*PUB['mtow'])-1, nw20=parameters(**{**N219_CLASS, 'deadrise_deg': 20})['nw_twin']); print(out['float'])
json.dump(out, open('results/model.json', 'w'), indent=1, default=float)
