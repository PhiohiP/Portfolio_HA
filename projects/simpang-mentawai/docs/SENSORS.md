# Sensors: assumed and real

The study needs aircraft seen at about 2 km **all round**, with height known well enough. No single light product that does this was found.

## Products

| Product | Sees a small aircraft at | Field of view | Accuracy | Weight, power, price | Source |
|---|---|---|---|---|---|
| EchoFlight radar | more than 2 km (Cessna) | 120 by 80 deg | better than 1 deg in bearing, 1.5 deg in elevation; 3.25 m in range | 817 g, 45 W (an older sheet says under 40 W), about $20,000 | Data sheets [1](https://www.echodyne.com/media/z5rmeqid/ts-echoflight-echodyne_6ap.pdf) and [2](https://www.echodyne.com/media/ec0jv5tp/ts-echoflight-echodyne.pdf); price from the ASSURE Task 5 survey |
| Casia X, cameras | 1,200 m on average, 1,900 m at most | all round | see the trial below | about 2.4 kg | Maker, uAvionix |
| Casia G, cameras on the ground | 2,126 m on average, 3,024 m at most | all round | not published | 4 kg, 65 W, $19,995 | Maker, uAvionix |
| ADS-B In receiver | tens of km | all round | position from the other aircraft | about 20 g | any |

## One flight trial that measured both kinds
Transport Canada and the National Research Council flew a radar and a camera past real aircraft ("Airborne Detect and Avoid Flight Trials 2022/2023", [report](https://uavionix.com/wp-content/uploads/2025/06/NRC-Canada-Camera-and-Radar-Comparison-Report.pdf)). **The copy used here is published by uAvionix, which sells the camera in it.** The report gives the spreads as "±" and does not say whether that is one standard deviation. Here it is taken as one.

| Measured | Radar | Camera (Casia X) |
|---|---|---|
| Aircraft detected | 74.3 % | 96.6 % |
| Range at detection | 1,990 ± 1,019 m | 1,441 ± 456 m |
| False detections | 2,812 in 49 passes | none in 77 passes |
| Error in range | ± 12 m | 144 ± 225 m |
| Error in bearing | 0.8 ± 0.6 deg | 1.3 ± 8.9 deg |
| Error in elevation | -2.8 ± 8.6 deg | -2.2 ± 2 deg |

An elevation error of 8.6 degrees is 300 m of height at 2 km, so the software can hardly use height with that radar.

## What the study says

| Set-up | NMAC ratio (limit 0.30) | Well clear ratio (limit 0.50) | 2023 limits |
|---|---|---|---|
| one small radar, data sheet, 120 deg forward | <!--v nmac = one small radar, data sheet, 120 deg forward-->0.483 (0.432 to 0.535)<!--/v--> | <!--v lowc = one small radar, data sheet, 120 deg forward-->0.572 (0.544 to 0.613)<!--/v--> | <!--v word = one small radar, data sheet, 120 deg forward-->fails<!--/v--> |
| three small radars, data sheet, all round | <!--v nmac = three small radars, data sheet, all round-->0.039 (0.021 to 0.074)<!--/v--> | <!--v lowc = three small radars, data sheet, all round-->0.238 (0.197 to 0.286)<!--/v--> | <!--v word = three small radars, data sheet, all round-->meets<!--/v--> |
| those three radars, 5 % never seen, 5 false tracks an hour | <!--v nmac = the same radars, 5 % never seen, 5 false tracks an hour-->0.093 (0.075 to 0.126)<!--/v--> | <!--v lowc = the same radars, 5 % never seen, 5 false tracks an hour-->0.273 (0.229 to 0.320)<!--/v--> | <!--v word = the same radars, 5 % never seen, 5 false tracks an hour-->meets<!--/v--> |
| those three radars, 10 % never seen, 5 false tracks an hour | <!--v nmac = the same radars, 10 % never seen, 5 false tracks an hour-->0.132 (0.103 to 0.162)<!--/v--> | <!--v lowc = the same radars, 10 % never seen, 5 false tracks an hour-->0.313 (0.272 to 0.356)<!--/v--> | <!--v word = the same radars, 10 % never seen, 5 false tracks an hour-->meets<!--/v--> |
| the same, and 1,500 m of range in rain | <!--v nmac = the same radars, 10 % never seen, 5 false tracks an hour, range 1500 m in rain-->0.168 (0.132 to 0.235)<!--/v--> | <!--v lowc = the same radars, 10 % never seen, 5 false tracks an hour, range 1500 m in rain-->0.422 (0.373 to 0.482)<!--/v--> | <!--v word = the same radars, 10 % never seen, 5 false tracks an hour, range 1500 m in rain-->meets<!--/v--> |
| radar with the spreads of a Canadian trial, all round | <!--v nmac = radar with the spreads of a Canadian trial, all round-->0.513 (0.458 to 0.569)<!--/v--> | <!--v lowc = radar with the spreads of a Canadian trial, all round-->0.714 (0.688 to 0.746)<!--/v--> | <!--v word = radar with the spreads of a Canadian trial, all round-->fails<!--/v--> |
| that radar, nothing missed | <!--v nmac = the same, nothing missed-->0.342 (0.298 to 0.410)<!--/v--> | <!--v lowc = the same, nothing missed-->0.615 (0.582 to 0.661)<!--/v--> | <!--v word = the same, nothing missed-->fails<!--/v--> |
| that radar, nothing missed, elevation error 1.5 deg | <!--v nmac = the same, nothing missed, elevation error 1.5 deg-->0.147 (0.111 to 0.177)<!--/v--> | <!--v lowc = the same, nothing missed, elevation error 1.5 deg-->0.399 (0.364 to 0.452)<!--/v--> | <!--v word = the same, nothing missed, elevation error 1.5 deg-->meets<!--/v--> |
| that radar, nothing missed, range always 1,990 m | <!--v nmac = the same, nothing missed, range always 1990 m-->0.277 (0.234 to 0.337)<!--/v--> | <!--v lowc = the same, nothing missed, range always 1990 m-->0.533 (0.502 to 0.574)<!--/v--> | <!--v word = the same, nothing missed, range always 1990 m-->fails<!--/v--> |
| that radar as in the trial, with one false track a minute | <!--v nmac = the same as in the trial, and one ghost track a minute-->0.430 (0.366 to 0.505)<!--/v--> | <!--v lowc = the same as in the trial, and one ghost track a minute-->0.625 (0.607 to 0.651)<!--/v--> | <!--v word = the same as in the trial, and one ghost track a minute-->fails<!--/v--> |
| camera with the spreads of the same trial, all round | <!--v nmac = camera with the spreads of the same trial, all round-->0.279 (0.228 to 0.334)<!--/v--> | <!--v lowc = camera with the spreads of the same trial, all round-->0.627 (0.594 to 0.675)<!--/v--> | <!--v word = camera with the spreads of the same trial, all round-->fails<!--/v--> |
| the same camera, the errors change slowly | <!--v nmac = the same camera, the errors change slowly-->0.255 (0.196 to 0.311)<!--/v--> | <!--v lowc = the same camera, the errors change slowly-->0.619 (0.584 to 0.663)<!--/v--> | <!--v word = the same camera, the errors change slowly-->fails<!--/v--> |
| the same camera, bearing error 1 deg | <!--v nmac = the same camera, bearing error 1 deg-->0.226 (0.184 to 0.293)<!--/v--> | <!--v lowc = the same camera, bearing error 1 deg-->0.568 (0.537 to 0.615)<!--/v--> | <!--v word = the same camera, bearing error 1 deg-->fails<!--/v--> |
| ADS-B In plus that camera, 50 % of aircraft send ADS-B | <!--v nmac = ADS-B In plus that camera, 50 % of aircraft send ADS-B-->0.140 (0.107 to 0.169)<!--/v--> | <!--v lowc = ADS-B In plus that camera, 50 % of aircraft send ADS-B-->0.365 (0.338 to 0.414)<!--/v--> | <!--v word = ADS-B In plus that camera, 50 % of aircraft send ADS-B-->no single limit applies<!--/v--> |
| acoustic array, 1200 m | <!--v nmac = acoustic array, 1200 m-->0.187 (0.139 to 0.231)<!--/v--> | <!--v lowc = acoustic array, 1200 m-->0.665 (0.626 to 0.712)<!--/v--> | <!--v word = acoustic array, 1200 m-->fails<!--/v--> |

- **Three small radars that reach their data sheets on every pass are enough.** They weigh 2.5 kg, need 135 W and cost about $60,000. That fits the payload of the example drone, and the route closes with the range loss included (`docs/OPERATION.md`). The price is a real obstacle.
- **The worst three-radar set that still passes** in this study misses 10 % of the aircraft, gives 5 false tracks an hour and sees only 1,500 m because of rain. That is a specification a buyer can test against. No flight test shows a set that reaches it.
- **The radar of the trial is not enough.** The rows change one thing at a time. The elevation error hurts most: with 1.5 degrees and nothing missed, both limits are met, even with a range that changes from pass to pass. Repairing only the missed aircraft is not enough, and a fixed range on top of that is not either. The row with false tracks looks better than the one without: turning away from nothing also moves the drone out of the way of aircraft it does not see. That is luck, not protection.
- **The camera** misses few aircraft and gives no false tracks, but alone it does not meet the well clear limit: its range is short and its bearing scatters. It is light enough to carry. With ADS-B In beside it, when half of the aircraft send, both ratios fall by about 40 to 50 %. No single limit applies to that mix. The whole published spread is used as new noise every second. A row with slowly changing errors is given, because nobody published which it is.
- **False tracks.** At one a minute the drone would turn away needlessly many times an hour:

| False tracks an hour | Needless manoeuvres an hour, assumed sensor | the same, radar of the trial |
|---|---|---|
| 60 | 12.2 | 14.0 |
| 30 | 6.4 | 8.1 |
| 6 | 1.3 | 1.8 |
| 1 | 0.3 | 0.4 |

For at most one needless manoeuvre on a one-hour delivery, the sensor may give at most 3 to 5 false tracks an hour that live long enough to count (three seconds in a row, `sim/ghosts.py`). The trial counted 57 false *detections* a pass. How many of them would last three seconds is not published.

These rows are models with published numbers put in. They are not tests of the products.

## The assumed sensor
Bearing and elevation 1.5 degrees, range 3 %, 90 % detection per second inside 2 km, nothing outside, no missed aircraft and no false tracks. It is a little worse than the data sheet of three EchoFlight units and clearly better than what the trial measured. What else is kind about it is in `docs/ASSUMPTIONS.md` A6.

## What to measure first in flight
How often an aircraft is missed, the elevation error, how much the range changes, and false tracks per hour. The rows above say how much each one matters.
