"""How long until an operator sees a pass? Station contacts, downlink and processing."""
import numpy as np

from .fleet import ALT_KM, DAYS, DT, layout, radar_strips, radio_views
from .orbit import RE, ground_points, positions_ecef

# Approximate positions of existing Indonesian receiving stations
STATIONS = {"Rumpin": (-6.37, 106.63), "Parepare": (-3.98, 119.65), "Kototabang": (-0.20, 100.32), "Biak": (-1.18, 136.10)}
MIN_ELEVATION = 5.0
LINK_MBPS = 150.0                    # X-band downlink of a 100 kg satellite (assumed)
PROCESS_MIN = 20.0                   # image formation, detection, matching (assumed)
AREA_KM2_PER_PASS, PIXEL_M, BITS = 60 * 330, 6.0, 24     # one strip over the box; 16-bit complex, 1.5x oversampled


def visible(r, station, min_el=MIN_ELEVATION):
    p, up = ground_points(*station)
    los = r - p[0]
    return (los @ up[0]) / np.linalg.norm(los, axis=-1) >= np.sin(np.radians(min_el))


def delays(design, reach=65.0, stations=STATIONS, mode=None):
    """Minutes from each pass over the study area to a processed fix, per sensor."""
    from .radar import TWO_BEAM
    t = np.arange(0, DAYS * 86400 + DT, DT)
    out = {}
    for kind, n in (("radio", design.radio), ("radar", design.radar)):
        if not n:
            continue
        r = positions_ecef(RE + ALT_KM, np.radians(design.inc), *layout(n, design.planes), t)
        contact = np.any([visible(r, s) for s in stations.values()], axis=0)
        from .fleet import pass_list
        views = radio_views(design.inc, design.planes, n, reach) if kind == "radio" else \
            radar_strips(design.inc, design.planes, n, mode or TWO_BEAM)
        times = np.array([v[0] for v in views])
        # which satellite made each pass: match on time
        owner = {round(float(e["time"].mean())): e["sat"] for e in pass_list(design.inc, design.planes, n)}
        keys = np.array(list(owner))
        size = AREA_KM2_PER_PASS * 1e6 / PIXEL_M**2 * BITS / 1e6 / LINK_MBPS if kind == "radar" else 20.0
        d = []
        for x in times:
            s = owner[keys[np.argmin(np.abs(keys - x))]]
            k = int(x // DT)
            nxt = np.nonzero(contact[s, k:])[0]
            if nxt.size:
                d.append(nxt[0] * DT / 60 + size / 60 + PROCESS_MIN)
        out[kind] = np.array(d)
    return out
