"""Rebuild every number on the site: python scripts/build.py  (about two minutes).

Writes results/*.csv|json and site/results.js. Nothing on the site is typed in by hand
except prices, which the reader can change.
"""
import csv
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.stats import beta

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from natuna import cost, fleet, ground, market, radar, radio, validate  # noqa: E402

ORBITS = {"10-1": (10.0, 1), "10-2": (10.0, 2), "10-3": (10.0, 3), "10-4": (10.0, 4), "polar": (fleet.POLAR, 0)}
RADIO, RADAR = (0, 1, 2, 3, 4, 6), (0, 2, 4, 6, 8, 12)
CHOSEN = fleet.Design()
R = lambda x, n=3: round(float(x), n)


def designs():
    rows = []
    for (key, (inc, planes)), r, a in itertools.product(ORBITS.items(), RADIO, RADAR):
        if not r + a:
            continue
        d = fleet.Design(inc, planes, r, a)
        b = fleet.score(d)
        rows.append(dict(orbit=key, radio=r, radar=a, located=R(b["all"]), silent=R(b["silent"]),
                         weak=R(fleet.score(d, fleet.WEAK)["all"]), strong=R(fleet.score(d, fleet.STRONG)["all"]),
                         now_low=R(b["now_lo"]), now_high=R(b["now_hi"]), cost_musd=R(cost.cost(d), 1)))
    return rows


def orbit_choice():
    incs, reach = [3, 4, 5, 6, 7, 8, 10, 12, 15], [55, 60, 65, 70]
    f = lambda i, p, w: R(fleet.score(fleet.Design(float(i), p, CHOSEN.radio, CHOSEN.radar), fleet.vary(fleet.BASE, reach=float(w)))["all"])
    return dict(i=incs, p={str(p): {str(w): [f(i, p, w) for i in incs] for w in reach} for p in (1, 2)})


def what_if():
    out = []
    for k in ("emit", "p_radio", "reach", "delay_min", "hull_shift", "wind_scale"):
        lo, hi = (fleet.score(CHOSEN, fleet.vary(fleet.BASE, **{k: getattr(w, k)}))["all"] for w in (fleet.WEAK, fleet.STRONG))
        out.append([k, R(lo), R(hi)])
    return out


def monte_carlo(n=300, seed=5):
    """All assumptions drawn at once, triangular between weak, base and strong."""
    rng, out = np.random.default_rng(seed), []
    for _ in range(n):
        draw = {k: rng.triangular(*sorted((getattr(fleet.WEAK, k), getattr(fleet.BASE, k), getattr(fleet.STRONG, k))))
                for k in ("emit", "p_radio", "reach", "delay_min", "hull_shift", "wind_scale")}
        draw["reach"] = float(round(draw["reach"]))
        out.append(fleet.score(CHOSEN, fleet.World(**draw), seed=int(rng.integers(3, 6)))["all"])
    return [R(x) for x in np.percentile(out, [5, 25, 50, 75, 95])]


def radar_curves():
    hull, lengths = radar.calibrate(), [10, 12, 14, 16, 18, 20, 22, 25, 30, 35, 40]
    pick = dict(scan=radar.SCAN, two=radar.TWO_BEAM, strip=radar.MID)
    c = {str(s): {k: [[R(v) for v in radar.detect(m, lengths, w, radar.Hull(hull.offset_db + s, hull.spread_db))] for w in radar.WIND]
                  for k, m in pick.items()} for s in (0, -6, -12)}
    return dict(len=lengths, wind=[int(w) for w in radar.WIND], hull=[R(hull.offset_db, 1), R(hull.spread_db, 1)], c=c)


def radio_curves():
    a = list(range(5, 75, 5))
    return dict(angle=a, e={str(ns): [R(v, 2) for v in radio.error_curve(a, ns)[:, 0]] for ns in (100, 300, 1000)},
                usable={str(ns): radio.usable_angle(10, ns) for ns in (100, 300, 1000)})


def buying():
    out = {}
    for p, counts in (("strip", (4, 8, 12, 16, 24, 32)), ("scan", (4, 8, 16, 24, 32))):
        rows = [[n, *np.mean([market.buy(p, n, seed=s)[:2] for s in (3, 4, 5, 6)], axis=0)] for n in counts]
        out[p] = [[n, R(s), R(c * 1e6 / (market.PRODUCTS[p][0] * n * 365.25 * 5), 2)] for n, s, c in rows]
    return out


def browser_quantiles():
    """Per-vessel chances, sorted, so the live site draws from the same distributions."""
    q = np.linspace(0.02, 0.98, 25)
    p = (radar.WIND_SHARE @ fleet.radar_chance(radar.TWO_BEAM, fleet.BASE))
    return dict(radar=[R(v) for v in np.quantile(p, q)], radio=[R(v) for v in beta.ppf(q, 0.7 * 4, 0.3 * 4)])


def main():
    t = time.time()
    rows = designs()
    (ROOT / "results").mkdir(exist_ok=True)
    with open(ROOT / "results" / "designs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    waits = ground.delays(CHOSEN)
    out = dict(
        TABLE=[[r[k] for k in ("orbit", "radio", "radar", "located", "silent", "weak", "strong", "now_low", "now_high")] for r in rows],
        INC=orbit_choice(), TORN=what_if(), MC=monte_carlo(), RADAR=radar_curves(), FIX=radio_curves(), BUY=buying(),
        PQ=browser_quantiles(), VALID=[[r["days_back"], r["error_s"], r["inside"]] for r in validate.compare()],
        COST=[R(v, 0) for v in cost.cost_range(CHOSEN)],
        DELAY={k: [R(v, 1) for v in np.percentile(d, [50, 95])] for k, d in waits.items()},
        LAUNCH=dict(dv_ms=R(cost.plane_change(13.7, 10), 0), drift_days=R(cost.drift_days(10, 550, 100), 0)))
    (ROOT / "results" / "site.json").write_text(json.dumps(out, indent=1))
    js = "// Generated by scripts/build.py. Do not edit.\n" + "".join(f"export const {k} = {json.dumps(v)};\n" for k, v in out.items())
    (ROOT / "site").mkdir(exist_ok=True)
    (ROOT / "site" / "results.js").write_text(js)
    for k in ("TORN", "MC", "BUY", "VALID", "COST", "DELAY", "LAUNCH"):
        print(k, out[k])
    print([r for r in rows if (r["orbit"], r["radio"], r["radar"]) == ("10-2", 4, 2)], f"{time.time() - t:.0f} s")


if __name__ == "__main__":
    main()
