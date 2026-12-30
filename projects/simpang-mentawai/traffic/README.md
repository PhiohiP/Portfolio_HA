# Indonesian low-level traffic

`tracks_id.npz`: one-second tracks of Indonesian-registered small aircraft and helicopters, from 150 days of 2026. Columns: east, north, height (m), three speeds (m/s), ground height (m), distance to the nearest airport (km), latitude, longitude. Aircraft addresses are removed. `group` is one number for each aircraft on each day, `frame` one number for each aircraft over all days (-1 where not recorded).

| `set` | Days | Aircraft-days | Used for |
|---|---|---|---|
| tune | 26, January to June | 187 | Choosing parameters (`sim/tune.py`) |
| seen | 16, July to December | 227 | Scoring version 0.2. Not used for version 0.3 |
| once | 68 others, July to December | 825 | Scoring versions 0.3 and 0.4 |
| fresh | 40 others, July to December | 403 | Scoring version 0.5, once, after the code was frozen |

The days of the last two sets were drawn at random from the days of July to December that were not in use yet. For each set, loading was stopped when the evaluation was due, and the days that had finished were taken; the choice did not depend on any result. Loading the last set began before version 0.5 was finished and went on after it was frozen. Nothing from it was looked at before the freeze. The same aircraft can fly in several sets, so the sets are separate in time but not in fleet. In the last set `frame` says which tracks belong to the same aircraft, and a second interval uses it.

- Source: [adsb.lol](https://www.adsb.lol/docs/open-data/historical/) daily archive. This file is a derived database under the Open Database License 1.0.
- Terrain: AWS Terrain Tiles. Airports: OurAirports.
- The receivers are volunteers, mostly on Java and Bali. There is no low-level coverage of Mentawai or Papua, so this is Indonesian traffic but not Mentawai traffic.
- Only aircraft that send ADS-B are in it. Low flyers without it are missing.
- One day (25 March) is cut short by a broken file in the archive.
- Height is pressure height with a fixed correction of -27 m, for a mean pressure near 1010 hPa.
- Rebuild from the archive: `extract.py`, then `tracks.py AIRPORTS OUT tune=DIR:2026-01-01:2026-06-30 seen=DIR2 once=DIR3 fresh=DIR4`. Rebuild the encounters from this file: `make encounters`.
