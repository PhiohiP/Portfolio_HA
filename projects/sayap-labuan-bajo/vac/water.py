"""Water loads: 14 CFR 23.521-23.533 (2014) and a rational V-bottom impact model. US units inside the rule formulas."""
import numpy as np
from .part23 import LB, FT, KT
RHO_W, G0, PSI = 1000., 9.80665, 6894.757
FLOAT = dict(length=9.4, step=.54, volume=6.8, spacing=4.21, beam=1.28, height=1.125, deadrise=20.)      # published
LF, LA = FLOAT['length']*FLOAT['step'], FLOAT['length']*(1-FLOAT['step'])                   # forebody, afterbody


def k1(x, x_cg):
    """Appendix I figure 2. x: metres aft of the step (negative forward); x_cg: CG on the same axis."""
    return np.where(x <= x_cg, 1+.5*(x_cg-x)/(LF+x_cg), np.where(x <= 0, 1., .375+.625*x/LA))


def k2(x): return np.where(x <= -LF/2, .75+1.25*(-x-LF/2)/(LF/2), np.where(x <= 0, 1+.25*x/(LF/2), .5+.5*x/LA))


def c1(W_lb, vso, beta):
    """0.012, raised if needed so that the step factor is at least 2.33."""
    return max(.012, 2.33*np.tan(np.radians(beta))**(2/3)*W_lb**(1/3)/vso**2)


def nw(W_kg, vso, beta=20., k=1., rx=0., twin=True):
    """23.527 load factor. Twin floats: each float is a hull at half weight, 23.525(c)."""
    W = W_kg*LB/(2 if twin else 1); return c1(W, vso, beta)*vso**2/(np.tan(np.radians(beta))**(2/3)*W**(1/3))*k/(1+rx**2)**(2/3)


def n_takeoff(W_kg, vs1, beta=20.): return .004*vs1**2/(np.tan(np.radians(beta))**(2/3)*(W_kg*LB/2)**(1/3))      # 23.531


def pressures(x, W_kg, vso, vs1, beta=20.):
    """23.533: local keel, local chine (unflared), distributed. Pascal."""
    t, k = np.tan(np.radians(beta)), k2(np.asarray(x, float)); pk = .00213*k*vs1**2/t
    return pk*PSI, .75*pk*PSI, .078*c1(W_kg*LB/2, vso, beta)*k*vso**2/t*PSI


def impact_general(kappa, dt=2e-4, T=6.):
    """(1+u^3)u'' + 3u^2(u'+kappa)^2 = 0, u'(0)=1, fixed trim, V bottom, dry chines (NACA Report 1103). Returns t, u, u', -u''."""
    f = lambda u, v: -3*u*u*(v+kappa)**2/(1+u**3); u, v, out = 0., 1., []
    for i in range(int(T/dt)):
        a = f(u, v); out.append((i*dt, u, v, -a))
        if u < 0 or v < -1: break
        k = [(v, a)]
        for h in (.5, .5, 1.): k.append((v+h*dt*k[-1][1], f(u+h*dt*k[-1][0], v+h*dt*k[-1][1])))
        u += dt/6*(k[0][0]+2*k[1][0]+2*k[2][0]+k[3][0]); v += dt/6*(k[0][1]+2*k[1][1]+2*k[2][1]+k[3][1])
        if v <= 0 and kappa == 0: break
    return np.array(out).T


def impact(m, sink, V, trim, beta=20., corr=.82):
    """One float carrying mass m, lift assumed to hold the weight. Wagner added mass with Mayo's factor. Returns t [s], vertical force/(m g), step draft [m]."""
    tau, b = np.radians(trim), np.radians(beta); phi = 1-np.tan(tau)/(2*np.tan(b)); c = corr*phi*RHO_W*np.pi*(np.pi/(2*b)-1)**2      # d(mu)/d(zeta) = c zeta
    zd0 = sink/np.cos(tau); vp = V*np.cos(tau)-sink*np.sin(tau); kap = vp*np.tan(tau)/zd0; L = (6*m*np.tan(tau)/c)**(1/3)
    t, u, v, a = impact_general(kap); return t*L/zd0, a*zd0**2/L*np.cos(tau)/G0, u*L*np.cos(tau), kap


def sink_for(n, m, V, trim, beta=20., corr=.82):
    lo, hi = .2, 6.
    for _ in range(40): s = (lo+hi)/2; lo, hi = (s, hi) if impact(m, s, V, trim, beta, corr)[1].max() < n else (lo, s)
    return s
