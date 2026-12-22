"""How well can three satellites locate one marine radar?

Time-difference-of-arrival fix with the vessel on the sea surface, first-order error
propagation. Distances in km.
"""
import numpy as np

from .orbit import RE

ALT = 550.0
SPACING_KM = 150.0       # formation size, similar to published three-satellite clusters (assumed)
TIMING_NS = 300.0        # error of each measured time difference, clocks and pulse shape together (assumed)
C_KM = 2.998e5


def formation(alt=ALT, d=SPACING_KM):
    """Two satellites in trail and one offset sideways. x = along track, y = across, z = up."""
    r = RE + alt
    xy = np.array([[-d / 2, 0], [d / 2, 0], [0, d * 0.6]])
    return np.column_stack([xy, np.sqrt(r**2 - (xy**2).sum(1))])


def ellipse_95(inc_deg, azimuth_deg, timing_ns=TIMING_NS, spacing=SPACING_KM):
    """Semi-axes (major, minor) in km of the 95% error ellipse."""
    th = np.radians(inc_deg)
    psi = th - np.arcsin(RE / (RE + ALT) * np.sin(th))     # Earth-centre angle to the vessel
    az = np.radians(azimuth_deg)
    n = np.array([np.sin(psi) * np.cos(az), np.sin(psi) * np.sin(az), np.cos(psi)])
    ship = RE * n
    e1 = np.cross(n, [0.0, 0.0, 1.0]) if psi > 1e-6 else np.array([1.0, 0, 0])
    e1 /= np.linalg.norm(e1)
    tangent = np.stack([e1, np.cross(n, e1)], 1)           # two directions on the sea
    los = ship - formation(d=spacing)
    los /= np.linalg.norm(los, axis=1)[:, None]
    H = np.array([los[1] - los[0], los[2] - los[0]]) @ tangent
    s = timing_ns * 1e-9 * C_KM
    noise = s**2 * np.array([[1, 0.5], [0.5, 1]])          # both differences share satellite 0
    inv = np.linalg.pinv(H)
    w = np.linalg.eigvalsh(inv @ noise @ inv.T)
    return tuple(np.sqrt(5.991 * np.maximum(w[::-1], 0)))


def error_curve(angles, timing_ns=TIMING_NS):
    """Median and 90th percentile of the major semi-axis over all azimuths."""
    out = []
    for a in angles:
        m = [ellipse_95(a, z, timing_ns)[0] for z in np.arange(2.5, 360, 5)]
        out.append((float(np.median(m)), float(np.percentile(m, 90))))
    return np.array(out)


def usable_angle(limit_km=10.0, timing_ns=TIMING_NS):
    """Largest incidence angle at which the median ellipse stays under limit_km."""
    a = np.arange(5, 80, 1.0)
    e = error_curve(a, timing_ns)[:, 0]
    good = a[e <= limit_km]
    return float(good.max()) if good.size else 0.0
