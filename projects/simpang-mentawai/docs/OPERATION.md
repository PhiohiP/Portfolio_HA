# Operation assumed

## Aircraft and route
Every route from the hospital at Tuapejat, with the published range less a 20 % reserve, less the power of three radars (135 W), and against the wind (`need/range_cost.py`). The makers do not say with what load or wind their range holds, so this is still kind. The last column takes 50 % more cruise power, for a heavier or less clean aircraft.

| Route, one way | Straight line | Wingcopter 198 (94 km published) | Gadfin Spirit One (250 km published) | Spirit One, 50 % more power |
|---|---|---|---|---|
| Sioban, Sipora | 24 km | up to 16 m/s of headwind | up to 24 m/s | up to 22 m/s |
| Muara Siberut | 63 km | up to 2 m/s: not usable | up to 18 m/s | up to 14 m/s |
| Saumanganyak, Pagai | 80 km | does not close | up to 16 m/s | up to 10 m/s |
| Sikakap, Pagai | 108 km | does not close | up to 11 m/s | up to 4 m/s |

An earlier version of this file used the Wingcopter 198 on the 80 km route. That was wrong. **The example aircraft is now of the Spirit One class:** 25 kg at take-off, 100 km/h, 5 kg of payload and 250 km (specification table at https://www.unmannedsystemstechnology.com/company/gadfin/spirit-one-hybrid-evtol-drone/, the 25 kg also at https://aviationweek.com/business-aviation/aircraft-propulsion/israeli-long-range-drone-inspect-power-lines). Other pages give a larger payload for other versions; the smaller one is used here. Three radars take 2.5 kg of the 5 kg. It lands and is refuelled before it flies back. It runs on a fuel cell, so hydrogen would have to come to Tuapejat, which is an open problem and is not priced here.

**A realistic first route** is Tuapejat to Sioban, 24 km, with a battery aircraft such as the Wingcopter 198. It closes with margin. Both ends are on the same island, so it brings experience and hours, not much benefit. The long routes come after it.

**The airport.** Rokot airport (2.100 S, 99.704 E) is about 15 km from Tuapejat, and the straight line to Sioban passes about 6 km from it (Sioban read from a map, not surveyed). That is where the scheduled Caravans are low, and the study is weakest there: near airports the NMAC ratio against fixed-wing aircraft is <!--v kn = sensor 2000 m, within 5.5 km of airports-->0.196 (0.095 to 0.352)<!--/v--> with the 2 km sensor, so it may miss the limit. Rule for this route: no flight from 30 minutes before to 30 minutes after a scheduled landing or take-off, one to three return flights a week, and a call to the airport before each flight.

**Places to land on the way.** No survey was done, so these are rules and not sites:

| Route | Over land | Longest stretch over water | If the mission has to end there |
|---|---|---|---|
| Tuapejat to Sioban | Most of the way along the coast | A few km | Nearest beach on the list made before the flight |
| Tuapejat to the Pagai islands | South end of Sipora, then the Pagai coast | About 25 km across the strait | First half: turn back to Sipora. Second half: go on |
| Tuapejat to Muara Siberut | North end of Sipora, then the Siberut coast | About 40 km across the strait | The same. No place to land in the middle, so both sides must be within the remaining range at all times |

The distances over water are read from a map. If no land can be reached, the drone ditches away from boats and sends its position.

The study flies at 50 kt (93 km/h), turns at 10 deg/s (25 degrees of bank) and climbs or descends at 500 ft/min. No maker has confirmed these rates. `docs/RESULTS.md` shows what a slower turn costs.

Below 400 ft, mostly over sea and forest, in daylight, one remote pilot.

**Not studied:** rain (K-band radar loses range in heavy rain), sea clutter on a radar 100 m above the water, and how far the radio link reaches at 100 m. The avoidance needs no link. The remote pilot does.

## Other traffic
Near collisions **without** any avoidance, per 100,000 drone flight hours by day, spread over 15,000 km2 (`sim/exposure.py`, `results/exposure.txt`):

| Traffic | Near collisions | Losses of well clear |
|---|---|---|
| Known flights: Susi Air to Rokot, 3 return flights a week, 8 minutes low each way | 0.03 (one aircraft-day behind it, so only the order of size) | 0.7 |
| Each helicopter hour a week below 1,200 ft | 0.8 | 8 |
| A disaster: three helicopters, 3 hours a day each | 53 | 490 |

- **On an ordinary day the sky is almost empty.** The known scheduled flights add almost nothing, because a Caravan is low only near the airport.
- **Helicopters are the danger, and they come when a medical drone is needed most.** After the earthquake and tsunami of 2010 the Red Cross alone flew three helicopters in Mentawai (https://www.liputan6.com/news/read/304855/petugas-menyisir-tiga-dusun). That is the case to design for.
- Flight schedules in September 2026 show one return flight a week and not three (https://www.flightconnections.com/flights-from-pdg-to-rki), so the first row is on the safe side.
- How many helicopter hours there are in a normal week is not known (question 7 in `docs/QUESTIONS.md`).
- These numbers use the behaviour of aircraft that send ADS-B over Java and Bali.
- Needless manoeuvres against real aircraft are as rare as the aircraft. False tracks from the sensor are the bigger source (`docs/SENSORS.md`).

## How much equipment does that traffic ask for?
Years until one near collision, for a service of 750 flight hours a year (`need/stages.py`, `results/stages.txt`):

| Equipment | Known flights only | and one helicopter hour a week | and ten | A disaster that lasts all year | Most helicopter hours a week for one in 100 years (upper end of the interval) |
|---|---|---|---|---|---|
| No avoidance | 4,300 | 150 | 16 | 2 | 1.6 |
| ADS-B In and this software, half of the aircraft send | 8,400 | 300 | 31 | 5 | 3 (3) |
| The same with the camera of the trial | 31,000 | 1,100 | 110 | 18 | 11 (9) |
| The same with an all-round 2 km sensor | 220,000 | 7,900 | 820 | 130 | 82 (47) |

How much helicopter traffic each step can take depends on how much the drone flies and on how many aircraft send ADS-B. The table gives helicopter hours a week times drone hours a year for one near collision in 100 years, at the upper end of the interval. That target is a proposal of this project.

| Equipment | No aircraft sends ADS-B | 20 % send | 50 % send |
|---|---|---|---|
| ADS-B In and this software | 1,200, the same as without any avoidance | 1,400 | 2,200 |
| The same with the camera of the trial | 3,600 | 4,500 | 7,100 |
| The same with an all-round 2 km sensor | 17,000 | 20,000 | 35,000 |

**The share in Mentawai is not known, so the plan uses 20 %.** For a small service (230 flights a year, 80 km each way, 400 hours) that is 3.6, 11 and 50 helicopter hours a week. For a large one (620 flights, 108 km each way, 1,400 hours) it is 1.0, 3.1 and 14.

**$60,000 of radar on each aircraft is not where a service should start.** Proposal:

| Stage | Equipment | Moves on when the product passes | 2023 limits for aircraft without ADS-B (0.30 and 0.50) | SORA level by NMAC ratio, 20 % send |
|---|---|---|---|---|
| 1. First routes | Notice to AirNav, ADS-B In, this software | 1,400 | **Not met:** they are not avoided at all | None (<!--v n = a fifth of the aircraft send ADS-B, no other sensor-->0.804<!--/v-->). Low only if half send (<!--v n = half of the aircraft send ADS-B, no other sensor-->0.513<!--/v-->) |
| 2. More traffic | Stage 1 and a light camera | 4,500 | **Not met:** <!--v n = camera with the spreads of the same trial, all round-->0.279<!--/v--> and <!--v l = camera with the spreads of the same trial, all round-->0.627<!--/v--> | Medium (<!--v n = ADS-B In plus that camera, 20 % of aircraft send ADS-B-->0.222<!--/v-->) |
| 3. Busy areas, or relief flights beside helicopters | Stage 1 and a sensor that sees 2 km all round | 20,000 | Met: <!--v n = sensor 2000 m-->0.040<!--/v--> and <!--v l = sensor 2000 m-->0.240<!--/v--> | Medium (<!--v n = ADS-B In plus 2000 m sensor, 20 % of aircraft send ADS-B-->0.034<!--/v-->) |

- **Only stage 3 meets the 2023 limits for every aircraft.** Stages 1 and 2 are safe enough by the target above only because the sky is almost empty, and not because the equipment is good enough by itself. DGCA would have to accept that argument. If it asks for the 2023 limits from the first day, the start is stage 3, and the radars have to be paid for first.
- An earlier version of this table said that stage 2 meets the limits. That was true only for a mix in which half of the aircraft send ADS-B, and the limits are not made for a mix.
- **On the first day after a disaster nobody can buy and test radars.** So the rule is: stop. Fly again only in time slots or a corridor agreed with the search and rescue coordinator. A drone with the stage 3 sensor may fly beside helicopters only if it was bought, fitted and tested before. That decision has to be made in quiet times.
- A near collision is 500 ft and 100 ft. Most near collisions do not end in a collision.
- **PM 37/2020 asks for detect and avoid from the first day** and does not have stages. Whether stage 1 counts as detect and avoid must be agreed with DGCA before anything is bought.

## If something fails

| Event | Cause flag | What the avoidance software does | What the rest of the drone must do |
|---|---|---|---|
| The aircraft disappears during a manoeuvre | LOST | Does not end the manoeuvre for up to 60 s, keeps the aircraft in the picture for 25 s, says DEGRADED while it is in the way | Go on after the manoeuvre. After three LOST events in ten minutes, turn back or land at the nearest place on the list |
| All sensors silent during a manoeuvre | SILENT, before that LOST | Holds the command for up to 60 s, says DEGRADED | Land at the nearest prepared site after the manoeuvre |
| One of two sensors silent | SILENT | Goes on with the tracks of the other, says DEGRADED | Same, at the end of the leg |
| Sensor silent in cruise | SILENT | Says DEGRADED, starts nothing new without tracks | Descend to the lowest safe height, land at the nearest prepared site |
| Position, airspeed or height unusable | OWN | Says FAIL. Repeats the last command for up to 10 s, with the height kept inside the allowed band, then stops | Autopilot's own procedure for lost navigation |
| Take-off, landing, hover (below 5 m/s airspeed) | OWN | Says FAIL, **does not protect** | A person at each site clears the area and the sky before take-off and landing |
| The lowest allowed height rises above the mission height | HEIGHT | Moves the mission height up into the band, says DEGRADED | Check the route |
| Radio link lost | none | Works on as before | Autopilot's own procedure. An avoidance command comes before it |
| Avoidance program stops | none | Cannot say so | Watchdog in the autopilot, then as "all sensors silent" |
| Avoiding uses too much energy | none | Not known to it | Autopilot keeps a reserve. One manoeuvre: see "How an advisory behaves" in `docs/RESULTS.md` |
| A track is unusable or older than 5 s | TRACK | Leaves it out, says DEGRADED | If it goes on for a minute, treat as "one of two sensors silent" |
| More than eight aircraft | MANY | Uses the first eight, says DEGRADED | Put the most urgent first. Leave the area |

## Approval path under PM 37/2020
PM 37/2020 does not say what counts as good enough detect and avoid, so a number from another standard has to be agreed first. The **operator** (a licensed company, assumed) applies and holds the approval.

| Step | What | Clause (attachment) | Done when |
|---|---|---|---|
| 1 | Talk to DGCA (DKPPU) about the limits and the SORA level | 3.3.2 a, b | Limits agreed in writing |
| 2 | Remote pilot certificate and experience | 4.5 h, 5.2 e | Certificates in hand |
| 3 | Liability insurance for third parties | 4.5 m, 4.6 | Policy in hand |
| 4 | Rules for carrying cargo, commercial or not | 3.8, 3.9 | Allowed cargo agreed |
| 5 | Letter from AirNav for the route | 4.5 l, 4.8 | Letter |
| 6 | Security clearance, if the flight takes pictures | 4.13 a | Letter, or not needed |
| 7 | Apply to DGCA at least 14 working days before | 4.3 | Approval |
| 8 | NOTAM, and notice to AirNav at least 24 hours before each flight | 4.12, 3.12 a | Published |

Flying in steps: (a) over sea with watchers and a real aircraft flown past at a safe height difference, until at most 2 of 61 passes were missed (that shows a true rate below 10 % with 95 % confidence; the study still meets the limits with 10 % never seen, also with 1,500 m of range and false tracks, and with 20 % for the ideal sensor); (b) with a notice only, until 100 hours without an unexplained manoeuvre or missed aircraft; (c) regular service. The numbers are proposals of this project.

Source: https://peraturan.bpk.go.id/Download/141495/PM_37_TAHUN_2020.pdf. This list is a student's reading, not legal advice.
