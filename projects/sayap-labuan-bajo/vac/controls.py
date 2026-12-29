"""Free aircraft with hinged ailerons, elevator and rudder, propellers and outboard-only wing softening. Flutter by Nyquist count."""
import numpy as np
from .aircraft import *
from .aero import *
from .flutter import ModalModel
from .propeller import modal as prop
from .loads import atmos, KT
NC = dict(win=8, htp=6, vtp=6)                                                        # box edges fall on the hinge lines
# hinge line and span are assumed; area mass, CG and gyration radius of the bare surface aft of the hinge are typical light-alloy values
SURF = dict(aileronR=('wingR', .62, .95, .75), aileronL=('wingL', .62, .95, .75), elevator=('htp', 0., 1., 2/3), rudder=('vtp', 0., 1., 2/3))
MASS = dict(area=6.0, aileron=8.0, cg=.42, gyr=.50, balance_arm=.30)                                # kg/m2 for tail surfaces and ailerons (heavier by design: it raises the flutter speed); fractions of control chord
b = MAC/2; _q = {}


def lattice(): _q['g'] = _q.get('g') or panels(NOM, NC); return _q['g']
def Qtab(Ma): Ma = round(Ma, 2); _q[Ma] = _q[Ma] if Ma in _q else aics(lattice(), Ma, k=K_FL, b=b); return _q[Ma]


def rows(g, name):
    """Panel columns for unit rotation, trailing edge down (rudder: towards -y): incidence, plunge at the wash point, displacement at the load point; and strip data."""
    sf, a, z, xh = SURF[name]; on = np.char.startswith(g['surf'], sf); n = NC[sf[:3]]; j = np.zeros(g['n'], int); j[on] = np.arange(on.sum()) % n; e = np.abs(g['eta']); on &= (e > a) & (e < z) & ((j+.5)/n > xh); c = g['l']*n
    dist = lambda f: (((j+f)/n)-xh)*c
    d1 = np.where(on, 1., 0.); d2 = np.where(on, dist(.75), 0.); w = np.where(on, -dist(.25), 0.); first = on & (j == round(xh*n)); return d1, d2, w, [(i, c[i]*(1-xh), g['A'][i]/g['l'][i], dist(.25)[i]) for i in np.where(first)[0]]


class Free:
    def __init__(s, p, case, h, gj=.80, ei=.87, gj_out=1., n=60, gs=.01, ctl=None, props=True, hm=1., Vmach=None):
        """ctl: {surface: (hinge frequency Hz, balance 0..1)}. Surfaces not named are locked. hm scales the air load due to surface rotation."""
        F, node, I = build(p, case); w = {i for k in ('wingR', 'wingL') for i in node[k]}; ye = p['y_eng']; new = []
        for i, j, EA, a, c, G, up in F.el:
            if i in w and j in w: a, c, G = a*ei, c*ei, G*gj*(gj_out if min(abs(F.xyz[i][1]), abs(F.xyz[j][1])) > ye-1e-6 else 1.)
            new.append((i, j, EA, a, c, G, up))
        F.el = new; f, P = F.modes(n); K, M = F.assemble(); s.rho, s.a = atmos(h); s.sig = np.sqrt(1.225/s.rho); s.f = f.copy(); s.f[:6] = .3; g = lattice(); s.Ma = min(.80, (Vmach or 163.)*s.sig/s.a); Qt = Qtab(s.Ma)
        D1, D2, Fz = spline(g, F, node); d1, d2, fz = D1@P, D2@P, Fz@P; mm = P.T@M@P; kd = np.diag(mm)*(2*np.pi*s.f)**2; ctl = ctl or {}; s.names = list(ctl); m = len(ctl); Mt = np.zeros((n+m, n+m)); Mt[:n, :n] = mm; kk = np.r_[kd, np.zeros(m)]; s.info = {}
        for q, (nm, (fb, bal)) in enumerate(ctl.items()):
            c1, c2, cw, strips = rows(g, nm); d1, d2, fz = np.c_[d1, c1*hm], np.c_[d2, c2*hm], np.c_[fz, cw]; S0 = I0 = mt = 0; r = np.zeros(n)
            for i, cc, dy, xl in strips:
                ms = MASS['aileron' if nm.startswith('aileron') else 'area']*cc*dy; S = ms*MASS['cg']*cc; J = ms*(MASS['gyr']*cc)**2; S0 += S; mt += ms; mb = bal*S/(MASS['balance_arm']*cc); J += mb*(MASS['balance_arm']*cc)**2; S *= 1-bal; I0 += J
                wp = -d1[i, :n]; wh = fz[i, :n]-xl*wp; r -= S*wh+J*wp                                # hinge displacement and slope of the structure under the surface
            Mt[n+q, :n] = Mt[:n, n+q] = r; Mt[n+q, n+q] = I0; kk[n+q] = I0*(2*np.pi*max(fb, .15))**2; s.info[nm] = dict(mass=mt, S0=S0, I=I0, k=kk[n+q])
        G = np.array([fz.T@(g['A'][:, None]*(q@(d1+1j*x/b*d2))) for q, x in zip(Qt, K_FL)]); s.m = ModalModel(Mt, np.diag(kk), gs/2, b, K_FL, G, s.rho); s.K0, s.D0 = s.m.K, s.m.D; s.phi = [np.c_[P.reshape(-1, 6, n)[node['eng'+x][0]], np.zeros((6, m))] for x in 'RL'] if props else []; s.P, s.node, s.F = P, node, F
    def at(s, Ve):
        V = Ve*s.sig; D, K = s.D0.copy(), s.K0.copy()
        for ph in s.phi: d, k = prop(V, ph, s.rho); D += d; K += k
        s.m.D, s.m.K, s.m.Kn = D, K, s.K0; return V
    def count(s, Ve): return s.m.unstable(s.at(Ve))
    def first(s, lo=30., hi=200., step=10., tol=1.):
        """Lowest unstable EAS from lo upwards; None if clear to hi."""
        V = lo
        while V <= hi+1e-9:
            if sum(s.count(V)) > 0:
                if V == lo: return lo, 'at start'
                a, c = V-step, V
                while c-a > tol: q = (a+c)/2; a, c = (a, q) if sum(s.count(q)) > 0 else (q, c)
                return c, 'divergence' if s.count(c)[1] else 'flutter'
            V += step
        return None, None
    def shape(s, Ve):
        """Frequency and main participants of the unstable root just above Ve."""
        V = s.at(Ve); best = None
        for f0 in np.r_[s.f[6:30], [2., 4., 7., 12., 18., 24.]]:
            p = 2j*np.pi*f0
            for _ in range(80):
                w, X = np.linalg.eig(s.m.state(V, max(p.imag*b/V, 1e-3))); j = abs(w-p).argmin(); q = w[j]
                if abs(q-p) < 1e-7*abs(p): break
                p = .5*p+.5*q
            if p.real > 0 and p.imag > 1 and (best is None or p.real > best[0].real): best = (p, X[:len(s.K0), j])
        if best is None: return None
        x = abs(best[1])*np.sqrt(np.diag(s.m.M)); x /= x.max(); lab = [f'{f:.1f} Hz mode' for f in s.f]+s.names; lab[:6] = ['rigid']*6; return float(best[0].imag/2/np.pi), [(lab[i], round(float(x[i]), 2)) for i in np.argsort(-x)[:4]]
