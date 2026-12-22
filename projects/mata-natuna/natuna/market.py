"""The fair rival: buy images from satellites that already fly, instead of launching new ones."""
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from sgp4.api import Satrec, jday

from . import fleet, radar
from .orbit import WE, passes

DATA = Path(__file__).resolve().parents[1] / "data"
JD, FR = jday(2026, 12, 22, 0, 0, 0)
# SkyFi list prices for new ICEYE images, August 2025: USD, scene width x length in km, detection mode
PRODUCTS = {"strip": (1150, 30, 50, radar.MID), "scan": (1050, 100, 100, radar.SCAN)}


def load_orbits(prefix=""):
    rows = json.loads((DATA / "orbits_2026-12-22.json").read_text())
    return [r for r in rows if r["name"].startswith(prefix)]


def ecef(row, t, jd=JD, fr=FR):
    """SGP4 position in an Earth-fixed frame, t in seconds after (jd, fr)."""
    e, r, _ = Satrec.twoline2rv(row["line1"], row["line2"]).sgp4_array(np.full(t.size, jd), fr + t / 86400)
    if e.any():
        return None
    d = jd - 2451545.0 + fr
    g = np.radians((280.46061837 + 360.98564736629 * d + 0.000387933 * (d / 36525) ** 2) % 360) + WE * t
    c, s = np.cos(g), np.sin(g)
    return np.stack([c * r[:, 0] + s * r[:, 1], -s * r[:, 0] + c * r[:, 1], r[:, 2]], -1)


@lru_cache(None)
def strips(prefix="ICEYE", mode=radar.MID):
    """All strips those satellites could image over the study area, oldest cells first."""
    t = np.arange(0, fleet.DAYS * 86400 + fleet.DT, fleet.DT)
    found, sats = [], 0
    for row in load_orbits(prefix):
        r = ecef(row, t)
        if r is None:
            continue
        alt = float(np.linalg.norm(r, axis=1).mean() - 6371)
        sats += 1
        found += [(e, alt) for e in passes(r[None], t, fleet.POINTS, fleet.UP, 70.0)]
    found.sort(key=lambda x: x[0]["time"].min())
    last, out = np.full(len(fleet.GRID_LAT), -86400.0), []
    for e, alt in found:
        k = fleet.pick_strip(e, mode, last, alt)
        if k is not None:
            last[e["point"][k]] = e["time"][k]
            out.append((float(e["time"][k].mean()), e["point"][k]))
    return out, sats


def buy(product, per_day, world=fleet.BASE, seed=3):
    """(share of silent vessels located, five-year cost in million USD) for per_day bought strips."""
    price, _, length, mode = PRODUCTS[product]
    all_strips, sats = strips("ICEYE", mode)
    pop = fleet.population(seed)
    chance = fleet.radar_chance(mode, world, seed)
    wind = np.searchsorted(np.cumsum(radar.WIND_SHARE), pop["wind_u"] * 0.9999)
    rng = np.random.default_rng((seed, 9))
    keep = np.nonzero(rng.random(len(all_strips)) < per_day * fleet.DAYS / len(all_strips))[0]
    found, scenes = [], []
    for i in keep:
        t, p = all_strips[i]
        seen = np.isin(pop["cell"][min(int(t // 3600), fleet.DAYS * 24)], p)
        found.append((t, seen & (rng.random(pop["n"]) < chance[wind[min(int(t // 86400), fleet.DAYS)]])))
        scenes.append(np.ceil((np.ptp(fleet.GRID_LAT[p]) + fleet.CELL) * 111 / length))
    share = fleet.located(found, world.delay_min, pop["n"]).mean()
    return float(share), float(per_day * np.mean(scenes) * price * 365.25 * 5 / 1e6), sats, len(all_strips) / fleet.DAYS
