"""3-D Euler-Bernoulli beam finite elements with offset lumped masses. SI units; x aft, y right, z up."""
import numpy as np
from scipy import linalg


def skew(r): return np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])


class Frame:
    def __init__(self): self.xyz, self.el, self.mass = [], [], []

    def node(self, p): self.xyz.append(np.asarray(p, float)); return len(self.xyz) - 1

    def beam(self, i, j, EA, EIv, EIh, GJ, up=(0, 0, 1)):
        """EIv: bending in the 'up' direction, EIh: bending sideways."""
        self.el.append((i, j, EA, EIv, EIh, GJ, np.asarray(up, float)))

    def lump(self, i, m, cg=None, I=None):
        """Mass m at absolute position cg, inertia I about its own CG, carried rigidly by node i."""
        self.mass.append((i, m, self.xyz[i] if cg is None else np.asarray(cg, float), np.zeros((3, 3)) if I is None else np.asarray(I, float)))

    def assemble(self):
        n = 6 * len(self.xyz); K, M = np.zeros((n, n)), np.zeros((n, n))
        for i, j, EA, EIv, EIh, GJ, up in self.el:
            d = self.xyz[j] - self.xyz[i]; L = np.linalg.norm(d); e1 = d / L; e2 = np.cross(up, e1); e2 /= np.linalg.norm(e2); e3 = np.cross(e1, e2)
            k = np.zeros((12, 12))
            for a, b, v in ((0, 6, EA / L), (3, 9, GJ / L)): k[a, a] += v; k[b, b] += v; k[a, b] -= v; k[b, a] -= v
            for EI, w, t, s in ((EIv, 2, 4, -1), (EIh, 1, 5, 1)):
                ix = [w, t, w + 6, t + 6]; S = np.diag([1, s, 1, s])
                kb = EI / L**3 * np.array([[12, 6*L, -12, 6*L], [6*L, 4*L*L, -6*L, 2*L*L], [-12, -6*L, 12, -6*L], [6*L, 2*L*L, -6*L, 4*L*L]])
                k[np.ix_(ix, ix)] += S @ kb @ S
            R = np.kron(np.eye(4), np.array([e1, e2, e3])); q = np.r_[6*i:6*i+6, 6*j:6*j+6]; K[np.ix_(q, q)] += R.T @ k @ R
        for i, m, cg, I in self.mass:
            s = skew(cg - self.xyz[i]); q = np.r_[6*i:6*i+6]; b = np.zeros((6, 6)); b[:3, :3] = m * np.eye(3); b[:3, 3:] = -m * s; b[3:, :3] = m * s; b[3:, 3:] = I - m * s @ s
            M[np.ix_(q, q)] += b
        return K, M

    def rigid(self, about):
        """Rigid-body displacement vectors about a point: 6 columns, x y z rx ry rz."""
        R = np.zeros((6 * len(self.xyz), 6))
        for i, p in enumerate(self.xyz): R[6*i:6*i+3, :3] = np.eye(3); R[6*i:6*i+3, 3:] = -skew(p - about); R[6*i+3:6*i+6, 3:] = np.eye(3)
        return R

    def modes(self, n, fixed=()):
        K, M = self.assemble(); free = np.setdiff1d(np.arange(len(K)), [6*i+d for i in fixed for d in range(6)])
        # solve M x = mu (K + s M) x: accurate for rigid modes and safe with massless rotations
        Kf, Mf = K[np.ix_(free, free)], M[np.ix_(free, free)]; sh = (2*np.pi*3.0)**2; m = len(free)
        mu, X = linalg.eigh(Mf, Kf + sh*Mf, subset_by_index=[m - n, m - 1]); mu, X = mu[::-1], X[:, ::-1]; w2 = 1/mu - sh; X = X / np.sqrt(mu)
        P = np.zeros((len(K), X.shape[1])); P[free] = X
        return np.sqrt(np.maximum(w2, 0)) / 2 / np.pi, P
