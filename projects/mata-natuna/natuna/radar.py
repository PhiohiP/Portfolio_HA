"""Can a small radar satellite see an 18 m fishing boat?

Chain: sea clutter (published wind model) + sensor noise -> CFAR threshold in
K-distributed clutter -> ship radar cross section from length -> probability of
detection. Angles in degrees, wind in m/s, lengths in metres, cross sections in m^2.

Two hull parameters are not assumed. They are fitted to the Sentinel-1 detection
rates published by Paolo et al. (2024): see `calibrate`.
"""
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy.optimize import brentq, minimize
from scipy.special import gammaln
from scipy.stats import gamma, norm

# B0 coefficients c1..c13. XMOD2: Li & Lehner 2014 (X band, VV, 20-45 deg, 2-20 m/s).
# CMOD5: Hersbach et al. 2007 (C band, VV).
XMOD2 = (-1.3434, -0.7179, 0.2562, -0.2612, 0.0312, 0.0094, 0.2527, 0.0515,
         4.3308, 0.2745, -2.0974, -5.0261, -0.4141)
CMOD5 = (-0.688, -0.793, 0.338, -0.173, 0.0, 0.004, 0.111, 0.0162,
         6.34, 2.57, -2.18, 0.4, -0.6)


def db(x):
    return 10 * np.log10(x)


def undb(x):
    return 10 ** (np.asarray(x) / 10)


def sea_sigma0(theta, wind, band="X"):
    """Wind-direction-averaged VV backscatter of the sea, linear units."""
    c, x = (XMOD2, (theta - 36) / 17) if band == "X" else (CMOD5, (theta - 40) / 25)
    a0 = c[0] + c[1] * x + c[2] * x**2 + c[3] * x**3
    a1, a2 = c[4] + c[5] * x, c[6] + c[7] * x
    g_exp, s0 = c[8] + c[9] * x + c[10] * x**2, c[11] + c[12] * x
    logistic = lambda s: 1 / (1 + np.exp(-s))
    s = a2 * wind
    f = np.where(s >= s0, logistic(s),
                 (np.maximum(s, 1e-9) / max(s0, 1e-9)) ** (s0 * (1 - logistic(s0))) * logistic(s0))
    return 10 ** (a0 + a1 * wind) * f**g_exp


def ship_rcs(length, theta):
    """Median cross section of a metal ship: 0.08 L^(7/3) (0.78 + 0.11 theta).

    Vachon et al., as reviewed by FFI. Fitted on ships much larger than fishing boats."""
    return 0.08 * np.asarray(length, float) ** (7 / 3) * (0.78 + 0.11 * np.clip(theta, 15, 45))


@dataclass(frozen=True)
class Mode:
    name: str
    band: str
    inc: tuple            # near and far incidence angle
    swath_km: float
    res_m: float          # ground resolution, both directions
    looks: float
    nesz_db: float        # noise floor at mid swath
    cross_pol: bool = False


# ICEYE figures: ESA-hosted product guide V4. "Mid strip" is our proposal: the ICEYE strip
# noise floor moved to 30-45 deg with `scale_noise`.
def scale_noise(nesz_db, theta0, theta1, alt=550.0, re=6378.0):
    """Noise floor scales with slant range cubed times sin(incidence)."""
    def r(t):
        t = np.radians(t)
        look = np.arcsin(re / (re + alt) * np.sin(t))
        return re * np.sin(t - look) / np.sin(look)
    return nesz_db + db((r(theta1) / r(theta0)) ** 3 * np.sin(np.radians(theta1)) / np.sin(np.radians(theta0)))


SCAN = Mode("Wide scan", "X", (21, 29), 84, 15, 1, -22.0)
STRIP = Mode("Steep strip", "X", (20, 30), 30, 3, 1, -20.8)
MID = Mode("Shallow strip", "X", (30, 45), 30, 3, 1, float(scale_noise(-20.8, 22.5, 37.5)))
MODES = (SCAN, STRIP, MID)
# Sentinel-1 IW, VH channel: about 20 x 22 m, 4.4 looks. Noise floor -25 dB is an assumption
# between the -22 dB requirement and better in-flight values.
S1_VH = Mode("Sentinel-1 VH", "C", (31, 46), 250, 21, 4.4, -25.0, True)

TWO_BEAM = Mode("Two-beam strip", "X", (30, 45), 60, 6, 1, float(scale_noise(-21.2, 24, 37.5)))
MODES = (*MODES, TWO_BEAM)

PFA, K_ORDER = 1e-7, 4.0            # false alarms per pixel; sea texture (assumed)
VH_SHIP_DB, VH_SEA_DB = -8.0, -14.0  # cross-pol relative to VV (assumed)
S1_WIND = 7.0
WIDTH = 0.28                        # beam-to-length ratio of small fishing boats (assumed)


@lru_cache(None)
def cfar_factor(looks, clutter_share, pfa=PFA, order=K_ORDER):
    """Threshold over mean background for K-distributed clutter mixed with thermal noise."""
    # Gauss-Laguerre quadrature over the texture, accurate far into the tail
    x, w = np.polynomial.laguerre.laggauss(48)
    lw = np.log(w) + (order - 1) * np.log(x) - gammaln(order)
    tau, w = x / order, np.exp(lw)
    w /= w.sum()
    mean = clutter_share * tau + (1 - clutter_share)
    tail = lambda t: np.log(max(np.sum(w * gamma.sf(t / mean * looks, looks)), 1e-300)) - np.log(pfa)
    return brentq(tail, 1, 400)


@dataclass(frozen=True)
class Hull:
    offset_db: float      # small fishing boat relative to the metal-ship formula
    spread_db: float      # boat-to-boat and aspect spread, one standard deviation


def detect_given_rcs(mode, rcs, length, wind, theta=None):
    """Detection probability for a boat whose cross section is known."""
    theta = np.mean(mode.inc) if theta is None else theta
    clutter, noise = sea_sigma0(theta, wind, mode.band), undb(mode.nesz_db)
    if mode.cross_pol:
        clutter, rcs = clutter * undb(VH_SEA_DB), rcs * undb(VH_SHIP_DB)
    back = clutter + noise
    t = cfar_factor(mode.looks, round(float(clutter / back), 2)) * back
    cell = mode.res_m**2
    n = np.maximum(1.0, np.asarray(length) ** 2 * WIDTH / cell)
    mean = rcs / (n * cell) + back
    miss = gamma.cdf(t / mean * mode.looks, mode.looks)
    return 1 - miss**n


_Z = norm.ppf((np.arange(41) + 0.5) / 41)


def detect(mode, length, wind, hull, theta=None):
    """Detection probability averaged over boat-to-boat differences."""
    theta = np.mean(mode.inc) if theta is None else theta
    length = np.atleast_1d(np.asarray(length, float))
    rcs = ship_rcs(length, theta)[:, None] * undb(hull.offset_db + hull.spread_db * _Z)
    return detect_given_rcs(mode, rcs, length[:, None], wind, theta).mean(1)


# Paolo et al. 2024, Sentinel-1: about 60% at 15-20 m, >70% at 25 m, about 80% at 25-50 m, >95% at 50 m+
PAOLO = {17.5: 0.60, 25.0: 0.72, 37.5: 0.80, 60.0: 0.95}


@lru_cache(None)
def calibrate():
    """Fit hull offset and spread so the model reproduces the published Sentinel-1 rates."""
    x, y = np.array(list(PAOLO)), np.array(list(PAOLO.values()))
    loss = lambda p: np.sum((detect(S1_VH, x, S1_WIND, Hull(p[0], abs(p[1]))) - y) ** 2)
    best = min((minimize(loss, (o, s), method="Nelder-Mead") for o in (-15, -5, 5) for s in (4, 10)),
               key=lambda r: r.fun)
    return Hull(float(best.x[0]), float(abs(best.x[1])))


# A wooden-hull case for the pessimistic end: RADARSAT-2 measured a VV signal-to-clutter ratio of
# only 5-9 dB for 16 m wooden boats (Remote Sensing 11, 2938), far below the metal-ship formula.
WOOD = Hull(-15.0, 5.0)

# Share of time at each wind speed (assumed; monsoon months average Beaufort 4, 5.5-7.9 m/s)
WIND, WIND_SHARE = np.array([3.0, 5.0, 7.0, 9.0, 11.0]), np.array([0.20, 0.30, 0.27, 0.16, 0.07])


def antenna_check(mode, length=3.4, width=0.74, alt=550.0, wavelength=0.031, speed=7585.0):
    """Can this antenna fly the mode? Areas in m^2, beam width on the ground in km, resolution in m."""
    c, re, th = 2.998e8, 6378.0, np.radians(np.mean(mode.inc))
    look = np.arcsin(re / (re + alt) * np.sin(th))
    r = re * np.sin(th - look) / np.sin(look) * 1e3
    beam = 0.886 * wavelength / width * r / np.cos(th) / 1e3
    beams = int(np.ceil(mode.swath_km / beam))
    return dict(min_area=4 * speed * wavelength * r * np.tan(th) / c, area=length * width,
                beam_km=beam, beams=beams, best_azimuth_res=length / 2 * (beams + (beams > 1)))
