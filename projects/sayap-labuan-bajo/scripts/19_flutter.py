"""Phase 6b: free-aircraft flutter, divergence and whirl flutter to 1.2 VD (23.629). About 6 minutes."""
import json, numpy as np
from vac import aircraft as ac; from vac.aircraft import *; from vac.aero import *; from vac.flutter import ModalModel, crossing
from vac.propeller import modal as prop
from vac.loads import atmos, KT; from vac import halfwing as hw
ac.use_phase4_sizing(); R = json.load(open('results/loads.json')); VD = R['speeds']['VD']*KT; V12 = 1.2*VD; b = MAC/2; g = panels(NOM); C = cases(NOM); QC = {}; out = dict(VD=VD, V12=V12)
def Q(Ma): Ma = round(Ma, 2); QC[Ma] = QC.get(Ma) if Ma in QC else aics(g, Ma, k=K_FL, b=b); return QC[Ma]
class Full:
    """Free aircraft with propellers. Rigid modes sit on 0.3 Hz springs so that the Nyquist count starts from a definite stiffness."""
    def __init__(s, p, case, h, gj=1., ei=1., n=60, gs=.01, props=True):
        F, node, I = build(p, case); w = {i for k in ('wingR', 'wingL') for i in node[k]}; F.el = [(i, j, EA, a*(ei if i in w and j in w else 1), c*(ei if i in w and j in w else 1), GJ*(gj if i in w and j in w else 1), up) for i, j, EA, a, c, GJ, up in F.el]
        f, P = F.modes(n); K, M = F.assemble(); s.f = f.copy(); s.f[:6] = .3; mm = P.T@M@P; s.rho, s.a = atmos(h); D1, D2, Fz = spline(g, F, node); Ma = min(.80, V12*np.sqrt(1.225/s.rho)/s.a); G = gafs(g, Q(Ma), D1, D2, Fz, P, b, K_FL); s.Ma = Ma
        s.m = ModalModel(mm, np.diag(np.diag(mm)*(2*np.pi*s.f)**2), gs/2, b, K_FL, G, s.rho); s.K0, s.D0 = s.m.K, s.m.D; s.phi = [P.reshape(-1, 6, n)[node['eng'+x][0]] for x in 'RL']; s.props = props; s.sig = np.sqrt(1.225/s.rho); s.P, s.node = P, node
    def at(s, Ve, rpm=None):
        V = Ve*s.sig; D, K = s.D0.copy(), s.K0.copy()
        if s.props:
            for ph in s.phi: d, k = prop(V, ph, s.rho, rpm=rpm); D += d; K += k
        s.m.D, s.m.K = D, K; s.m.Kn = s.K0; return V
    def count(s, Ve, rpm=None): V = s.at(Ve, rpm); return s.m.unstable(V)
    def first(s, lo=70., hi=460., step=20., tol=1., rpm=None):
        """Lowest speed where one more root becomes unstable than at lo - step. The base root is the slow lateral motion on the artificial springs."""
        base = s.count(lo-step, rpm); V = lo; bad = lambda u: sum(u) > sum(base)
        while V <= hi:
            u = s.count(V, rpm)
            if bad(u):
                a, c = V-step, V
                while c-a > tol: q = (a+c)/2; a, c = (a, q) if bad(s.count(q, rpm)) else (q, c)
                return c, 'divergence' if s.count(c, rpm)[1] != s.count(a, rpm)[1] else 'flutter', sum(base)
            V += step
        return None, None, sum(base)
    def slow_root(s, Ve):
        V = s.at(Ve); w = np.linalg.eigvals(s.m.state(V, .01)); w = w[w.real > 1e-6]; return [(float(x.real), float(abs(x.imag)/2/np.pi)) for x in w if x.imag >= 0]
    def vg(s, V, modes=range(6, 16)):
        out = {i: [] for i in modes}; p = {i: 2j*np.pi*s.f[i] for i in modes}
        for i in modes:
            po = p[i]; vo = None
            for Ve in V:
                Vt = s.at(Ve); k = max(po.imag*b/Vt, 1e-3)
                for _ in range(60):
                    w, X = np.linalg.eig(s.m.state(Vt, k)); X = X/np.linalg.norm(X, axis=0); sc = np.exp(-abs(w-po)/(.15*abs(po)))*(1 if vo is None else abs(vo.conj()@X)**2); j = int(sc.argmax()); kn = max(w[j].imag*b/Vt, 1e-3)
                    if abs(kn-k) < 1e-8: break
                    k += .8*(kn-k)
                po, vo = w[j], X[:, j]; out[i].append((abs(po.imag)/2/np.pi, 2*po.real/abs(po)))
        return out
def one(a): p, cn, h, k = a; return Full(p, C[cn], h, **k).first(), cn, h
if __name__ == '__main__':
    p0 = dict(NOM, k_mount=.60); kw = dict(gj=.80, ei=.87); req = V12; H = (0., 3658., 6096.)
    from multiprocessing import Pool
    PO = Pool(2)
    def worst(p, **k):
        z = PO.map(one, [(p, cn, h, k) for cn in C for h in H], 1); z = [((r[0] or 999.), r[1], cn, h, r[2]) for r, cn, h in z]; return min(z, key=lambda q: q[0])
    print('slow root, no flutter involved', Full(p0, C['A1 light, no fuel'], 0., **kw).slow_root(100.))
    fin = p0; out['tail'] = []
    for kt in (.4, 1., 2.):
        for kf in (.4, 1., 2.): r = worst(dict(p0, k_tail=kt, k_fus=kf), **kw); out['tail'].append(dict(k_tail=kt, k_fus=kf, V=r[0], case=r[2], h=r[3])); print('tail', kt, 'fuselage', kf, 'lowest V %.0f' % r[0], r[1:4], flush=True)
    out['full'] = []
    for vn, gj, ei in (('matched to N219 frequencies', .80, .87), ('as sized', 1., 1.)):
        for cn, c in C.items():
            for h in H: m = Full(p0, c, h, gj=gj, ei=ei); r = m.first(); out['full'].append(dict(variant=vn, case=cn, h=h, V=r[0], kind=r[1], Ma=m.Ma)); print(vn, '|', cn, h, r, flush=True)
    out['gj'] = []
    for gj in (1., .8, .65, .55, .5, .45, .4, .3):
        a, d = worst(p0, gj=gj, ei=.87, gs=.01), worst(p0, gj=gj, ei=.87, gs=.03); out['gj'].append(dict(gj=gj, V=a[0], case=a[2], h=a[3], V_g3=d[0])); print('GJ', gj, a[:4], 'with 3% damping', d[0], flush=True)
    for nm in (34, 45, 60, 80): r = Full(p0, C['A4 MTOW, full fuel'], 3658., n=nm, **kw).first(); print('modes', nm, r); out[f'modes {nm}'] = r[0]
    out['vg'] = {}
    for tag, q in (('80% torsion', .80), ('60% torsion', .60)): m = Full(p0, C['A4 MTOW, full fuel'], 3658., gj=q, ei=.87); V = np.arange(50, 262, 6.); out['vg'][tag] = dict(V=V.tolist(), f=m.f[6:17].tolist(), modes={str(k): v for k, v in m.vg(V, range(6, 17)).items()})
    out['whirl'] = []
    for km in (.6, .3, .15, .08, .05, .035, .025, .018):
        p = dict(fin, k_mount=km); row = dict(k=km)
        for rpm in (1600., 2000., 2200.): m = Full(p, C['A3 MTOW, payload'], 0., **kw); r = m.first(hi=330., rpm=rpm); row[str(int(rpm))] = r[0]
        r = Full(p, C['A3 MTOW, payload'], 0., props=False, **kw).first(hi=330.); row['none'] = r[0]; q = m.P.reshape(-1, 6, 60)[m.node['engR'][0]]; w = m.P.reshape(-1, 6, 60)[m.node['wingR']]; e = [i for i in range(6, 60) if max(abs(q[2, i]), abs(q[1, i])) > .8*abs(w[:, :3, i]).max()]; row['f_engine'] = float(m.f[e[0]]) if e else None; out['whirl'].append(row); print(row, flush=True)
    json.dump(out, open('results/full_flutter.json', 'w'), indent=1, default=float)
