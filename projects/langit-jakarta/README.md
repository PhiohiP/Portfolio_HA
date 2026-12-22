# Langit Jakarta

**How often did GPS go bad over Jakarta in 2026, and did it slow the landings down?**

A 3D replay of real airliner flights, a ride along, a small air traffic control game, and the analysis behind them.

![Flights over Jakarta on 8 April 2026. Red: the aircraft reported poor GPS](site/still.webp)

## What it found

| Question | Answer |
|---|---|
| How often? | At least **17 days** in 2026. Weaker events after July are probably missing. |
| How bad was the worst morning? | On 8 April, 03:30 to 13:00, **148 of 230** airliners reported poor GPS at least once. A week earlier: 1 of 233. |
| Did landings take longer? | Not measurably: −0.1 min over the last 37 km (95% range −0.3 to +0.05), +0.3 min over the last 74 km (−0.1 to +0.6). |
| Was it the ionosphere? | Unlikely. Two ground stations in Java saw almost none of it during the disturbed hours. |
| Who or what caused it? | The data cannot say, and this project does not guess. |

"Poor GPS" means the aircraft itself reported a navigation integrity category (NIC) below 7: it no longer guaranteed its position to within about 370 m.

Left out on purpose: transmitter locations, live tracking, aircraft identities.

## Run it

The site has no build step. From the repository root:

```bash
python -m http.server 8000     # open http://localhost:8000/projects/langit-jakarta/site/
```

## The analysis

These are the working scripts, only with paths shortened. Weather comes from the Iowa Environmental Mesonet as `metar.csv` (station WIII), which is not included. They download many gigabytes and take hours.

| File | What it does |
|---|---|
| `analysis/gj.py`, `screen.py` | Screen the year with GPSJam daily summaries |
| `analysis/event.py`, `tl.py` | Confirm each day in the raw broadcasts, per half hour |
| `analysis/extract.py` | Stream each daily archive and keep flights within 185 km of the airport |
| `analysis/same.py` | Find aircraft that appear on both sides of the archive's 07:00 day boundary, so nobody is counted twice |
| `analysis/flights.py`, `fl20.py`, `impact.py`, `final.py`, `ga.py` | Landing times and broken-off landings, matched by hour and weather, landing times also by landing side. Lost positions are matched by hour and landing side only |
| `analysis/roti.py`, `night.py` | Ionosphere check |
| `analysis/export.py`, `terrain.py` | Make the files the site draws |
| `analysis/NOTES.md` | Full method, corrections and limits |

## Data and licences

Flights: [adsb.lol](https://www.adsb.lol/docs/open-data/historical/), Open Database License 1.0. The simplified files in `site/flights` are a derived database under the same licence. Terrain: AWS Terrain Tiles. City lights: NASA Black Marble. Runways: OurAirports. Weather: Iowa Environmental Mesonet. Ionosphere: IGS stations through BKG and Geoscience Australia. Screening: [GPSJam](https://gpsjam.org), whose data is not included here.
