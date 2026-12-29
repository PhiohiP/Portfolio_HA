"""Ground loads, 14 CFR 23.471-23.511 (2014), plus the transfer of float and wheel loads into the flexible aircraft model."""
import numpy as np
from scipy.integrate import cumulative_trapezoid as ct
from .loads import Loads, NOM, PUB, MAC, G0, KT
from .part23 import LB, FT
# assumed layout, metres from the nominal CG (x aft) and from the fuselage beam (z up)
GEAR = dict(x_main=.55, x_nose=-3.9, track=PUB['float_spacing'], z_ground=-3.0, stroke_eff=.75, r_tyre=.33, I_wheel=1.6, wheels_per_leg=1)
STRUT = (-1.6, 1.2); STEP = .35; Z_KEEL = -2.65


def sink(W_kg): return min(10, max(7, 4.4*(W_kg*LB/(PUB['S']*FT*FT))**.25))/FT                      # 23.473(d), m/s
def stroke(n, W_kg, L=2/3): v = sink(W_kg); return v*v/2/G0/(GEAR['stroke_eff']*(n-L)-(1-L))          # energy balance: effective vertical travel needed
def k_drag(W_kg): return np.interp(W_kg*LB, [3000, 6000], [.25, .33])                                # Appendix C note 1


def spin_up(Fv, vso, ts, mu=.8):
    """Appendix D wheel spin-up drag, SI, one wheel; never above mu*Fv."""
    V = 1.2*vso/KT/1.0 if vso > 100 else 1.2*vso*KT; return min(mu*Fv, np.sqrt(2*GEAR['I_wheel']*V*mu*Fv/ts)/GEAR['r_tyre'])


class Impact:
    """Wrenches from floats or wheels on the free aircraft: quasi-static and dynamic station loads."""
    def __init__(s, L, x_ref):
        s.L, s.x0 = L, x_ref; fu = L.node['fus']; s.n = [min(fu, key=lambda i: abs(L.X[i, 0]-x_ref-d)) for d in STRUT]; s.Mr = L.R.T@L.M@L.R; s.PM = L.M@L.P
    def nodal(s, loads):
        """loads: list of (point relative to x_ref, force). Two fuselage frames carry each wrench."""
        F = np.zeros(len(s.L.K)); a, b = (s.L.X[i] for i in s.n); mid, d = (a+b)/2, b[0]-a[0]
        for p, f in loads:
            r = np.array([s.x0+p[0], p[1], p[2]])-mid; f = np.asarray(f, float); m = np.cross(r, f)
            for i, sg in zip(s.n, (-1, 1)): F[6*i:6*i+3] += f/2+np.array([0, sg*m[2]/d, -sg*m[1]/d]); F[6*i+3] += m[0]/2
        return F
    def static(s, loads, base): F = s.nodal(loads); q = np.linalg.solve(s.Mr, s.L.R.T@F); return s.L.loads(base+F-s.L.M@(s.L.R@q)), q
    def dynamic(s, loads, base, t, p, zeta=.02, tail=.6):
        """Pulse p(t), peak 1. Exact step integration of each elastic mode; returns the station load history."""
        L = s.L; F = s.nodal(loads); w = np.sqrt(L.k); dt = 5e-4; T = np.arange(0, t[-1]+tail, dt); f = np.interp(T, t, p, right=0.); Q = L.P.T@F; qdd = np.zeros((len(T), len(w))); x = np.zeros(len(w)); v = x.copy()
        for i, fi in enumerate(f):                                                                    # Newmark, average acceleration
            if i == 0: a = Q*fi; qdd[0] = a; continue
            xs, vs = x+dt*v+dt*dt/4*a, v+dt/2*a; a = (Q*fi-2*zeta*w*vs-w*w*xs)/(1+zeta*w*dt+w*w*dt*dt/4); x, v = xs+dt*dt/4*a, vs+dt/2*a; qdd[i] = a
        q = np.linalg.solve(s.Mr, L.R.T@F); Sf, Sm = L.S@(F-L.M@(L.R@q)), L.S@s.PM
        return T, (L.S@base)[None]+f[:, None]*Sf[None]-qdd@Sm.T
