"""Safe life and crack growth of the wing lower skin. Spectra and S-N curves: FAA AC 23-13A (2005), Appendices 1 and 2."""
import numpy as np
KSI = 6.894757e6
FR = np.arange(.10, 1.001, .05)
# cumulative exceedances per nautical mile, twin-engine unpressurised general usage (Tables A1-6 and A1-8)
GUST_P = np.array([4.44668e-1, 1.61492e-1, 7.99116e-2, 3.17301e-2, 1.30374e-2, 5.87427e-3, 2.76767e-3, 1.30141e-3, 8.28867e-4, 4.71092e-4, 2.58561e-4, 1.42661e-4, 7.91060e-5, 4.51160e-5, 2.52331e-5, 1.40821e-5, 7.83366e-6, 4.24939e-6, 2.18891e-6])
GUST_N = np.array([4.06116e-1, 1.34138e-1, 7.30813e-2, 2.83576e-2, 1.18229e-2, 5.35232e-3, 2.55578e-3, 1.26417e-3, 6.41583e-4, 3.29008e-4, 1.70215e-4, 8.72554e-5, 4.41745e-5, 2.30083e-5, 1.16222e-5, 6.12841e-6, 2.98732e-6, 1.50864e-6, 7.03079e-7])
MAN_P = np.array([6.89490e-2, 2.45115e-2, 9.65055e-3, 3.95338e-3, 1.73800e-3, 7.95244e-4, 3.75183e-4, 1.81414e-4, 8.94887e-5, 4.53754e-5, 2.40712e-5, 1.37295e-5, 8.69829e-6, 6.19922e-6, 4.92938e-6, 6.64545e-7, 3.36409e-7, 1.69605e-7, 8.48118e-8])
MAN_N = np.array([5.91059e-2, 1.49523e-2, 3.47737e-3, 1.23851e-3, 4.62353e-4, 1.52520e-4, 4.60500e-5, 1.37289e-5, 4.06783e-6, 1.20075e-6, 3.54448e-7, 1.04628e-7, 3.08837e-8, 9.11504e-9, 2.68914e-9, 7.92276e-10, 2.32341e-10, 6.70536e-11, 1.82622e-11])
# read from graphs: Figure A1-15 curve 3 (sink rate ft/s, per landing), Figure A1-16 curve 1 (g increment, per landing)
SINK, SINK_E = np.array([0, 1, 2, 3, 4, 5, 6, 6.4]), np.array([1e4, 4600, 1200, 120, 21, 5.3, 1.6, 1.])/1e4
TAXI, TAXI_E = np.array([0, .1, .2, .3, .4, .47]), np.array([5e5, 1.8e5, 2.8e4, 2e3, 95, 10])/1e3
# Figure A2-2, complete wings and tailplanes: alternating stress [ksi] by life (rows) and mean stress (columns)
SN_N = np.array([1e4, 3e4, 1e5, 3e5, 1e6, 3e6]); SN_M = np.arange(0, 31, 5.)
SN_A = np.array([[18, 15, 12, 10.7, 10.1, 9.4, 8.6], [14.5, 11.2, 8.9, 7.9, 7.2, 6.8, 6.1], [11.2, 8.2, 6.7, 5.7, 5.0, 4.6, 4.2], [9.0, 6.3, 4.9, 4.2, 3.8, 3.3, 3.0], [7.0, 4.7, 3.6, 3.0, 2.6, 2.3, 2.0], [5.5, 3.5, 2.6, 2.2, 1.9, 1.7, 1.5]])


def cycles_to_failure(alt, mean):
    """alt, mean in Pa. Log-log interpolation in life, straight extrapolation at both ends; compressive mean counts as zero."""
    a, m = max(alt/KSI, 1e-9), min(max(mean/KSI, 0), 30.); c = np.log10([np.interp(m, SN_M, r) for r in SN_A]); x, y = c[::-1], np.log10(SN_N)[::-1]; q = np.log10(a)
    if q <= x[0]: return 10**(y[0]+(q-x[0])*(y[1]-y[0])/(x[1]-x[0]))
    if q >= x[-1]: return 10**(y[-1]+(q-x[-1])*(y[-1]-y[-2])/(x[-1]-x[-2]))
    return 10**np.interp(q, x, y)


def level(E, frac, e):
    """Fraction exceeded with cumulative frequency e (log interpolation, clipped to the table)."""
    return np.interp(-np.log(e), -np.log(E), frac)


def flight_cycles(nm, s1, dgp, dgn, dmp, dmn):
    """Cycles of one flight as (max, min, count, source). s1: 1 g stress; d*: stress change at acceleration fraction 1."""
    out = []
    for P, N, dp, dn, q in ((GUST_P, GUST_N, dgp, dgn, 'gust'), (MAN_P, MAN_N, dmp, dmn, 'manoeuvre')):
        edge = np.r_[P*nm, 0]
        for i in range(len(FR)): n = edge[i]-edge[i+1]; f = min(FR[i]+.025, 1.); e = P[i]*(P[i+1]/P[i])**.5 if i < len(FR)-1 else P[i]; fn = level(N, FR, max(e, N[-1])) if e < N[0] else FR[0]; out.append((s1+f*dp, s1-fn*dn, n, q))
    return out


def once_per_flight(nm, s1, dgp, dmp):
    """Highest stress reached once per flight, gust and manoeuvre exceedances added."""
    lo, hi = s1, s1+max(dgp, dmp)*1.5; ex = lambda s, d, E: np.exp(np.interp((s-s1)/d, FR, np.log(E*nm))) if (s-s1)/d <= 1 else 0.
    for _ in range(60): s = (lo+hi)/2; lo, hi = (s, hi) if ex(s, dgp, GUST_P)+ex(s, dmp, MAN_P) > 1 else (lo, s)
    return s


def damage(cyc):
    d = {}
    for mx, mn, n, q in cyc: d[q] = d.get(q, 0)+n/cycles_to_failure((mx-mn)/2, (mx+mn)/2)
    return d


# crack growth, 2024-T351 at R = 0.1: measured (delta K [MPa sqrt(m)], m/cycle), NASA/TM-2005-213907 tables A4 to A6
NASA_FCG = np.array([[7.47, 3.05e-8], [8.33, 7.39e-8], [9.55, 1.26e-7], [10.20, 1.43e-7], [11.50, 2.31e-7], [12.36, 2.79e-7], [12.91, 3.21e-7], [12.91, 3.01e-7], [14.43, 4.06e-7], [14.52, 4.51e-7], [14.74, 4.11e-7], [16.07, 5.72e-7], [16.16, 6.00e-7], [16.58, 6.22e-7], [17.61, 7.21e-7], [17.73, 7.85e-7], [18.31, 7.75e-7],
                     [19.24, 9.39e-7], [19.25, 1.05e-6], [20.07, 1.04e-6], [20.37, 1.26e-6], [21.57, 1.32e-6], [23.26, 1.62e-6], [26.06, 2.27e-6], [29.48, 3.99e-6]])
_m, _c = np.polyfit(np.log(NASA_FCG[:, 0]), np.log(NASA_FCG[:, 1]), 1)
# Walker form: exponent and constant fitted to the data above; gamma 0.68 (stress ratio effect) is a textbook value (Dowling)
WALKER = dict(m=float(_m), gamma=.68); WALKER['C'] = float(np.exp(_c))*.9**((1-.68)*_m)
def rate(Kmax, Kmin):
    """da/dN [m/cycle]. Negative Kmin is dropped: R = 0."""
    K = np.maximum(Kmax, 0.); R = np.clip(np.maximum(Kmin, 0.)/np.maximum(K, 1e-12), 0, .999); return WALKER['C']*(K*(1-R)**WALKER['gamma'])**WALKER['m']


def beta(a, r): return .6762+.8733/(.3245+a/r)                                       # single through crack at a hole of radius r (Bowie fit)
def grow(cyc, a0, a1, r, extra=None):
    """Flights from crack length a0 to a1 (metres from the hole edge), no retardation."""
    mx, mn, n = (np.array([c[i] for c in cyc], float) for i in range(3)); a = np.geomspace(a0, a1, 400); g = np.array([(n*rate(mx/1e6*np.sqrt(np.pi*x)*beta(x, r), mn/1e6*np.sqrt(np.pi*x)*beta(x, r))).sum() for x in a]); return a, np.r_[0, np.cumsum(np.diff(a)*2/(g[1:]+g[:-1]))]
def critical(sig, Kc, r):
    a = np.geomspace(1e-4, 1., 4000); K = sig/1e6*np.sqrt(np.pi*a)*beta(a, r); return float(np.interp(Kc, K, a))
