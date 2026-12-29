"""Cantilever N219 half wing for comparison with published wind-tunnel, vibration and Nastran data."""
import numpy as np
from scipy import linalg
from .aircraft import *
from .aero import *
from .flutter import ModalModel, crossing
B = MAC/2
_g = {}


def aero(Ma, p=NOM, img=1.):
    """Right-wing lattice with its mirror image (reflection plane at the root). img=0: no wall."""
    key = (round(Ma, 3), img)
    if key not in _g:
        g = panels(p); s = np.char.startswith(g['surf'], 'wing'); f = {k: (v[s] if isinstance(v, np.ndarray) else v) for k, v in g.items()}; n = f['n'] = len(f['A'])
        for q in 'jlk': f['set_'+q] = np.arange(6*n).reshape(n, 6)
        Q = aics(f, Ma, b=B); r = np.where(f['surf'] == 'wingR')[0]; l = np.where(f['surf'] == 'wingL')[0]; mir = np.array([l[np.argmin(((f['offset_l'][l]*[1, -1, 1]-f['offset_l'][i])**2).sum(1))] for i in r])
        h = {k: (v[r] if isinstance(v, np.ndarray) else v) for k, v in f.items()}; h['n'] = len(r); _g[key] = (h, Q[:, r][:, :, r]+img*Q[:, r][:, :, mir])
    return _g[key]


def modes(p, fuel=0., engine=False, k_root=None, gj=1., n=8, ne=18, ei=1., eih=1.):
    """k_root: torsion spring at the root [Nm/rad]; None = clamped. gj, ei scale the wing stiffness only."""
    F, node, I = build(p, (0, 0, fuel), cantilever=True, engine=engine, ne=ne); w = set(node['wingR'])
    F.el = [(i, j, EA, a*(ei if i in w and j in w else 1), h*(eih if i in w and j in w else 1), GJ*(gj if i in w and j in w else 1), up) for i, j, EA, a, h, GJ, up in F.el]
    K, M = F.assemble(); r = I['root']; fix = [6*r+d for d in range(6) if k_root is None or d != 4]
    if k_root is not None: K[6*r+4, 6*r+4] += k_root
    fr = np.setdiff1d(np.arange(len(K)), fix); Kf, Mf = K[np.ix_(fr, fr)], M[np.ix_(fr, fr)]; sh = (2*np.pi*3.)**2; m = len(fr); mu, X = linalg.eigh(Mf, Kf+sh*Mf, subset_by_index=[m-n, m-1]); mu, X = mu[::-1], X[:, ::-1]; f = np.sqrt(np.maximum(1/mu-sh, 0))/2/np.pi; P = np.zeros((len(K), n)); P[fr] = X/np.sqrt(mu)
    q = P.reshape(-1, 6, n)[node['wingR']]; e = P.reshape(-1, 6, n)[node['engR'][0]] if engine else np.zeros((6, n)); kind = []
    for i in range(n):
        a = dict(B=abs(q[:, 2, i]).max(), I=abs(q[:, 0, i]).max(), T=abs(q[:, 4, i]).max()*.9, E=max(abs(e[2, i]), abs(e[1, i]), abs(e[0, i]))); kind.append(max(a, key=a.get))
    return f, kind, P, F, node, I


def flutter(p, rho=1.225, Ma=.3, g_s=0., V=np.arange(20, 420, 4.), level=0., use=6, img=1., detail=False, **kw):
    f, kind, P, F, node, I = modes(p, **kw); h, Q = aero(Ma, NOM, img); D1, D2, Fz = spline(h, F, node); n = len(f); m = ModalModel(np.eye(n), np.diag((2*np.pi*f)**2), g_s/2, B, K_TAB, gafs(h, Q, D1, D2, Fz, P, B), rho); out = []
    for i in range(use):
        z = m.pk_branch(f[i], V); g = 2*z.real/np.maximum(abs(z), 1e-9); v = crossing(V, g, level)
        if v and g.max() > .005+level: out.append((float(v), float(np.interp(v, V, abs(z.imag)/2/np.pi)), i, kind[i]))
    out.sort(); return (out, f, kind) if detail else (out[0] if out else None)


def spring_for(p, ratio, **kw):
    """Root spring that gives torsion/bending frequency = ratio (lowest torsion-dominated mode)."""
    lo, hi = 4., 9.
    for _ in range(40):
        m = (lo+hi)/2; f, k, P, F, node, I = modes(p, k_root=10**m, **kw); q = P.reshape(-1, 6, len(f)); r = I['root']; s = [i for i in range(len(f)) if abs(q[r, 4, i])*2.0 > .35*max(abs(q[node['wingR'], 2, i]).max(), 1e-9)]; ft = f[s[0]] if s else 1e9
        fb = f[0] if not s or s[0] != 0 else f[1]; lo, hi = (m, hi) if ft/fb < ratio else (lo, m)
    return 10**m


def model(p, rho=1.225, Ma=.1, g_s=0., n=8, img=1., **kw):
    f, kind, P, F, node, I = modes(p, n=n, **kw); h, Q = aero(Ma, NOM, img); D = spline(h, F, node)
    return ModalModel(np.eye(n), np.diag((2*np.pi*f)**2), g_s/2, B, K_TAB, gafs(h, Q, *D, P, B), rho), f, kind


def first_instability(m, lo=40., hi=460., step=12., tol=.5, what=None):
    """Lowest speed with an unstable root (Nyquist count). what: 'flutter' or 'divergence' to look for one kind. Returns (V, kind)."""
    bad = lambda V: (lambda u: (u[0] > 0 and what != 'divergence') or (u[1] > 0 and what != 'flutter'))(m.unstable(V)); V = lo
    while V <= hi:
        if bad(V):
            a, b = V-step, V
            while b-a > tol: c = (a+b)/2; a, b = (a, c) if bad(c) else (c, b)
            u = m.unstable(b+tol); return b, 'divergence' if u[1] and not u[0] else 'flutter'
        V += step
    return None
