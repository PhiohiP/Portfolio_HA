"""Twin-float hydrostatics by lost buoyancy. Body axes: x aft from the step, y right, z up from the keel at the step."""
import numpy as np
from .water import FLOAT, LF, LA, RHO_W


class Floats:
    def __init__(s, height=None, nx=94, ny=14, nz=24, beam=FLOAT['beam'], lines='balanced'):
        s.q = dict(balanced=(.30, 0., .35, 6., .06), full_bow=(.45, 0., .65, 7., .10))[lines]
        s.dx = FLOAT['length']/nx; x = -LF+(np.arange(nx)+.5)*s.dx; s.b = beam
        height = height or FLOAT['height']; lo, hi = 0., 1.                                        # rounded deck edges bring the volume to the published value
        for _ in range(30): s.rnd = (lo+hi)/2; lo, hi = (s.rnd, hi) if s.cells(x, height, ny, nz)[1].sum() > FLOAT['volume'] else (lo, s.rnd)
        s.h = height; s.p, s.v, s.ix = s.cells(x, height, ny, nz); s.x = x; s.v = s.v*FLOAT['volume']/s.v.sum()
        S = np.array([s.v[s.ix == i].sum() for i in range(nx)]); s.cum = np.cumsum(S)/S.sum()

    def cells(s, x, H, ny, nz):
        """Assumed lines: raked bow, constant midbody, raised afterbody keel behind the step, narrowing stern. 'balanced' floats near level trim."""
        P, V, I = [], [], []; dx = x[1]-x[0]; dr = np.tan(np.radians(FLOAT['deadrise']))
        for i, xi in enumerate(x):
            if xi < 0: u = np.clip((-xi-s.q[0]*LF)/((1-s.q[0])*LF), 0, 1); w = s.b/2*np.sqrt(1-.85*u**2); k = .55*H*u**2.2
            else: u = np.clip((xi-.35*LA)/(.65*LA), 0, 1); w = s.b/2*(1-s.q[2]*u**1.5); k = s.q[4]+np.tan(np.radians(s.q[3]))*xi
            top = H-.12*H*(np.clip((xi-.35*LA)/(.65*LA), 0, 1) if xi > 0 else 0)
            y = (np.arange(ny)+.5)/ny*2*w-w
            for yy in y:
                z0 = k+dr*abs(yy); tp = top-s.rnd*H*(yy/w)**2
                if tp <= z0: continue
                z = z0+(np.arange(nz)+.5)/nz*(tp-z0); P.append(np.c_[np.full(nz, xi), np.full(nz, yy), z]); V.append(np.full(nz, dx*2*w/ny*(tp-z0)/nz)); I.append(np.full(nz, i))
        return np.vstack(P), np.concatenate(V), np.concatenate(I)

    def compartments(s, n): return np.minimum((s.cum*n-1e-9).astype(int), n-1)[s.ix]       # n compartments of equal volume

    def curve(s, W, cg, flooded=None, n=0, heel=np.radians(np.arange(0, 41, 2.)), foam=None):
        """cg = (x, z). Floods the listed compartments of the right float; positive heel lowers it. Righting arm with trim free.
        foam: share of each compartment filled with closed-cell foam, which keeps its buoyancy when flooded."""
        c = s.compartments(n) if n else None; vr = s.v if not n else np.where(np.isin(c, flooded), s.v*(0. if foam is None else np.asarray(foam, float)[c]), s.v); keep = vr > 0; y0 = FLOAT['spacing']/2
        P = np.vstack([s.p+[0, -y0, 0], s.p[keep]+[0, y0, 0]]); V = np.r_[s.v, vr[keep]]; Q = P-[cg[0], 0, cg[1]]; res = []; need = W/RHO_W
        if V.sum() < need: return [(h, np.nan, np.nan, np.nan) for h in heel]
        def at(ph, th):
            zz = Q[:, 0]*np.sin(th)+(-Q[:, 1]*np.sin(ph)+Q[:, 2]*np.cos(ph))*np.cos(th)       # height above the CG; positive trim raises the stern
            o = np.argsort(zz); cv = np.cumsum(V[o]); k = min(np.searchsorted(cv, need), len(o)-1); wl = zz[o[k]]; q = o[:k+1]; w = V[q].copy(); w[-1] -= cv[k]-need
            X = Q[q, 0]*np.cos(th)-(-Q[q, 1]*np.sin(ph)+Q[q, 2]*np.cos(ph))*np.sin(th); Y = Q[q, 1]*np.cos(ph)+Q[q, 2]*np.sin(ph); return wl, (w*X).sum()/need, (w*Y).sum()/need
        for ph in heel:
            tr = np.radians(np.arange(-20, 20.1, 2)); xb = np.array([at(ph, t)[1] for t in tr]); cr = [j for j in range(len(tr)-1) if xb[j]*xb[j+1] <= 0]; best = None
            if not cr: res.append((ph, np.nan, np.nan, np.nan)); continue
            j = min(cr, key=lambda j: abs(tr[j])); a, b = tr[j], tr[j+1]; fa = xb[j]
            for _ in range(14): m = (a+b)/2; fm = at(ph, m)[1]; a, b, fa = (m, b, fm) if fm*fa > 0 else (a, m, fa)
            wl, _, yb = at(ph, m); res.append((ph, yb, m, wl))
        return res


def verdict(res):
    """Equilibrium heel = first stable zero of the righting arm (arm turns positive). None if it never does."""
    h, g = np.array([r[0] for r in res]), np.array([r[1] for r in res])
    if g[0] >= 0: i = 0; eq = 0.
    else:
        z = [i for i in range(len(g)-1) if g[i] < 0 <= g[i+1]]
        if not z: return dict(floats=False, heel=None, max_arm=float(np.nanmax(g)) if np.isfinite(g).any() else None)
        i = z[0]; eq = h[i]-g[i]*(h[i+1]-h[i])/(g[i+1]-g[i])
    return dict(floats=True, heel=float(np.degrees(eq)), max_arm=float(np.nanmax(g[i:])), trim=float(np.degrees(res[i][2])), wl=float(res[i][3]))
