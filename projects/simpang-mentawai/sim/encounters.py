"""Make encounters between the drone and crewed aircraft.

Intruder motion is sampled from the MIT Lincoln Laboratory uncorrelated
encounter models (sim/models), Bayesian networks fitted to observed aircraft
flying VFR (squawk 1200). This is a vectorised re-implementation of their
MATLAB sampler. One difference: the transition parents are re-read every
second, as the network defines, while the MATLAB shortcut keeps the first ones.

Usage: encounters.py OUT N SEED [fwse|rotor|mix] [all|island]
"""
import sys, numpy as np
FT, KT = 0.3048, 0.514444
T, TC = 200, 150            # seconds simulated, second of closest approach
B, B2 = 1500.0, 400.0       # half width of the crossing offset, m
VOWN, ALT0 = 25.72, 100.0   # 50 kt, 100 m

class Net:
    def __init__(s, path):
        L = open(path).read().split('\n'); f = {}
        for i, l in enumerate(L):
            if l.startswith('#'): f[l[1:].strip()] = i + 1
        num = lambda l: np.array(l.replace('*', '').split(), float)
        s.ri = num(L[f['r_initial']]).astype(int); s.rt = num(L[f['r_transition']]).astype(int)
        ni, nt = len(s.ri), len(s.rt); s.ni = ni
        mat = lambda k, n: np.array([num(L[f[k] + i]) for i in range(n)]).astype(bool)
        s.Gi, s.Gt = mat('G_initial', ni), mat('G_transition', nt)
        def tables(row, G, r, var):
            x, out, p = num(row), {}, 0
            for v in var:
                q = int(np.prod(r[G[:, v]])) if G[:, v].any() else 1
                out[v] = x[p:p + r[v] * q].reshape(q, r[v]); p += r[v] * q
            assert p == len(x), (p, len(x)); return out
        s.Ni = tables(L[f['N_initial']], s.Gi, s.ri, range(ni))
        s.Nt = tables(L[f['N_transition']], s.Gt, s.rt, range(ni, nt))
        s.bd = [num(L[f['boundaries'] + i]) for i in range(ni)]
        s.rate = num(L[f['resample_rates']])
    @staticmethod
    def draw(W, rng):
        c = W.cumsum(1); tot = c[:, -1:]
        return (c < tot * rng.random((len(W), 1))).sum(1), tot[:, 0] > 0
    def col(s, G, r, v, X):
        j, k = np.zeros(len(X), int), 1
        for p in np.flatnonzero(G[:, v]): j += k * X[:, p]; k *= r[p]
        return j
    def value(s, v, d, rng):
        b = s.bd[v]; a = b[d] + (b[d + 1] - b[d]) * rng.random(len(d))
        return np.where((b[d] < 0) & (b[d + 1] > 0), 0.0, a)
    def tracks(s, n, geo, rng):
        X = np.zeros((n, len(s.rt)), int); ok = np.ones(n, bool)
        for v in range(s.ni):                       # G is upper triangular
            if v == 1: X[:, v] = 3; continue        # airspace: outside B, C, D
            W = s.Ni[v][s.col(s.Gi, s.ri, v, X)].copy()
            if v == 0 and geo == 'island': W[:, [0, 2, 4]] = 0   # keep islands and offshore of islands
            X[:, v], good = s.draw(W, rng); ok &= good
        alt = s.value(2, X[:, 2], rng); val = np.stack([s.value(v, X[:, v], rng) for v in (3, 4, 5, 6)])
        spd, psi = val[0] * KT, rng.random(n) * 2 * np.pi
        P = np.zeros((n, T, 6), np.float32); e = np.zeros(n); nn = np.zeros(n); u = alt * FT
        for t in range(T):
            vu = val[2] * FT / 60; ve, vn = spd * np.sin(psi), spd * np.cos(psi)
            P[:, t] = np.stack([e, nn, u, ve, vn, vu], 1)
            e, nn, u = e + ve, nn + vn, u + vu
            spd = np.clip(spd + val[1] * KT, 5, 154); psi = psi + np.radians(val[3])
            new = X.copy()
            for i, v in enumerate((4, 5, 6)):
                w = s.ni + i; d, good = s.draw(s.Nt[w][s.col(s.Gt, s.rt, w, X)], rng)
                d = np.where(good, d, X[:, v]); ch = (d != X[:, v]) | (rng.random(n) < s.rate[v])
                val[i + 1] = np.where(ch, s.value(v, d, rng), val[i + 1]); new[:, v] = d
            X = new
        return P, ok & (val[0] * KT > 15), X[:, 0]

def make(n, seed, kind='mix', geo='all', here=__file__.rsplit('/', 1)[0]):
    rng = np.random.default_rng(seed)
    nets = {'fwse': Net(here + '/models/uncor_1200only_fwse_v1p2.txt'), 'rotor': Net(here + '/models/uncor_1200only_rotorcraft_v1p2.txt')}
    out, wt, ty, m = [], [], [], 0
    while m < n:
        for k, share in (('fwse', .7), ('rotor', .3)) if kind == 'mix' else ((kind, 1.0),):
            P, ok, _ = nets[k].tracks(int(40000 * share), geo, rng)
            v = P[:, TC, 3:5]; own = np.array([0, VOWN]); rel = v - own; vr = np.hypot(*rel.T)
            ok &= rng.random(len(P)) < vr / 160                       # crossing rate grows with closing speed
            ok &= (P[:, :, 2].min(1) > 15) & (abs(P[:, TC, 2] - ALT0) < 250)
            P, rel, vr = P[ok], rel[ok], vr[ok]; q = len(P)
            near = rng.random(q) < .5; b = np.where(near, B2, B) * (2 * rng.random(q) - 1)
            dens = .25 / B + np.where(abs(b) < B2, .25 / B2, 0)
            off = np.stack([-rel[:, 1], rel[:, 0]], 1) / vr[:, None] * b[:, None]
            P[:, :, :2] += (off + own * TC - P[:, TC, :2])[:, None]
            out.append(P); wt.append(1 / dens / (2 * B)); ty.append(np.full(q, k == 'rotor')); m += q
    P, w, ty = np.concatenate(out), np.concatenate(wt), np.concatenate(ty)
    i = rng.permutation(len(P))[:n]
    return P[i], w[i].astype(np.float32), ty[i].astype(np.float32)

if __name__ == '__main__':
    a = sys.argv; P, w, ty = make(int(a[2]), int(a[3]), *(a[4:]))
    with open(a[1], 'wb') as f:
        np.array([len(P), T], np.int32).tofile(f); w.tofile(f); ty.tofile(f); P.tofile(f)
    c = P[:, TC]; print(a[1], len(P), 'speed kt p5/50/95', np.percentile(np.hypot(c[:, 3], c[:, 4]) / KT, [5, 50, 95]).round(), 'alt m', np.percentile(c[:, 2], [5, 50, 95]).round(), 'rotor share', ty.mean().round(2))
