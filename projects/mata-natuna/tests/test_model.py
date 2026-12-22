"""Checks against outside references first, then against the model's own logic."""
import csv
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.optimize import brentq
from sgp4.api import WGS72, Satrec

from natuna import cost, fleet, ground, market, radar, radio, validate
from natuna.orbit import MU, RE, WE, ground_points, j2_rates, passes, positions_ecef

DAY, ROOT = 86400.0, Path(__file__).resolve().parents[1]


# ---------- outside references ----------
def test_sentinel1_orbit_is_recovered():
    """Two public facts, sun-synchronous and 175 orbits in 12 days, must give 693 km and 98.18 deg."""
    sun = 2 * np.pi / (365.2422 * DAY)
    inc_for = lambda a: brentq(lambda i: j2_rates(a, i)[0] - sun, np.pi / 2, 2.0)
    a = brentq(lambda a: j2_rates(a, inc_for(a))[1] * 12 * DAY / (2 * np.pi) - 175, RE + 500, RE + 900)
    assert abs(a - RE - 693) < 5
    assert abs(np.degrees(inc_for(a)) - 98.18) < 0.05


@pytest.mark.parametrize("inc_deg, limit_km", [(10, 60), (53, 25), (97.5, 25)])
def test_drift_against_sgp4(inc_deg, limit_km):
    a, inc = RE + 550, np.radians(inc_deg)
    n = np.sqrt(MU / a**3)
    kozai = n + 1.5 * 1.08262668e-3 * (RE / a) ** 2 * n * (1 - 1.5 * np.sin(inc) ** 2)
    s = Satrec()
    s.sgp4init(WGS72, "i", 1, 28000.0, 0.0, 0.0, 0.0, 1e-6, 0.0, inc, 0.0, kozai * 60, 0.0)
    t = np.arange(0, 10 * DAY, 60.0)
    _, r, _ = s.sgp4_array(np.full(t.size, s.jdsatepoch), s.jdsatepochF + t / DAY)
    ours = positions_ecef(a, inc, [0.0], [0.0], t)[0]
    c, sn = np.cos(WE * t), np.sin(WE * t)
    ref = np.stack([c * r[:, 0] + sn * r[:, 1], -sn * r[:, 0] + c * r[:, 1], r[:, 2]], -1)
    angle = np.arccos(np.clip(np.sum(ours * ref, 1) / np.linalg.norm(ours, axis=1) / np.linalg.norm(ref, axis=1), -1, 1))
    assert (RE * angle).max() < limit_km


def test_real_sentinel1d_scenes_are_predicted():
    """Orbit elements from one day must land inside archived scenes up to 18 days earlier."""
    near = [r for r in validate.compare() if r["days_back"] < 20]
    assert len(near) == 3 and all(r["inside"] for r in near)


def test_radar_reproduces_published_detection_rates():
    lengths = list(radar.PAOLO)
    got = radar.detect(radar.S1_VH, lengths, radar.S1_WIND, radar.calibrate())
    assert np.abs(got - list(radar.PAOLO.values())).max() < 0.06


def test_radio_error_matches_published_scale():
    """Commercial clusters report a few hundred metres to a few kilometres."""
    near, far = radio.error_curve([20, 60])[:, 0]
    assert 0.2 < near < 5 and near < far < 10


# ---------- the model's own logic ----------
def test_pass_times_do_not_depend_on_the_time_step():
    p, up = ground_points(6, 109)
    out = []
    for dt in (30.0, 5.0):
        t = np.arange(0, 5 * DAY + dt, dt)
        r = positions_ecef(RE + 550, np.radians(15), [0.0], [0.0], t)
        out.append(np.array([e["time"][0] for e in passes(r, t, p, up, 50)]))
    assert len(out[0]) == len(out[1]) > 0
    assert np.abs(out[0] - out[1]).max() < 2


def test_radar_physics_moves_the_right_way():
    h = radar.calibrate()
    p = lambda m, n, w, hull=h: float(radar.detect(m, n, w, hull)[0])
    assert p(radar.TWO_BEAM, 25, 5) > p(radar.TWO_BEAM, 15, 5)              # longer boat
    assert p(radar.TWO_BEAM, 18, 5) > p(radar.TWO_BEAM, 18, 11)             # calmer sea
    assert p(radar.MID, 18, 5) > p(radar.STRIP, 18, 5)                      # shallower view
    assert p(radar.TWO_BEAM, 18, 5) > 3 * p(radar.SCAN, 18, 5)              # sharper view
    assert p(radar.TWO_BEAM, 18, 5, radar.WOOD) < 0.5 * p(radar.TWO_BEAM, 18, 5)


def test_antenna_can_fly_the_mode():
    a = radar.antenna_check(radar.TWO_BEAM)
    assert a["min_area"] < a["area"] and a["beams"] == 2 and a["best_azimuth_res"] < radar.TWO_BEAM.res_m


def test_false_alarm_rate_of_the_threshold():
    """Simulate K-distributed clutter and count exceedances at an easier rate."""
    rng, pfa = np.random.default_rng(0), 1e-3
    x = rng.gamma(4, 1 / 4, 2_000_000) * rng.exponential(1, 2_000_000)
    assert np.mean(x > radar.cfar_factor(1, 1.0, pfa)) == pytest.approx(pfa, rel=0.1)


def test_fleet_limits():
    d = fleet.Design()
    base = fleet.score(d)
    assert fleet.score(fleet.Design(radar=0))["silent"] == 0                 # radio alone never sees a silent vessel
    assert fleet.score(fleet.Design(radio=6))["all"] >= base["all"]
    assert fleet.score(d, fleet.WEAK)["all"] < base["all"] < fleet.score(d, fleet.STRONG)["all"]
    assert fleet.score(d, fleet.vary(fleet.BASE, delay_min=180))["all"] == 0  # a fix that arrives after 3 h is useless


def test_result_does_not_hang_on_one_random_fleet():
    v = [fleet.score(fleet.Design(), seed=s)["all"] for s in range(3, 9)]
    assert np.std(v) < 0.015


def test_radar_strip_stays_on_one_side_and_inside_the_swath():
    e = max(fleet.pass_list(10.0, 2, 2), key=lambda e: e["time"].size)
    k = fleet.pick_strip(e, radar.TWO_BEAM, np.zeros(len(fleet.GRID_LAT)))
    assert len(set(e["side"][k])) == 1 and np.ptp(e["ground"][k]) <= radar.TWO_BEAM.swath_km


def test_cost_by_hand():
    # (4 x 15 + 2 x 30) x 1.15 + 2 launches x 30 = 198, plus 25% operations
    assert cost.cost(fleet.Design()) == pytest.approx(247.5)
    lo, mid, hi = cost.cost_range(fleet.Design())
    assert lo < mid < hi


def test_stations_shorten_the_wait():
    all_four = ground.delays(fleet.Design())["radar"]
    biak_only = ground.delays(fleet.Design(), stations={"Biak": ground.STATIONS["Biak"]})["radar"]
    assert np.median(all_four) < np.median(biak_only)


def test_buying_costs_grow_with_volume():
    a, b = market.buy("strip", 8), market.buy("strip", 24)
    assert b[0] > a[0] and b[1] > 2 * a[1]


def test_published_table_matches_the_code():
    with open(ROOT / "results" / "designs.csv") as f:
        row = next(r for r in csv.DictReader(f) if (r["orbit"], r["radio"], r["radar"]) == ("10-2", "4", "2"))
    assert float(row["located"]) == pytest.approx(fleet.score(fleet.Design())["all"], abs=0.002)
    assert json.loads((ROOT / "results" / "detections.json").read_text())["no_ais_match"] == 1704
