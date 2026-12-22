"""Circular orbits with secular J2, and passes over a grid of sea points.

Units: km, seconds, radians, unless a name ends in _deg.
"""
import numpy as np

MU = 398600.4418        # km^3/s^2
RE = 6378.137           # km, equatorial radius
J2 = 1.08262668e-3
WE = 7.2921150e-5       # rad/s, Earth rotation
F = 1 / 298.257223563   # WGS84 flattening


def j2_rates(a, inc):
    """Secular rates of the ascending node and of the argument of latitude."""
    n = np.sqrt(MU / a**3)
    k = 1.5 * J2 * (RE / a) ** 2 * n
    s2 = np.sin(inc) ** 2
    return -k * np.cos(inc), n + k * (2 - 2.5 * s2) + k * (1 - 1.5 * s2)


def positions_ecef(a, inc, raan0, u0, t):
    """Earth-fixed positions, shape (satellites, times, 3)."""
    raan_dot, u_dot = j2_rates(a, inc)
    u = np.asarray(u0)[:, None] + u_dot * t
    node = np.asarray(raan0)[:, None] + (raan_dot - WE) * t
    cu, su, cl, sl = np.cos(u), np.sin(u), np.cos(node), np.sin(node)
    ci, si = np.cos(inc), np.sin(inc)
    return a * np.stack([cu * cl - su * ci * sl, cu * sl + su * ci * cl, su * si], axis=-1)


def ground_points(lat_deg, lon_deg):
    """WGS84 surface points -> (ECEF positions, local vertical)."""
    lat, lon = np.radians(np.atleast_1d(lat_deg)), np.radians(np.atleast_1d(lon_deg))
    up = np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], -1)
    e2 = F * (2 - F)
    n = RE / np.sqrt(1 - e2 * np.sin(lat) ** 2)
    return n[:, None] * up * np.array([1, 1, 1 - e2]), up


def ground_range(inc_deg, alt_km):
    """Distance along the ground from the subsatellite point to incidence angle inc."""
    x = np.radians(inc_deg)
    return RE * (x - np.arcsin(RE / (RE + alt_km) * np.sin(x)))


def passes(r, t, points, up, max_inc_deg=75.0):
    """Every pass of every satellite over the points.

    r: (satellites, times, 3). Returns a time-sorted list of dicts with, for each point that
    the satellite draws level with: time, incidence (deg), side (+1 right of track) and
    ground distance (km).
    """
    centre = points.mean(0)
    alt = np.linalg.norm(r, axis=2)
    cosang = r @ centre / alt / np.linalg.norm(centre)
    limit = np.cos(np.radians(max_inc_deg) - np.arcsin(RE / alt.max() * np.sin(np.radians(max_inc_deg))) + 0.08)
    out, dt = [], t[1] - t[0]
    for s in range(r.shape[0]):
        k = np.nonzero(cosang[s] > limit)[0]
        if not k.size:
            continue
        for w in np.split(k, np.nonzero(np.diff(k) > 1)[0] + 1):
            lo, hi = max(w[0] - 2, 0), min(w[-1] + 3, t.size)
            if hi - lo < 4:
                continue
            q = r[s, lo:hi]
            v = np.gradient(q, dt, axis=0)
            along = np.sum(q * v, 1)[:, None] - v @ points.T          # range rate, zero when level
            i, p = np.nonzero((along[:-1] < 0) & (along[1:] >= 0))
            if not i.size:
                continue
            f = -along[i, p] / (along[i + 1, p] - along[i, p])
            x = q[i] * (1 - f)[:, None] + q[i + 1] * f[:, None]
            x *= (np.linalg.norm(q[i], axis=1) / np.linalg.norm(x, axis=1))[:, None]   # undo chord sag
            los = x - points[p]
            inc = np.degrees(np.arccos(np.sum(los * up[p], 1) / np.linalg.norm(los, axis=1)))
            side = np.where(np.sum(-los * np.cross(v[i], x), 1) > 0, 1, -1)
            g = points[p]
            ground = RE * np.arccos(np.clip(np.sum(x * g, 1) / np.linalg.norm(x, axis=1)
                                            / np.linalg.norm(g, axis=1), -1, 1))
            ok = inc <= max_inc_deg
            if ok.any():
                out.append(dict(sat=s, time=(t[lo + i] + f * dt)[ok], point=p[ok], inc=inc[ok],
                                side=side[ok], ground=ground[ok]))
    return sorted(out, key=lambda e: e["time"].min())
