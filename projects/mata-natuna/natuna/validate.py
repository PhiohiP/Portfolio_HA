"""Predict real Sentinel-1D scenes from one set of orbit elements and compare with the archive."""
import json
from datetime import datetime

import numpy as np
from sgp4.api import jday

from .market import DATA, ecef, load_orbits
from .orbit import ground_points, passes


def compare():
    rows = json.loads((DATA / "sentinel1d_scenes.json").read_text())["scenes"]
    sat = load_orbits("SENTINEL-1D")[0]
    year, day = 2000 + int(sat["line1"][18:20]), float(sat["line1"][20:32])
    out = []
    for s in rows:
        a = datetime.fromisoformat(s["start"])
        b = datetime.fromisoformat(s["stop"])
        jd, fr = jday(a.year, a.month, a.day, a.hour, 0, 0)
        t = np.arange(0, 7200, 5.0)
        p, up = ground_points(*s["point"])
        hits = [(float(e["time"][0]), float(e["inc"][0])) for e in passes(ecef(sat, t, jd, fr)[None], t, p, up)]
        mid = (a.minute * 60 + a.second + b.minute * 60 + b.second) / 2
        when, inc = min(hits, key=lambda h: abs(h[0] - mid))
        epoch_days = (datetime(year, 1, 1) - a).total_seconds() / 86400 + day - 1
        out.append(dict(scene=s["start"], days_back=round(epoch_days, 1), incidence=round(inc, 1),
                        error_s=round(when - mid, 1), inside=bool(mid - when <= (b - a).total_seconds() / 2 and when - mid <= (b - a).total_seconds() / 2)))
    return out
