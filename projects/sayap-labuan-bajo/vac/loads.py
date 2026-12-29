"""Flight loads: flexible trim, manoeuvre, gust (formula and dynamic), roll. Force summation at monitoring stations. SI units."""
import numpy as np
from scipy.interpolate import CubicSpline
from .aircraft import *
from .aero import aics, K_TAB
from .part23 import parameters
KT = 1/1.9438445; FPS = .3048
AIL = dict(y0=.62, y1=.95, xc=.75, dmax=20., )            # assumed aileron: span share, hinge, deflection
NCL = dict(win=8)                                        # chordwise wing boxes: an edge falls on the aileron hinge at 75%
INC, AL0 = 2., -3.7                                      # wing setting (deg, assumed; the section file gives 1.96) and section zero-lift angle
CM0 = -.084                                               # LS(1)-0417 MOD near zero lift; scaled by 1/sqrt(1-M^2)


def atmos(h):
    T = 288.15-.0065*h; return 1.225*(T/288.15)**4.2559, np.sqrt(1.4*287.05*T)


class Loads:
    """One mass state. Aerodynamic matrices are cached per Mach number."""
    cache = {}

    def __init__(s, p, case, nm=40, g=None):
        s.p, s.case = p, case; s.g = g or panels(p, NCL); s.F, s.node, s.I = build(p, case); s.K, s.M = s.F.assemble(); s.W = case[0]; s.X = np.array(s.F.xyz)
        f, P = s.F.modes(nm+6); s.f, s.P = f[6:], P[:, 6:]; s.k = (2*np.pi*s.f)**2; r = s.F.rigid(np.zeros(3)); m = r.T@s.M@r; s.cg = np.array([m[1, 5], 0, m[0, 4]])/m[0, 0]; s.cg[1] = 0
        s.R = s.F.rigid(s.cg); s.J = np.diag(s.R.T@s.M@s.R)[3:]; s.D1, s.D2, s.Fz = spline(s.g, s.F, s.node); g = s.g; s.A = g['A']; sf = g['surf']
        s.w = np.char.startswith(sf, 'wing'); s.h = np.char.startswith(sf, 'htp'); s.v = sf == 'vtp'; n = g['n']
        s.wa = np.where(s.v, 0, g['N'][:, 2]) + 0*s.A; inc = np.where(s.w, np.radians(INC-AL0), 0.); s.inc = inc
        xc = (np.tile(np.r_[np.arange(5)], n//5+1)[:n]+.75)/5; xh = np.zeros(n); i0 = np.where(s.h)[0][0]; xh[s.h] = (np.arange(s.h.sum()) % 5+.75)/5; s.ele = np.where(s.h & (xh > .6), 1., 0.)
        nw = NCL['win']; assert s.w.sum() == 2*18*nw; xw = np.zeros(n); xw[s.w] = (np.arange(s.w.sum()) % nw+.5)/nw; e = np.abs(g['eta']); s.ail = np.where(s.w & (xw > AIL['xc']) & (e > AIL['y0']) & (e < AIL['y1']), -np.sign(g['offset_l'][:, 1]), 0.)
        xv = np.zeros(n); xv[s.v] = (np.arange(s.v.sum()) % 5+.75)/5; s.rud = np.where(s.v & (xv > .6), 1., 0.)
        # fuselage and float moment: applied to the wing-root fuselage node, per unit q and angle of attack
        s.kb = 2*.9*(.75*2.0*1.9*(PUB['length']-1)+2*PUB['float_vol']); s.nb = min(s.node['fus'], key=lambda i: abs(s.X[i, 0]-s.X[s.node['wingR'][0], 0]))
        cl = chord(g['offset_l'][:, 1]); s.cm = np.where(s.w, CM0*s.A*cl, 0.)                                  # nose-up moment of each panel per unit q
        s.Rot = np.zeros((n, len(s.K)))                                                                       # panel rotation about y from nodes, for the moment load
        for i in np.where(s.w)[0]:
            ids = s.node[sf[i]]; Y = np.abs(s.X[ids, 1]); y = abs(g['offset_l'][i, 1]); a = min(max(np.searchsorted(Y, y)-1, 0), len(ids)-2); u = (y-Y[a])/(Y[a+1]-Y[a]); s.Rot[i, 6*ids[a]+4] = 1-u; s.Rot[i, 6*ids[a+1]+4] = u
        s.stations()

    def stations(s):
        """Selector rows: S maps nodal loads (6N) to station loads [shear z, bending, torsion]."""
        L = []; N = len(s.K); eng = {'R': s.node['engR'], 'L': s.node['engL']}
        def rows(ids, ref, ax_b, ax_t):
            S = np.zeros((3, N))
            for i in ids:
                d = s.X[i]-ref; k = np.array([[0, -d[2], d[1]], [d[2], 0, -d[0]], [-d[1], d[0], 0]]); S[0, 6*i+2 if ax_b != 'fin' else 6*i+1] += 1
                T = np.c_[k, np.eye(3)]
                for r, a in ((1, ax_b), (2, ax_t)):
                    v = {'x': [1, 0, 0], 'y': [0, 1, 0], 'z': [0, 0, 1], 'fin': [1, 0, 0]}[a]; S[r, 6*i:6*i+6] += np.array(v)@T
            return S
        for sd in 'RL':
            ids = s.node['wing'+sd]; ye = s.p['y_eng']; Y = np.abs(s.X[ids, 1])
            for j in range(len(ids)-1):
                out = ids[j+1:]+(eng[sd] if Y[j] < ye-1e-6 else []); ref = s.X[ids[j]]; L.append((f'W{sd}', Y[j], rows(out, ref, 'x', 'y')))
        for sd in 'RL': ids = s.node['htp'+sd]; L.append((f'H{sd}', 0., rows(ids[1:], s.X[ids[0]], 'x', 'y')))
        L.append(('V', 0., rows([i for i in s.node['vtp'][1:]]+s.node['htpR'][:1]+s.node['htpR'][1:]+s.node['htpL'][1:], s.X[s.node['vtp'][0]], 'fin', 'z')))
        fu = s.node['fus']; xw = s.X[s.nb, 0]; tail = s.node['vtp']+s.node['htpR']+s.node['htpL'][1:]
        L.append(('Aft fuselage', 0., rows([i for i in fu if s.X[i, 0] > xw+.1]+tail, s.X[s.nb], 'y', 'x'))); L.append(('Forward fuselage', 0., rows([i for i in fu if s.X[i, 0] < xw-.1], s.X[s.nb], 'y', 'x')))
        s.st = L; s.S = np.vstack([q[2] for q in L]); s.names = [(q[0], q[1]) for q in L]

    def Q(s, Ma):
        k = round(float(Ma), 2)
        if k not in Loads.cache: Loads.cache[k] = aics(s.g, max(k, .01), [0.])[0].real
        return Loads.cache[k]

    def nodal(s, cp): return s.Fz.T@(s.A*cp)                                                                    # per unit q
    def body(s): b = np.zeros(len(s.K)); b[6*s.nb+4] = s.kb; return b

    def basis(s, Ma):
        k = round(float(Ma), 2); s.bc = getattr(s, 'bc', {})
        if k in s.bc: return s.bc[k]
        Q = s.Q(Ma); xl = s.g['offset_j'][:, 0]-s.cg[0]
        B = dict(alpha=s.nodal(Q@s.wa)+s.body(), ele=s.nodal(Q@s.ele), pit=s.nodal(Q@(s.wa*xl)), base=s.nodal(Q@(s.inc*s.wa))+s.Rot.T@s.cm/np.sqrt(1-min(k, .9)**2), ail=s.nodal(Q@s.ail), roll=s.nodal(Q@(-s.wa*s.g['offset_j'][:, 1])), modes=s.Fz.T@(s.A[:, None]*(Q@(s.D1@s.P))))
        s.bc[k] = B; return B

    def inertia(s, az, ay=0., th=0., ph=0.):
        a = s.R@np.array([0, ay, az, ph, th, 0.]); return -s.M@a

    def trim(s, V, h, n, flex=True):
        """Balanced flight at load factor n (steady pull-up pitch rate included). V is EAS in m/s."""
        rho, a = atmos(h); Vt = V*np.sqrt(1.225/rho); q = .5*1.225*V*V; B = s.basis(Vt/a); wq = G0*(n-1)/Vt if n else -G0/Vt; m = s.P.shape[1]*flex
        U = np.c_[B['alpha'], B['ele'], B['modes'][:, :m]]*q; b0 = q*(B['base']+B['pit']*wq/Vt); T = np.c_[s.R[:, 2], s.R[:, 4], s.P[:, :m]].T
        L = T@U; L[2:, 2:] -= np.diag(s.k[:m]); r = -T@b0; r[0] += n*G0*s.W; x = np.linalg.solve(L, r); f = U@x+b0
        return dict(alpha=x[0], ele=x[1], F=f+s.inertia(n*G0), Fa=f, q=q, Vt=Vt, Ma=Vt/a, x=x, cl=n*G0*s.W/q/PUB['S'], ht=float(s.A[s.h]@((s.g['N'][s.h, 2])*0)) if 0 else None)

    def loads(s, F): return s.S@F


def gust_formula(W, h, V, Ude, a):
    """23.341(c) with the altitude density in the mass ratio. V EAS m/s, Ude ft/s."""
    rho = atmos(h)[0]*.00194032; ws = W*2.2046226/(PUB['S']*10.7639104); c = PUB['S']/PUB['b']*3.2808399; mu = 2*ws/(rho*c*a*32.174); return .88*mu/(5.3+mu)*Ude*V/KT*a/(498*ws)


class DynGust:
    """Part 23 1-cos gust (12.5 chord half-length) through the free flexible aircraft, frequency domain, controls fixed."""
    cache = {}

    def __init__(s, L, V, h):
        rho, a = atmos(h); s.L, s.V, s.h = L, V, h; s.Vt = V*np.sqrt(1.225/rho); s.q = .5*1.225*V*V; Ma = round(s.Vt/a, 2); s.b = MAC/2
        if Ma not in DynGust.cache: DynGust.cache[Ma] = aics(L.g, Ma, K_TAB, s.b)
        Q = DynGust.cache[Ma]; P = np.c_[L.R[:, 2], L.R[:, 4], L.P]; s.Pm = P; s.Mh = P.T@L.M@P; s.Kh = np.diag(np.r_[0, 0, L.k]); d1, d2 = L.D1@P, L.D2@P; FA = (L.Fz*L.A[:, None]).T
        s.G1 = np.array([FA@(q@d1) for q in Q]); s.G2 = np.array([FA@(q@d2) for q in Q]); s.Gg = np.array([FA@q for q in Q]); s.S = L.S
        s.P = P; bd = L.body(); s.b1, s.b2 = np.outer(bd, P[6*L.nb+4]), -np.outer(bd, P[6*L.nb+2])          # angle of attack at the body node: theta - w/V

    def run(s, H, Ude, zeta=.0, T=8., dt=.01):
        L = s.L; n = int(T/dt); t = np.arange(n)*dt; f = np.fft.rfftfreq(n, dt); w = 2*np.pi*f; k = w*s.b/s.Vt; use = (k <= K_TAB[-1]) & (w > 0); w, k = w[use], k[use]
        U = Ude*FPS*np.sqrt(1.225/atmos(s.h)[0]); t0 = .4; tau = t-t0; g = np.where((tau > 0) & (tau < 2*H/s.Vt), .5*U/s.Vt*(1-np.cos(np.pi*tau*s.Vt/H)), 0.); gf = np.fft.rfft(g)[use]
        x = L.g['offset_j'][:, 0]; x0 = x.min(); W = CubicSpline(K_TAB, np.eye(len(K_TAB)), axis=0)(np.maximum(k, K_TAB[0])); wj = np.exp(-1j*np.outer(w, x-x0)/s.Vt)*L.wa*gf[:, None]
        N = len(L.K); Fg = np.zeros((len(w), N), complex)
        for j in range(len(K_TAB)): Fg += W[:, [j]]*(wj@s.Gg[j].T)
        Fg += np.outer(np.exp(-1j*w*(L.X[L.nb, 0]-x0)/s.Vt)*gf, L.body()); P = s.P; Xq = np.zeros((len(w), P.shape[1]), complex); out = np.zeros((len(w), len(s.S)), complex); D = np.diag(2*zeta*np.sqrt(np.diag(s.Kh)*np.diag(s.Mh)))
        PG1, PG2 = P.T@(s.G1+s.b1), P.T@(s.G2+s.b2); SG1, SG2, SM = s.S@(s.G1+s.b1), s.S@(s.G2+s.b2), s.S@L.M@P
        G1, G2, H1, H2 = (np.tensordot(W, q, 1) for q in (PG1, PG2, SG1, SG2))
        for i, wi in enumerate(w):
            p = 1j*wi; Z = s.Mh*p*p+D*p+s.Kh-s.q*(G1[i]+p/s.Vt*G2[i]); Xq[i] = np.linalg.solve(Z, s.q*(P.T@Fg[i])); out[i] = s.q*((H1[i]+p/s.Vt*H2[i])@Xq[i]+s.S@Fg[i])-SM@Xq[i]*p*p
        full = np.zeros((len(f), out.shape[1]+1), complex); full[use, :-1] = out; full[use, -1] = Xq[:, 0]*(1j*w)**2/G0; y = np.fft.irfft(full, n, axis=0); y -= y[:int(.3/dt)].mean(0)
        i = t < 3.5; return t[i], y[i, :-1], y[i, -1]
