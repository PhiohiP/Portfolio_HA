"""How many vessels does a constellation keep track of?

A vessel counts as located when the newest fix that has reached the operator is at most
3 hours old. Vessels, wind and detection luck are shared by all designs, so differences
between designs come from the designs.
"""
from dataclasses import dataclass, replace
from functools import lru_cache

import numpy as np
from scipy.stats import beta, norm

from . import radar
from .orbit import RE, ground_points, ground_range, passes, positions_ecef

LAT, LON = (4.0, 7.0), (106.0, 110.0)       # study area, a box for analysis and not a boundary
CELL = 0.25                                 # grid spacing, degrees
_la, _lo = np.meshgrid(np.arange(LAT[0], LAT[1] + 1e-6, CELL), np.arange(LON[0], LON[1] + 1e-6, CELL), indexing="ij")
GRID_LAT, GRID_LON = _la.ravel(), _lo.ravel()
NLON = _la.shape[1]
POINTS, UP = ground_points(GRID_LAT, GRID_LON)

ALT_KM, DT = 550.0, 30.0                    # orbit altitude; orbit time step, s
DAYS, WARMUP_DAYS, SAMPLE_S, WINDOW_S = 15, 2, 1800.0, 10800.0
VESSELS, SPEED_KN = 1152, 3.0               # 24 repeats of a 48-vessel fleet
POLAR = 97.5

# Vessel length: quantiles of 1,728 likely fishing detections inside the box, 2017-2021
Q_LEN = ([0, .05, .1, .25, .5, .75, .9, .95, 1], [10.7, 14.1, 14.9, 16.6, 18.4, 20.6, 23.1, 28.6, 75.6])


@dataclass(frozen=True)
class Design:
    inc: float = 10.0
    planes: int = 2          # 0 means one plane per satellite, spread over 180 deg (polar)
    radio: int = 4           # clusters of three satellites
    radar: int = 2


@dataclass(frozen=True)
class World:
    """Everything the designer does not control. `source` notes are in docs/method.md."""
    emit: float = 0.8                # share of vessels that transmit radio or radar (assumed)
    p_radio: float = 0.7             # chance a cluster hears a transmitting vessel per pass (assumed)
    reach: float = 65.0              # farthest usable radio angle: 95% ellipse near 10 km (natuna/radio.py)
    delay_min: float = 30.0          # pass to operator (natuna/ground.py)
    hull_shift: float = 0.0          # dB on top of the hull fitted to Sentinel-1
    wind_scale: float = 1.0


WEAK = World(emit=0.5, p_radio=0.5, reach=55, delay_min=90, hull_shift=-6, wind_scale=1.3)
BASE = World()
STRONG = World(emit=0.95, p_radio=0.9, reach=70, delay_min=15, hull_shift=4, wind_scale=0.8)


def layout(n, planes):
    """Spread n satellites over planes in turn, evenly inside each plane."""
    i = np.arange(n)
    if not planes:                   # polar: planes over 180 deg, phase shifted between them
        return np.pi * i / n, 2 * np.pi * i * 0.382
    per = np.array([np.sum(i % planes == p) for p in i % planes])
    return 2 * np.pi * (i % planes) / planes, 2 * np.pi * (i // planes) / per


@lru_cache(None)
def pass_list(inc, planes, n):
    if n == 0:
        return []
    t = np.arange(0, DAYS * 86400 + DT, DT)
    a = RE + ALT_KM
    out = []
    raan, u = layout(n, planes)
    for i in range(0, n, 3):
        r = positions_ecef(a, np.radians(inc), raan[i:i + 3], u[i:i + 3], t)
        out += [dict(e, sat=e["sat"] + i) for e in passes(r, t, POINTS, UP, 70.0)]
    return sorted(out, key=lambda e: e["time"].min())


def pick_strip(e, mode, last, alt=ALT_KM):
    """One strip on one side per pass: the one over the points left unseen the longest."""
    near, far = ground_range(mode.inc[0], alt), ground_range(mode.inc[1], alt)
    ok = (e["ground"] >= near) & (e["ground"] <= far)
    best, pick = -1.0, None
    for s in (1, -1):
        j = np.nonzero(ok & (e["side"] == s))[0]
        if not j.size:
            continue
        for x in np.unique(np.round(e["ground"][j] / 10) * 10):
            k = j[(e["ground"][j] >= x - 5) & (e["ground"][j] <= x - 5 + mode.swath_km)]
            value = np.sum(np.minimum(e["time"][k] - last[e["point"][k]], 86400.0))
            if value > best:
                best, pick = value, k
    return pick


@lru_cache(None)
def radar_strips(inc, planes, n, mode):
    last, out = np.full(len(GRID_LAT), -86400.0), []
    for e in pass_list(inc, planes, n):
        k = pick_strip(e, mode, last)
        if k is not None:
            last[e["point"][k]] = e["time"][k]
            out.append((float(e["time"][k].mean()), e["point"][k]))
    return out


@lru_cache(None)
def radio_views(inc, planes, n, reach):
    out = []
    for e in pass_list(inc, planes, n):
        k = e["inc"] <= reach
        if k.any():
            out.append((float(e["time"][k].mean()), e["point"][k]))
    return out


def tracks(rng, n):
    """Random 3-knot walks -> index of the nearest grid point, per hour and vessel."""
    hours = DAYS * 24 + 1
    xy = np.column_stack([rng.uniform(*LAT, n), rng.uniform(*LON, n)])
    head, out = rng.uniform(0, 2 * np.pi, n), np.zeros((hours, n), np.int32)
    for h in range(hours):
        out[h] = np.rint((xy[:, 0] - LAT[0]) / CELL) * NLON + np.rint((xy[:, 1] - LON[0]) / CELL)
        head += rng.normal(0, 0.6, n)
        xy += SPEED_KN * 1.852 / 111 * np.column_stack([np.cos(head), np.sin(head)])
        xy = np.clip(xy, (LAT[0], LON[0]), (LAT[1], LON[1]))
    return out


@lru_cache(None)
def population(seed=3, n=VESSELS):
    rng = np.random.default_rng(seed)
    q = (np.arange(n) + 0.5) / n                          # stratified, so small samples stay fair
    return dict(cell=tracks(rng, n), emit_u=rng.permutation(q), hear_u=rng.permutation(q),
                length=np.interp(rng.permutation(q), *Q_LEN), hull_z=norm.ppf(rng.permutation(q)),
                wind_u=rng.random(DAYS + 1), seed=seed, n=n)


@lru_cache(None)
def radar_chance(mode, world, seed=3):
    """Detection chance per wind level and vessel. Each hull keeps its own cross section."""
    pop, h = population(seed), radar.calibrate()
    theta = float(np.mean(mode.inc))
    rcs = radar.ship_rcs(pop["length"], theta) * radar.undb(h.offset_db + world.hull_shift + h.spread_db * pop["hull_z"])
    return np.array([radar.detect_given_rcs(mode, rcs, pop["length"], w * world.wind_scale) for w in radar.WIND])


def fixes(design, world=BASE, mode=radar.TWO_BEAM, seed=3):
    """(time, boolean per vessel) for every pass that yields fixes."""
    pop = population(seed)
    emits = pop["emit_u"] < world.emit
    c = 4.0                                               # some vessels are always easier to hear
    hear = beta.ppf(pop["hear_u"], world.p_radio * c, (1 - world.p_radio) * c)
    chance = radar_chance(mode, world, seed)
    wind = np.searchsorted(np.cumsum(radar.WIND_SHARE), pop["wind_u"] * 0.9999)
    views = [(t, p, 1, i) for i, (t, p) in enumerate(radio_views(design.inc, design.planes, design.radio, world.reach))]
    views += [(t, p, 0, i) for i, (t, p) in enumerate(radar_strips(design.inc, design.planes, design.radar, mode))]
    out, mask = [], np.zeros(len(GRID_LAT), bool)
    for t, points, is_radio, i in views:
        mask[:] = False
        mask[points] = True
        seen = mask[pop["cell"][min(int(t // 3600), DAYS * 24)]]
        p = hear * emits if is_radio else chance[wind[min(int(t // 86400), DAYS)]]
        out.append((t, seen & (np.random.default_rng((pop["seed"], is_radio, i)).random(pop["n"]) < p)))
    return out


def located(found, delay_min, n):
    """Matrix [sample time, vessel]: newest delivered fix is at most 3 h old."""
    ts = np.arange(WARMUP_DAYS * 86400.0, DAYS * 86400.0, SAMPLE_S)
    known = np.zeros((ts.size, n), bool)
    for t, hit in found:
        a, b = np.searchsorted(ts, [t + delay_min * 60, t + WINDOW_S])
        if b > a:
            known[a:b] |= hit
    return known


def score(design, world=BASE, mode=radar.TWO_BEAM, seed=3):
    """Average share located: all vessels, silent vessels, and the 95% spread for a fleet of 48."""
    pop = population(seed)
    k = located(fixes(design, world, mode, seed), world.delay_min, pop["n"])
    silent = pop["emit_u"] >= world.emit
    share = k.mean(0)
    groups = k[:, :pop["n"] // 48 * 48].reshape(k.shape[0], -1, 48).mean(2)
    lo, hi = np.percentile(groups, [2.5, 97.5])
    return dict(all=float(share.mean()), silent=float(share[silent].mean()) if silent.any() else float("nan"),
                heard=float(share[~silent].mean()), now_lo=float(lo), now_hi=float(hi))


def vary(world, **kw):
    return replace(world, **kw)
