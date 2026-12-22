# GNSS interference over Indonesia: week-1 data check (22 Dec 2026)

Question: do ADS-B based GPS-interference maps raise false alarms over Indonesia because of the equatorial ionosphere?

## Data, all open and reachable without login
| Source | Used for | Terms |
|---|---|---|
| adsb.lol daily archive (GitHub `adsblol/globe_history_2026`) | aircraft-reported signal quality, NIC and NACp | ODbL 1.0 |
| BKG IGS archive: NTUS, JOG2, XMIS, broadcast orbits | ionosphere roughness (ROTI) | check IGS terms before publishing |
| Geoscience Australia API: BAKO, Cibinong | ionosphere roughness (ROTI) | check terms before publishing |

## Method
- ROTI: standard deviation of the total electron content rate over 5 minutes, 30 s data, satellites above 30 degrees. "Rough" is above 0.5 TECU/min.
- Night index: mean share of rough satellite windows, 19:00 to 01:00 WIB. Strong nights: BAKO index of 18% or more (10 nights). Quiet nights: index 0 at the stations available (10 nights).
- Aircraft: 18:00 to 01:00 WIB, 11 S to 6 N, 95 E to 141 E. Degraded means at least one position with NIC below 7 in a half hour. Aircraft degraded for 95% or more of their positions that evening were removed as weak equipment.
- Tests compare nights, not aircraft (10 against 10, permutation test).

## Results
- 8 April 2026, box around Jakarta, 07:00 to 11:00 WIB: 128 of 203 aircraft degraded. Same hours: 0 of 212 on 7 April, 3 of 194 on 1 April. It appears to start about 03:00 WIB. ROTI at BAKO and JOG2 stayed at or near zero that morning.
- Strong against quiet nights, whole area: 1.03% against 0.60% of aircraft half-hours, difference 0.43 points, 95% interval 0.15 to 0.68, p = 0.010.
- Java alone: 1.05% against 0.73%, p = 0.42. NACp below 8 shows no difference (p = 0.53).

## Read this before quoting the numbers
- Six valid tests were run and two passed 5%, so the small effect is a lead, not a finding.
- One season, one year. Thresholds were chosen before looking at the aircraft data but not tuned or cross-checked.
- Jakarta count uses any aircraft in the box at any height, so it is not comparable with the 44 commercial flights in Indonesia's ICAO paper.
- "Not ionosphere" does not say who or what caused it.
- Receivers are volunteers. Eastern Indonesia is almost empty.

# Year scan, 2026 (added the same day)

## Method
1. Screening: GPSJam daily summaries, 1 Jan to 20 Dec 2026 (354 files, two of them flagged as partial by GPSJam). A day is flagged at 2% or more bad aircraft inside a region, using GPSJam's own formula. No licence is stated, so ask the author before publishing anything taken from these files.
2. Confirmation: raw adsb.lol archive for every flagged day plus control days, half-hour counts, NIC below 7. An "active" half hour has at least 4 degraded aircraft and at least 10%.
3. Ionosphere: ROTI at BAKO and JOG2 during the active half hours.

## Results
| Region | Flagged days |
|---|---|
| Jakarta | 18 |
| Singapore | 2 (31 July, 1 August) |
| Bali, Surabaya, Medan | 0 |

- All 18 Jakarta days were confirmed in the raw data: 61 to 156 aircraft degraded per day. Consecutive days joined together give 15 episodes.
- The "7 April" row is a UTC day. Its active hours are the early morning of 8 April in Jakarta, so it belongs to the 8 April episode.
- Rough-ionosphere share during active half hours was 1.4% or lower on every flagged day at both stations.
- Highest half hour: 17 August, 09:00 WIB, 84% of aircraft.
- Control days were 2 to 9 aircraft in March to June, but 21 to 79 from July on. The 2% rule therefore misses weaker events in the second half of the year. 18 is a lower bound.
- Indonesia's ICAO paper for the DGCA conference names only 8 April. No search was made for other official reports.

## Rules for anything public
- No emitter location, no live feed, no aircraft identities, no claim about who caused it.
- Some days fall on 1 May and 17 August. That is a coincidence to test, not a result.
- Makassar and eastern Indonesia have too little data to say anything.

# Corrections and flight impact (22 Dec 2026, evening)

## Corrections to the year scan above
- In Jakarta time there are 17 clear event days, not 18: the "7 April" UTC row and the "8 April" row are one morning. A tail of 29 July spills into 30 July.
- "Degraded" means at least one position with NIC below 7. On 17 August at 09:00 WIB that was 44 of 52 aircraft, but only 11 of 52 were below 7 for half of their positions or more.
- "2 to 9 aircraft on control days" holds for March to June only.
- Do not compare per-half-hour shares with multi-hour shares.

## Impact on arrivals at Soekarno-Hatta (final for 2026)
All 18 flagged UTC days, 29 control days within 16 days of an event. Same half hours, matched by landing side, bad-weather half hours removed (METAR).

| Measure | Difference in disturbed hours | 95% interval | Sample |
|---|---|---|---|
| Time, 20 NM to landing | -0.11 min | -0.31 to +0.05 | 1,122 arrivals |
| Time, 40 NM to landing | +0.28 min | -0.13 to +0.57 | 535 arrivals |
| Time without a position update, over 30 s, inside 40 km | +4.3 points | +2.6 to +6.2 | higher on 16 of 18 days |
| Aborted landings | +0.39 points (7 of 1,124 against 21 of 9,189) | -0.21 to +1.63 | control flights counted once per event day |

- Position loss is matched by landing direction. The same test on ordinary days gives +1.7 points (-0.1 to +4.5), pulled up by one day with poor receiver coverage (19 March, +32.5); the middle ordinary day is about zero.
- Four of the eight aborted landings fall on one day, 26 May. No conclusion is possible.
- 8 April landings took about 1.3 min longer from 20 NM, but on 12 arrivals.
- Not measured: departure delay, diversions, fuel, controller workload. Coverage between 40 and 74 km is patchy, and receivers are run by volunteers.
- An average delay above about 0.6 minutes per arrival is unlikely given these intervals. Longer delays on single flights are not excluded.
