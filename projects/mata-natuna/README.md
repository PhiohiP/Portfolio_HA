# Mata Natuna

**Which small satellites would it take to keep track of vessels that do not broadcast AIS in the North Natuna Sea?**

A Python model of orbits, radar and radio sensing, and cost, with an interactive 3D site that runs the same model in the browser.

![Vessel scan: radio, then radar, then a tracker check](docs/img/scan.png)

## What it found

| Question | Answer |
|---|---|
| Does free radar cover the area? | No. Sentinel-1 has 275 scenes at 5°N 108°E and none at 5.5°N, from 2017 to 21 December 2026. |
| What does the proposed design do? | Four radio clusters and two radar satellites in two 10° planes locate **78%** of target vessels within 3 hours. |
| How sure is that? | Not very. With every assumption drawn at random, 90% of runs land between **55% and 87%**. |
| What matters most? | How many vessels transmit at all. No published figure was found for this area. |
| What about silent vessels? | Only **12%** are located within 3 hours. Radar is the only way, and it takes many satellites. |
| Can small radar see an 18 m boat? | A wide 15 m scan sees about 1 in 8. A 60 km strip at 6 m and 30–45° sees about 6 in 10, in a 5 m/s wind. |
| Cost? | About $248M over five years, or $240M to $440M once prices vary. |

Target vessels are simulated. No AIS does not mean foreign or illegal, and neither sensor reads nationality.

## Run it

```bash
make install     # Python 3.11+, Node 22 for the browser parity test
make test        # 18 Python tests, then browser against Python
make build       # rebuild every number on the site, about a minute
make site        # open http://localhost:8000
```

## How it is checked

| Check | Result |
|---|---|
| Sentinel-1 orbit from two public facts | 692.8 km and 98.16°, published 693 km and 98.18° |
| Drift against SGP4 over 10 days | 58 km at most, for the 10° orbit |
| Real Sentinel-1D scenes, orbit elements up to 18 days away | 3 of 3 inside the scene window, within 12 s of its centre |
| The same, 45 to 93 days away | Outside the window, 22 to 53 s off |
| Radar model against published Sentinel-1 detection rates | Within 5 points, by fitting two hull parameters |
| Browser simulation against Python | Within 3 points for five designs |

## Where things are

| Path | Contents |
|---|---|
| `natuna/orbit.py` | Orbits with J2, passes over the area |
| `natuna/radar.py` | Sea clutter, noise, hull echo, detection chance |
| `natuna/radio.py` | Position error of a three-satellite cluster |
| `natuna/fleet.py` | Vessels, detections, share located within 3 hours |
| `natuna/ground.py`, `cost.py`, `market.py` | Data delay, cost, buying images instead |
| `natuna/validate.py` | Predictions against archived scenes |
| `scripts/build.py` | Rebuilds `results/` and `site/results.js` |
| `docs/method.md` | Equations, sources and every assumption |
| `site/` | The website, no build step |
| `models/` | Blender scripts for the satellites and vessels |

## Limits

- The share of vessels that transmit (80%) and the chance of hearing one per pass (70%) are assumed.
- Wooden boats may reflect far less radar than the fitted model. The Radar view on the site lets you test that.
- Satellite failures, storms and deliberate evasion are not modelled.
- Prices compare options. They are not a budget.
- A 10° radar constellation for equatorial countries was proposed before, by Lawal and Radice (2013). What is new here is the coverage gap, the radio and radar mix, and the small-boat detection model.

## Licence

Code and 3D models: MIT. The vessel detections are **CC BY-NC 4.0**; see [DATA_LICENSES.md](DATA_LICENSES.md).

Heart Alphionanda, Aerospace Engineering, Institut Teknologi Bandung. Not affiliated with the Indonesian Navy, Bakamla or any government body.
