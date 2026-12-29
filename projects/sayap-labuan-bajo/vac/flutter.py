"""Independent flutter solvers for small modal models.

Equation of motion at p = V-dependent root (Laplace variable, 1/s):
    [M p^2 + D p + K - 1/2 rho V^2 Q(k)] q = 0,   k = Im(p) b / V,  b = c_ref / 2

Q(k) is the generalised aerodynamic force matrix per unit dynamic pressure.
Written from the equation, not from Loads Kernel source, so it can cross-check it.
"""
import numpy as np
from scipy import linalg
from scipy.interpolate import CubicSpline
from scipy.special import hankel2


class ModalModel:
    def __init__(self, M, K, zeta, b, k_tab, Q_tab, rho=1.225):
        self.M, self.K, self.b, self.rho = M, K, b, rho
        self.wn = np.sqrt(np.maximum(np.diag(K) / np.diag(M), 0.0))
        self.D = np.diag(2.0 * zeta * np.sqrt(np.maximum(np.diag(K) * np.diag(M), 0.0)))
        # Q(-k) = conj Q(k): spline real and imaginary part over k >= 0
        self._Q = CubicSpline(np.asarray(k_tab), np.asarray(Q_tab), axis=0)
        self.kmax = k_tab[-1]; self._Qe, self._dQe = self._Q(self.kmax), self._Q(self.kmax, 1)
        self.Minv = np.linalg.inv(M)

    def Q(self, k):
        if k < 0:
            return np.conj(self.Q(-k))
        if k > self.kmax:                       # beyond the table: apparent-mass growth (k^2) and linear damping, no cubic blow-up
            r = k / self.kmax
            return self._Qe.real + self._dQe.real * self.kmax / 2 * (r * r - 1) + 1j * self._Qe.imag * r
        return self._Q(k)

    def unstable(self, V, nw=800, tol=.2):
        """Nyquist count from harmonic aerodynamics only: no mode tracking, no p-k approximation.
        The frequency grid is refined until the phase of det Z turns less than tol between points.
        Returns (flutter root pairs, 1 if an odd number of real roots is unstable) at speed V."""
        n = len(self.M); m = np.diag(self.M); Kd = np.diag(getattr(self, "Kn", self.K)); wm = np.sqrt(Kd / m); q = 0.5 * self.rho * V**2

        def det(x):                              # phases only, all frequencies in one batch
            x = np.atleast_1d(x); k = x * self.b / V; Q = np.empty((len(x), n, n), complex); lo = k <= self.kmax; Q[lo] = self._Q(k[lo])
            for i in np.where(~lo)[0]: Q[i] = self.Q(k[i])
            s = np.sqrt(Kd + np.outer(x * x, m)); X = x[:, None, None]
            return np.linalg.slogdet((-X * X * self.M + 1j * X * self.D + self.K - q * Q) / (s[:, :, None] * s[:, None, :]))[0]
        w = np.unique(np.r_[0., np.geomspace(1e-3, 4 * wm.max(), nw), wm]); d = np.concatenate([det(c) for c in np.array_split(w, 4)])
        for _ in range(14):
            a = np.abs(np.angle(d[1:] * np.conj(d[:-1]))); k = np.where((a > tol) & (np.diff(w) > 1e-7))[0]
            if len(k) == 0:
                break
            x = (w[k] + w[k + 1]) / 2; w = np.insert(w, k + 1, x); d = np.insert(d, k + 1, det(x))
        ph = np.sum(np.angle(d[1:] * np.conj(d[:-1]))); div = int(d[0].real < 0)
        return int(round((n * np.pi - ph) / np.pi - div)) // 2, div

    def state(self, V, k):
        n = len(self.M)
        A = np.zeros((2 * n, 2 * n), complex)
        A[:n, n:] = np.eye(n)
        A[n:, :n] = -self.Minv @ (self.K - 0.5 * self.rho * V**2 * self.Q(k))
        A[n:, n:] = -self.Minv @ self.D
        return A

    def pk_branch(self, f0, V):
        """Follow one root over the speed vector V, starting from frequency f0 [Hz].
        Tracking: eigenvector correlation (MAC) times closeness of the root."""
        p_old, v_old, out = 2j * np.pi * f0, None, []
        for Vi in V:
            p, k = p_old, max(p_old.imag * self.b / Vi, 1e-3)
            for _ in range(80):
                w, X = linalg.eig(self.state(Vi, k))
                X = X / np.linalg.norm(X, axis=0)
                near = np.exp(-np.abs(w - p_old) / (0.15 * abs(p_old)))
                score = near if v_old is None else near * np.abs(v_old.conj() @ X) ** 2
                j = int(np.argmax(score))
                k_new = max(w[j].imag * self.b / Vi, 1e-3)
                if abs(k_new - k) < 1e-9:
                    break
                k += 0.8 * (k_new - k)
            p_old, v_old = w[j], X[:, j]
            out.append(p_old)
        return np.array(out)

    def neutral_point(self, V0, w0):
        """Newton on the characteristic determinant with p = i*w exactly.
        No mode tracking and no p-k approximation: exact for harmonic motion."""
        x = np.array([V0, w0], float)

        def f(x):
            V, w = x
            Z = -w**2 * self.M + 1j * w * self.D + self.K - 0.5 * self.rho * V**2 * self.Q(w * self.b / V)
            ev = linalg.eigvals(Z / np.sqrt(np.outer(np.diag(self.M), np.diag(self.M))))
            z = ev[np.argmin(np.abs(ev))]
            return np.array([z.real, z.imag])

        for _ in range(60):
            F = f(x)
            J = np.array([(f(x + d) - f(x - d)) / (2 * d.sum()) for d in np.diag(x * 1e-6)]).T
            dx = np.linalg.solve(J, -F)
            dx *= min(1.0, 0.05 / np.max(np.abs(dx / x)))
            x = x + dx
            if np.max(np.abs(dx / x)) < 1e-11:
                return x[0], x[1] / 2 / np.pi
        raise RuntimeError('neutral point not converged')


def crossing(V, y, level=0.0):
    """First upward crossing of y(V) through level, linear interpolation."""
    s = y - level
    i = np.where((s[:-1] < 0) & (s[1:] >= 0))[0]
    return None if len(i) == 0 else V[i[0]] - s[i[0]] * (V[i[0] + 1] - V[i[0]]) / (s[i[0] + 1] - s[i[0]])


def theodorsen(k):
    H1, H0 = hankel2(1, k), hankel2(0, k)
    return H1 / (H1 + 1j * H0)


def strip_gaf(strips, k, b_ref, cla_ratio):
    """Generalised air loads per unit q from Theodorsen strip theory (incompressible, 2-D).

    strips: list of dicts b (semi-chord), dy (width), z, th : modal midchord displacement along
    the normal and nose-up rotation. cla_ratio scales circulatory lift for finite span.
    """
    n = len(strips[0]['z'])
    Q = np.zeros((n, n), complex)
    s = 1j * k / b_ref                      # p / V
    for t in strips:
        b, z, th = t['b'], t['z'], t['th']
        C = theodorsen(max(k * b / b_ref, 1e-4)) * cla_ratio
        # rho V^2 factored out -> multiply by 2 for q
        wash = -s * z + th + 0.5 * b * s * th
        Lnc = np.pi * b**2 * (-s**2 * z + s * th)
        Lc = 2 * np.pi * b * C * wash
        Mom = np.pi * b**2 * (-0.5 * b * s * th - b**2 / 8 * s**2 * th) + np.pi * b**2 * C * wash
        Q += 2 * t['dy'] * (np.outer(z, Lnc + Lc) + np.outer(th, Mom))
    return Q
