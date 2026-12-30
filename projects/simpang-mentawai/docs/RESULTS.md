# Results

Written by `sim/tables.py` from `results/risk.json`. Do not edit by hand.

A **risk ratio** is the chance of an event with the software divided by the chance without it. NMAC, a near collision, is 500 ft and 100 ft. Loss of well clear is 2000 ft and 250 ft. Limits (ASTM F3442, 2023 edition, from public reports): NMAC 0.18 and well clear 0.40 with ADS-B, 0.30 and 0.50 with a sensor. "Meets" and "fails" use the whole interval, so "unclear" means more recordings are needed. SORA medium asks for an NMAC ratio of at most 0.33, low for 0.66.

**Traffic:** 40 days of recordings that were not simulated before this version was frozen. The rows "both sets" add the 68 days used for versions 0.3 and 0.4.

**Conditions of every row unless it says otherwise:** wind 5 m/s with gusts, 1 s from decision to manoeuvre, the assumed sensor of `docs/SENSORS.md`, all-round view, drone at 50 kt that turns at 10 deg/s. The allowed heights are 18 to 122 m over flat ground, and the mission flies at 100 m. The recording covers about 75 % of the simulated seconds. The rest is flown on in a straight line. A false alarm is a manoeuvre against an aircraft that would have stayed well clear.

**Intervals:** encounters that use the same aircraft on the same day are drawn together (BCa bootstrap, 5,000 draws; with two aircraft both are drawn). Differences between two rules have percentile intervals from the same draws.

## Main cases

| Case | NMAC ratio (95 %) | Loss of well clear ratio (95 %) | False alarms | Limits | SORA level met by NMAC ratio |
|---|---|---|---|---|---|
| ADS-B In | 0.006 (0.003 to 0.011) | 0.098 (0.074 to 0.146) | 10 % | meets | medium |
| sensor 1500 m | 0.073 (0.045 to 0.116) | 0.368 (0.320 to 0.434) | 12 % | meets | medium |
| sensor 2000 m | 0.040 (0.015 to 0.071) | 0.240 (0.197 to 0.292) | 16 % | meets | medium |
| sensor 2500 m | 0.031 (0.011 to 0.068) | 0.220 (0.183 to 0.268) | 18 % | meets | medium |
| sensor 3000 m | 0.026 (0.011 to 0.051) | 0.215 (0.183 to 0.263) | 18 % | meets | medium |
| ADS-B In, both sets | 0.010 (0.003 to 0.027) | 0.120 (0.101 to 0.153) | 11 % | meets | medium |
| sensor 2000 m, both sets | 0.043 (0.026 to 0.087) | 0.248 (0.216 to 0.293) | 17 % | meets | medium |
| ADS-B In, within 5.5 km of airports | 0.006 (0.003 to 0.010) | 0.124 (0.110 to 0.142) | 13 % | meets | medium |
| sensor 2000 m, within 5.5 km of airports | 0.046 (0.026 to 0.078) | 0.252 (0.227 to 0.286) | 19 % | meets | medium |
| ADS-B In, two aircraft at once | 0.011 (0.003 to 0.025) | 0.100 (0.073 to 0.155) | 19 % | meets | medium |
| sensor 2000 m, two aircraft at once | 0.049 (0.024 to 0.146) | 0.248 (0.202 to 0.313) | 29 % | meets | medium |
| ADS-B In, United States model | 0.011 (0.006 to 0.021) | 0.144 (0.136 to 0.152) | 12 % | meets | medium |
| sensor 1500 m, United States model | 0.127 (0.108 to 0.150) | 0.424 (0.413 to 0.435) | 14 % | meets | medium |
| sensor 2000 m, United States model | 0.075 (0.062 to 0.093) | 0.309 (0.299 to 0.319) | 17 % | meets | medium |

### How much data is behind this

| Case | Aircraft-days with a near collision, without and with the software | Effective number, without and with | Share of the three largest, without and with | NMAC ratio when all days of one aircraft are drawn together | the same, well clear |
|---|---|---|---|---|---|
| ADS-B In | 33 and 6 | 9 and 6 | 47 % and 50 % | 0.006 (0.002 to 0.012), 21 aircraft | 0.098 (0.069 to 0.127) |
| sensor 1500 m | 33 and 15 | 9 and 9 | 47 % and 49 % | 0.073 (0.041 to 0.126), 21 aircraft | 0.368 (0.311 to 0.417) |
| sensor 2000 m | 33 and 15 | 9 and 9 | 47 % and 52 % | 0.040 (0.013 to 0.083), 21 aircraft | 0.240 (0.197 to 0.279) |
| sensor 2500 m | 33 and 13 | 9 and 6 | 47 % and 62 % | 0.031 (0.007 to 0.075), 21 aircraft | 0.220 (0.181 to 0.256) |
| sensor 3000 m | 33 and 11 | 9 and 8 | 47 % and 50 % | 0.026 (0.009 to 0.056), 21 aircraft | 0.215 (0.177 to 0.252) |

Aircraft-days weigh very differently, so the effective number (Kish) is much smaller than the count. With so few, the NMAC intervals themselves are rough. The rows "both sets" have more data, but 68 of their days were used to score versions 0.3 and 0.4.

### Helicopters and fixed-wing aircraft

| Case | Kind | Share of near collisions without the software | NMAC ratio | Loss of well clear ratio | Limits for this kind |
|---|---|---|---|---|---|
| ADS-B In | helicopter | 99.0 % | 0.006 (0.002 to 0.011), 31 aircraft-days | 0.098 (0.073 to 0.146) | meets |
| ADS-B In | fixed wing | 1.0 % | too few, 2 aircraft-days | 0.107 (0.062 to 0.177) |  |
| sensor 1500 m | helicopter | 99.0 % | 0.071 (0.044 to 0.116), 31 aircraft-days | 0.368 (0.319 to 0.435) | meets |
| sensor 1500 m | fixed wing | 1.0 % | too few, 2 aircraft-days | 0.356 (0.215 to 0.506) |  |
| sensor 2000 m | helicopter | 99.0 % | 0.040 (0.016 to 0.072), 31 aircraft-days | 0.239 (0.197 to 0.294) | meets |
| sensor 2000 m | fixed wing | 1.0 % | too few, 2 aircraft-days | 0.275 (0.153 to 0.471) |  |
| sensor 2500 m | helicopter | 99.0 % | 0.032 (0.011 to 0.070), 31 aircraft-days | 0.217 (0.181 to 0.269) | meets |
| sensor 2500 m | fixed wing | 1.0 % | too few, 2 aircraft-days | 0.285 (0.134 to 0.476) |  |
| sensor 3000 m | helicopter | 99.0 % | 0.025 (0.011 to 0.051), 31 aircraft-days | 0.212 (0.179 to 0.261) | meets |
| sensor 3000 m | fixed wing | 1.0 % | too few, 2 aircraft-days | 0.312 (0.143 to 0.513) |  |
| ADS-B In, both sets | helicopter | 99.3 % | 0.009 (0.002 to 0.026), 81 aircraft-days | 0.121 (0.101 to 0.153) | meets |
| ADS-B In, both sets | fixed wing | 0.7 % | 0.100 (0.000 to 0.667), 7 aircraft-days | 0.108 (0.052 to 0.203) | **unclear** |
| sensor 2000 m, both sets | helicopter | 99.3 % | 0.042 (0.025 to 0.087), 81 aircraft-days | 0.248 (0.217 to 0.295) | meets |
| sensor 2000 m, both sets | fixed wing | 0.7 % | 0.100 (0.000 to 0.667), 7 aircraft-days | 0.233 (0.154 to 0.321) | **unclear** |
| ADS-B In, within 5.5 km of airports | helicopter | 88.7 % | 0.004 (0.001 to 0.008), 75 aircraft-days | 0.118 (0.102 to 0.138) | meets |
| ADS-B In, within 5.5 km of airports | fixed wing | 11.3 % | 0.016 (0.000 to 0.045), 24 aircraft-days | 0.144 (0.115 to 0.181) | meets |
| sensor 2000 m, within 5.5 km of airports | helicopter | 88.7 % | 0.027 (0.014 to 0.051), 75 aircraft-days | 0.241 (0.214 to 0.281) | meets |
| sensor 2000 m, within 5.5 km of airports | fixed wing | 11.3 % | 0.196 (0.095 to 0.352), 24 aircraft-days | 0.286 (0.238 to 0.360) | **unclear** |

**Near airports, fixed-wing aircraft are the weak point.** With the 2 km sensor their NMAC ratio may lie above the 0.30 limit at the upper end of the interval. They come fast and descend. A route should stay away from an airport while it has flights (`docs/OPERATION.md`).

## With a pilot who has to act

| Case | NMAC ratio (95 %) | Loss of well clear ratio (95 %) | False alarms | Limits | SORA level met by NMAC ratio |
|---|---|---|---|---|---|
| ADS-B In, 8 s until the manoeuvre | 0.051 (0.031 to 0.080) | 0.275 (0.234 to 0.348) | 10 % | meets | medium |
| sensor 3000 m, 8 s until the manoeuvre | 0.137 (0.102 to 0.206) | 0.413 (0.369 to 0.474) | 18 % | meets | medium |
| sensor 3000 m, 8 s until the manoeuvre, United States model | 0.166 (0.143 to 0.195) | 0.443 (0.431 to 0.454) | 19 % | meets | medium |

## Against other ways to choose the manoeuvre

The same encounters, tracks, start and end of each advisory. Only the choice of manoeuvre differs (`sim/baseline.cpp`). DAIDALUS is a guidance tool for a pilot. Here it is flown by a simple rule of this project: take the free heading on the side that DAIDALUS prefers, hold it while it is free, and change only when a new one has been asked for twice. The last row takes the nearest free heading on either side, at once. Another rule could do better. "Without the turning paths" is this software when it assumes that aircraft fly straight on.

| Case | NMAC ratio | Loss of well clear ratio | This software minus this rule, NMAC | the same, well clear | Command changes | Side deviation, median |
|---|---|---|---|---|---|---|
| ADS-B In: this software | 0.003 (0.000 to 0.018) | 0.108 (0.082 to 0.154) |  |  | 2.7 | 296 m |
| ADS-B In: this software without the turning paths | 0.028 (0.005 to 0.117) | 0.161 (0.124 to 0.221) | -0.025 (-0.065 to 0.000) | -0.053 (-0.076 to -0.018) | 2.7 | 256 m |
| ADS-B In: this software, but with no option free it takes the latest conflict and not the most room | 0.167 (0.090 to 0.289) | 0.191 (0.155 to 0.231) | -0.164 (-0.250 to -0.066) | -0.083 (-0.101 to -0.057) | 2.7 | 246 m |
| ADS-B In: this software, but the turn never changes side | 0.006 (0.000 to 0.018) | 0.115 (0.086 to 0.166) | -0.003 (-0.013 to 0.009) | -0.007 (-0.015 to -0.001) | 2.6 | 316 m |
| ADS-B In: descend to the lowest height | 0.049 (0.013 to 0.128) | 0.345 (0.228 to 0.481) | -0.046 (-0.116 to -0.009) | -0.237 (-0.359 to -0.142) | 1.0 | 0 m |
| ADS-B In: turn away from the nearest | 0.070 (0.028 to 0.126) | 0.296 (0.261 to 0.336) | -0.067 (-0.111 to -0.018) | -0.188 (-0.226 to -0.150) | 6.5 | 640 m |
| ADS-B In: velocity obstacle | 0.177 (0.106 to 0.262) | 0.307 (0.263 to 0.349) | -0.174 (-0.241 to -0.087) | -0.199 (-0.243 to -0.146) | 3.9 | 622 m |
| ADS-B In: NASA DAIDALUS 2.0.4, its preferred side | 0.028 (0.010 to 0.077) | 0.216 (0.168 to 0.261) | -0.025 (-0.052 to -0.006) | -0.108 (-0.147 to -0.056) | 4.3 | 638 m |
| ADS-B In: NASA DAIDALUS 2.0.4, nearest side, no wait | 0.016 (0.003 to 0.059) | 0.199 (0.156 to 0.242) | -0.012 (-0.031 to 0.000) | -0.091 (-0.125 to -0.047) | 6.8 | 632 m |
| ADS-B In: the same, but this software chooses when DAIDALUS has no free heading | 0.012 (0.000 to 0.054) | 0.186 (0.146 to 0.223) | -0.009 (-0.026 to 0.000) | -0.078 (-0.107 to -0.043) | 5.6 | 574 m |
| sensor 2000 m: this software | 0.016 (0.002 to 0.056) | 0.250 (0.211 to 0.301) |  |  | 2.3 | 397 m |
| sensor 2000 m: this software without the turning paths | 0.043 (0.022 to 0.089) | 0.301 (0.255 to 0.354) | -0.028 (-0.046 to 0.000) | -0.050 (-0.080 to -0.008) | 2.3 | 340 m |
| sensor 2000 m: this software, but with no option free it takes the latest conflict and not the most room | 0.202 (0.165 to 0.262) | 0.370 (0.335 to 0.421) | -0.187 (-0.233 to -0.141) | -0.119 (-0.146 to -0.093) | 2.4 | 296 m |
| sensor 2000 m: this software, but the turn never changes side | 0.019 (0.005 to 0.058) | 0.255 (0.216 to 0.306) | -0.003 (-0.008 to 0.000) | -0.004 (-0.008 to 0.001) | 2.2 | 422 m |
| sensor 2000 m: descend to the lowest height | 0.105 (0.039 to 0.243) | 0.496 (0.391 to 0.628) | -0.089 (-0.208 to -0.023) | -0.246 (-0.348 to -0.165) | 1.1 | 0 m |
| sensor 2000 m: turn away from the nearest | 0.113 (0.065 to 0.179) | 0.443 (0.411 to 0.486) | -0.098 (-0.155 to -0.052) | -0.193 (-0.241 to -0.146) | 6.7 | 540 m |
| sensor 2000 m: velocity obstacle | 0.288 (0.198 to 0.407) | 0.489 (0.447 to 0.527) | -0.272 (-0.375 to -0.177) | -0.239 (-0.282 to -0.187) | 3.1 | 478 m |
| sensor 2000 m: NASA DAIDALUS 2.0.4, its preferred side | 0.043 (0.011 to 0.089) | 0.396 (0.350 to 0.438) | -0.027 (-0.063 to 0.006) | -0.146 (-0.187 to -0.096) | 3.7 | 445 m |
| sensor 2000 m: NASA DAIDALUS 2.0.4, nearest side, no wait | 0.064 (0.029 to 0.112) | 0.362 (0.313 to 0.404) | -0.049 (-0.085 to -0.011) | -0.111 (-0.148 to -0.065) | 6.4 | 452 m |
| sensor 2000 m: the same, but this software chooses when DAIDALUS has no free heading | 0.058 (0.028 to 0.103) | 0.348 (0.303 to 0.389) | -0.043 (-0.074 to -0.004) | -0.097 (-0.132 to -0.053) | 5.5 | 425 m |
| ADS-B In, all main encounters: NASA DAIDALUS 2.0.4, nearest side, no wait | 0.030 (0.014 to 0.052) | 0.197 (0.149 to 0.249) | -0.024 (-0.042 to -0.001) | -0.099 (-0.126 to -0.061) | 6.8 | 619 m |
| sensor 2000 m, all main encounters: NASA DAIDALUS 2.0.4, nearest side, no wait | 0.095 (0.052 to 0.145) | 0.364 (0.311 to 0.415) | -0.055 (-0.099 to 0.018) | -0.123 (-0.158 to -0.075) | 6.4 | 450 m |

A negative difference is in favour of this software. When the interval includes 0 the two are not told apart.

## How an advisory behaves

| Case | No option kept clear at some moment | Turn changed side | Command jumped by 90 degrees or more | Lowest to highest or back | Sent to the lowest height at some moment | First command when head-on: right, left, straight | Commands per advisory | Length, median and 95 % | Side deviation, median and 95 % |
|---|---|---|---|---|---|---|---|---|---|
| ADS-B In | 42 % | 13 % | 8 % | 0.6 % | 85 % | 32 %, 6 %, 62 % | 2.7 | 30 s, 69 s | 307 m, 1243 m |
| sensor 1500 m | 81 % | 10 % | 6 % | 2.8 % | 84 % | 40 %, 33 %, 27 % | 1.8 | 22 s, 63 s | 425 m, 1147 m |
| sensor 2000 m | 67 % | 13 % | 9 % | 2.2 % | 87 % | 42 %, 26 %, 33 % | 2.2 | 22 s, 65 s | 364 m, 1175 m |
| sensor 2500 m | 59 % | 14 % | 11 % | 1.7 % | 87 % | 38 %, 17 %, 45 % | 2.5 | 23 s, 66 s | 331 m, 1182 m |
| sensor 3000 m | 55 % | 15 % | 12 % | 1.2 % | 86 % | 35 %, 13 %, 51 % | 2.6 | 23 s, 66 s | 310 m, 1187 m |
| ADS-B In, both sets | 43 % | 14 % | 9 % | 0.4 % | 76 % | 41 %, 6 %, 53 % | 3.0 | 29 s, 70 s | 394 m, 1353 m |
| sensor 2000 m, both sets | 67 % | 13 % | 9 % | 2.6 % | 81 % | 43 %, 27 %, 30 % | 2.4 | 22 s, 65 s | 398 m, 1258 m |
| ADS-B In, within 5.5 km of airports | 47 % | 16 % | 9 % | 0.4 % | 70 % | 46 %, 7 %, 48 % | 3.2 | 31 s, 76 s | 468 m, 1449 m |
| sensor 2000 m, within 5.5 km of airports | 71 % | 16 % | 11 % | 2.1 % | 74 % | 47 %, 25 %, 28 % | 2.7 | 25 s, 71 s | 446 m, 1377 m |
| ADS-B In, two aircraft at once | 45 % | 17 % | 10 % | 0.6 % | 87 % | 31 %, 13 %, 57 % | 3.0 | 31 s, 73 s | 362 m, 1319 m |
| sensor 2000 m, two aircraft at once | 71 % | 17 % | 11 % | 3.0 % | 89 % | 36 %, 28 %, 35 % | 2.6 | 25 s, 70 s | 402 m, 1243 m |
| ADS-B In, United States model | 48 % | 14 % | 11 % | 1.1 % | 70 % | 43 %, 8 %, 49 % | 3.0 | 31 s, 74 s | 402 m, 1463 m |
| sensor 1500 m, United States model | 79 % | 10 % | 6 % | 3.0 % | 71 % | 44 %, 29 %, 27 % | 1.9 | 24 s, 66 s | 425 m, 1285 m |
| sensor 2000 m, United States model | 69 % | 12 % | 9 % | 3.4 % | 75 % | 46 %, 23 %, 31 % | 2.3 | 25 s, 68 s | 413 m, 1339 m |

Shares of advisories. "No option kept clear" means that every heading and height was predicted to come inside the volume enlarged by 25 % if the aircraft flies on or turns to its worst side. It is usual with a 2 km sensor, because the aircraft is seen late. The software then makes the most room.

### What happens when no option keeps clear

| Case | Seconds in that state, median and 95 % | Lowest predicted distance as a share of the enlarged volume, median and lowest 5 % | Share of the remaining near collisions that pass through it | Share of the remaining losses of well clear |
|---|---|---|---|---|
| ADS-B In | 10 s, 47 s | 0.84, 0.48 | 100 % | 93 % |
| sensor 1500 m | 10 s, 42 s | 0.77, 0.37 | 100 % | 99 % |
| sensor 2000 m | 8 s, 41 s | 0.80, 0.41 | 100 % | 99 % |
| sensor 2500 m | 7 s, 42 s | 0.82, 0.44 | 100 % | 97 % |
| sensor 3000 m | 7 s, 41 s | 0.83, 0.47 | 100 % | 98 % |
| ADS-B In, both sets | 10 s, 48 s | 0.85, 0.49 | 100 % | 94 % |
| sensor 2000 m, both sets | 8 s, 42 s | 0.80, 0.40 | 100 % | 99 % |
| ADS-B In, within 5.5 km of airports | 10 s, 44 s | 0.85, 0.51 | 100 % | 97 % |
| sensor 2000 m, within 5.5 km of airports | 9 s, 41 s | 0.80, 0.42 | 100 % | 99 % |
| ADS-B In, two aircraft at once | 10 s, 49 s | 0.84, 0.47 | 100 % | 95 % |
| sensor 2000 m, two aircraft at once | 8 s, 43 s | 0.79, 0.40 | 100 % | 99 % |
| ADS-B In, United States model | 11 s, 54 s | 0.81, 0.41 | 100 % | 97 % |
| sensor 1500 m, United States model | 11 s, 41 s | 0.75, 0.31 | 100 % | 99 % |
| sensor 2000 m, United States model | 9 s, 44 s | 0.76, 0.34 | 100 % | 99 % |

The true well-clear volume is at 0.80 on this scale. Nearly all that goes wrong goes through this state: the software sees it coming and cannot prevent it. An earlier warning needs range. With perfect tracks, 7 s to build a track, start and react, and the best single turn, a head-on aircraft must appear at 1.7 km when it flies at 60 kt, 2.4 km at 100 kt and 3.2 km at 140 kt to keep the enlarged volume clear.

## What if the assumptions are off

| Case | NMAC ratio (95 %) | Loss of well clear ratio (95 %) | False alarms | Limits | SORA level met by NMAC ratio |
|---|---|---|---|---|---|
| sensor 2000 m, angle errors 3 deg instead of 1.5 | 0.059 (0.032 to 0.105) | 0.327 (0.287 to 0.374) | 21 % | meets | medium |
| sensor 2000 m, 60 % detection per second instead of 90 % | 0.088 (0.053 to 0.152) | 0.355 (0.315 to 0.414) | 18 % | meets | medium |
| sensor 2000 m, detection falls off over the outer half | 0.107 (0.076 to 0.176) | 0.431 (0.387 to 0.491) | 16 % | meets | medium |
| sensor 2000 m, range error 10 % instead of 3 % | 0.046 (0.029 to 0.080) | 0.257 (0.210 to 0.314) | 22 % | meets | medium |
| sensor 2000 m, tracker memory 20 s instead of 9 s | 0.126 (0.091 to 0.185) | 0.309 (0.267 to 0.370) | 15 % | meets | medium |
| sensor 2000 m, 5 % of the aircraft never seen | 0.098 (0.077 to 0.130) | 0.279 (0.234 to 0.328) | 15 % | meets | medium |
| sensor 2000 m, 10 % of the aircraft never seen | 0.138 (0.115 to 0.164) | 0.318 (0.273 to 0.364) | 15 % | meets | medium |
| sensor 2000 m, 20 % of the aircraft never seen | 0.230 (0.196 to 0.276) | 0.391 (0.353 to 0.434) | 13 % | meets | medium |
| sensor 2000 m, half of the error variance changes slowly | 0.035 (0.021 to 0.066) | 0.265 (0.227 to 0.325) | 15 % | meets | medium |
| sensor 2000 m, 90 % of the error variance changes slowly | 0.054 (0.037 to 0.086) | 0.289 (0.249 to 0.347) | 13 % | meets | medium |
| sensor 2000 m, tracker claims half its climb rate error | 0.052 (0.025 to 0.110) | 0.267 (0.225 to 0.316) | 19 % | meets | medium |
| sensor 2000 m, tracker claims twice its climb rate error | 0.034 (0.013 to 0.062) | 0.232 (0.184 to 0.288) | 14 % | meets | medium |
| sensor 2000 m, 2 s delay instead of 1 s | 0.045 (0.021 to 0.088) | 0.273 (0.228 to 0.331) | 16 % | meets | medium |
| sensor 2000 m, 3 s delay | 0.074 (0.042 to 0.153) | 0.308 (0.264 to 0.366) | 16 % | meets | medium |
| sensor 2000 m, no wind instead of 5 m/s | 0.038 (0.018 to 0.095) | 0.240 (0.195 to 0.294) | 16 % | meets | medium |
| sensor 2000 m, wind 10 m/s | 0.044 (0.028 to 0.069) | 0.240 (0.197 to 0.295) | 16 % | meets | medium |
| sensor 2000 m, drone turns 6 deg/s instead of 10 | 0.075 (0.039 to 0.166) | 0.299 (0.248 to 0.364) | 16 % | meets | medium |
| sensor 2000 m, drone turns 3 deg/s | 0.162 (0.114 to 0.231) | 0.400 (0.338 to 0.489) | 16 % | meets | medium |
| sensor 2000 m, lowest allowed height 60 m instead of 18 m | 0.059 (0.037 to 0.096) | 0.295 (0.258 to 0.344) | 16 % | meets | medium |
| sensor 2000 m, lowest allowed height 80 m | 0.093 (0.059 to 0.142) | 0.364 (0.321 to 0.403) | 16 % | meets | medium |
| sensor 2000 m, the other pilot turns right at 1 km | 0.064 (0.029 to 0.151) | 0.291 (0.254 to 0.347) | 18 % | meets | medium |
| sensor 2000 m, traffic height reads 27 m high | 0.019 (0.007 to 0.040) | 0.452 (0.412 to 0.488) | 9 % | meets | medium |
| sensor 2000 m, traffic height reads 27 m low | 0.133 (0.092 to 0.206) | 0.229 (0.182 to 0.290) | 25 % | meets | medium |
| ADS-B In, traffic height reads 27 m high | 0.004 (0.001 to 0.015) | 0.292 (0.259 to 0.321) | 5 % | meets | medium |
| ADS-B In, traffic height reads 27 m low | 0.046 (0.024 to 0.073) | 0.111 (0.083 to 0.161) | 18 % | meets | medium |
| ADS-B In, wind 10 m/s | 0.017 (0.007 to 0.032) | 0.099 (0.075 to 0.145) | 10 % | meets | medium |
| ADS-B In, lowest allowed height 80 m | 0.020 (0.010 to 0.030) | 0.212 (0.182 to 0.242) | 10 % | meets | medium |

## When something fails

In the rows "send ADS-B" each aircraft is seen by ADS-B or by the other sensor. In the two rows "under two numbers" both see it at the same time.

| Case | NMAC ratio (95 %) | Loss of well clear ratio (95 %) | False alarms | Limits | SORA level met by NMAC ratio |
|---|---|---|---|---|---|
| sensor 2000 m, goes silent 10 s after the first command | 0.151 (0.091 to 0.242) | 0.269 (0.228 to 0.321) | 16 % | meets | medium |
| sensor 2000 m, goes silent 3 s after | 0.176 (0.127 to 0.275) | 0.300 (0.255 to 0.362) | 16 % | meets | medium |
| sensor 2000 m, loses the aircraft 10 s after the first command | 0.163 (0.097 to 0.257) | 0.291 (0.253 to 0.338) | 16 % | meets | medium |
| sensor 2000 m, loses the aircraft 3 s after | 0.181 (0.131 to 0.285) | 0.308 (0.264 to 0.368) | 16 % | meets | medium |
| sensor 2000 m, two aircraft 400 m apart | 0.043 (0.024 to 0.107) | 0.197 (0.139 to 0.259) | 23 % | meets | medium |
| sensor 2000 m, two aircraft 400 m apart, one of them lost after 3 s | 0.048 (0.026 to 0.072) | 0.223 (0.163 to 0.287) | 23 % | meets | medium |
| sensor 2000 m, two aircraft 1000 m apart | 0.080 (0.040 to 0.132) | 0.264 (0.189 to 0.328) | 23 % | meets | medium |
| sensor 2000 m, two aircraft 1000 m apart, one of them lost after 3 s | 0.319 (0.269 to 0.358) | 0.364 (0.314 to 0.434) | 23 % | unclear | low |
| sensor 2000 m, two aircraft 1000 m apart, one lost and the other gets its number | 0.381 (0.334 to 0.427) | 0.410 (0.361 to 0.477) | 23 % | fails | low |
| ADS-B In, goes silent 10 s after the first command | 0.119 (0.086 to 0.165) | 0.157 (0.127 to 0.212) | 10 % | meets | medium |
| ADS-B In works, another sensor goes silent | 0.006 (0.003 to 0.011) | 0.098 (0.074 to 0.146) | 10 % | meets | medium |
| sensor 2000 m, own data bad for 1 s in the manoeuvre | 0.036 (0.015 to 0.064) | 0.241 (0.199 to 0.293) | 16 % | meets | medium |
| sensor 2000 m, own data bad for 5 s | 0.041 (0.021 to 0.087) | 0.241 (0.198 to 0.296) | 16 % | meets | medium |
| sensor 2000 m, own data bad for 15 s | 0.108 (0.064 to 0.209) | 0.357 (0.317 to 0.411) | 16 % | meets | medium |
| sensor 2000 m, one ghost track a minute | 0.040 (0.022 to 0.067) | 0.226 (0.185 to 0.274) | 57 % | meets | medium |
| sensor 2000 m, one ghost track in ten minutes | 0.039 (0.015 to 0.069) | 0.235 (0.190 to 0.286) | 22 % | meets | medium |
| sensor 2000 m, a new number 1 s before the aircraft is lost, 3 s after the first command | 0.181 (0.131 to 0.285) | 0.308 (0.264 to 0.368) | 16 % | meets | medium |
| every aircraft seen by ADS-B and by the 2000 m sensor under two numbers | 0.004 (0.001 to 0.009) | 0.087 (0.062 to 0.134) | 18 % | no single limit applies | medium |
| the same, and the sensor drops it after 5 s | 0.007 (0.002 to 0.014) | 0.090 (0.065 to 0.137) | 18 % | no single limit applies | medium |
| half of the aircraft send ADS-B, no other sensor | 0.513 (0.487 to 0.535) | 0.548 (0.530 to 0.578) | 5 % | no single limit applies | low |
| a fifth of the aircraft send ADS-B, no other sensor | 0.804 (0.777 to 0.827) | 0.817 (0.805 to 0.830) | 2 % | no single limit applies | none |

## Closer to real products

Built from data sheets and from one flight trial (`docs/SENSORS.md`). They are models, not tests of the products.

| Case | NMAC ratio (95 %) | Loss of well clear ratio (95 %) | False alarms | Limits | SORA level met by NMAC ratio |
|---|---|---|---|---|---|
| one small radar, data sheet, 120 deg forward | 0.483 (0.432 to 0.535) | 0.572 (0.544 to 0.613) | 9 % | fails | low |
| three small radars, data sheet, all round | 0.039 (0.021 to 0.074) | 0.238 (0.197 to 0.286) | 14 % | meets | medium |
| the same radars, 5 % never seen, 5 false tracks an hour | 0.093 (0.075 to 0.126) | 0.273 (0.229 to 0.320) | 19 % | meets | medium |
| the same radars, 10 % never seen, 5 false tracks an hour | 0.132 (0.103 to 0.162) | 0.313 (0.272 to 0.356) | 18 % | meets | medium |
| the same radars, 10 % never seen, 5 false tracks an hour, range 1500 m in rain | 0.168 (0.132 to 0.235) | 0.422 (0.373 to 0.482) | 18 % | meets | medium |
| radar with the spreads of a Canadian trial, all round | 0.513 (0.458 to 0.569) | 0.714 (0.688 to 0.746) | 17 % | fails | low |
| the same, nothing missed | 0.342 (0.298 to 0.410) | 0.615 (0.582 to 0.661) | 24 % | fails | low |
| the same, nothing missed, elevation error 1.5 deg | 0.147 (0.111 to 0.177) | 0.399 (0.364 to 0.452) | 12 % | meets | medium |
| the same, nothing missed, range always 1990 m | 0.277 (0.234 to 0.337) | 0.533 (0.502 to 0.574) | 28 % | fails | low |
| the same as in the trial, and one ghost track a minute | 0.430 (0.366 to 0.505) | 0.625 (0.607 to 0.651) | 63 % | fails | low |
| camera with the spreads of the same trial, all round | 0.279 (0.228 to 0.334) | 0.627 (0.594 to 0.675) | 29 % | fails | low |
| the same camera, the errors change slowly | 0.255 (0.196 to 0.311) | 0.619 (0.584 to 0.663) | 28 % | fails | medium |
| the same camera, bearing error 1 deg | 0.226 (0.184 to 0.293) | 0.568 (0.537 to 0.615) | 28 % | fails | medium |
| acoustic array, 1200 m | 0.187 (0.139 to 0.231) | 0.665 (0.626 to 0.712) | 15 % | fails | medium |
| ADS-B In plus 2000 m sensor, 50 % of aircraft send ADS-B | 0.019 (0.008 to 0.034) | 0.171 (0.139 to 0.215) | 13 % | no single limit applies | medium |
| ADS-B In plus 2000 m sensor, 80 % of aircraft send ADS-B | 0.010 (0.005 to 0.019) | 0.130 (0.103 to 0.175) | 11 % | no single limit applies | medium |
| ADS-B In plus that camera, 50 % of aircraft send ADS-B | 0.140 (0.107 to 0.169) | 0.365 (0.338 to 0.414) | 19 % | no single limit applies | medium |
| ADS-B In plus that camera, 20 % of aircraft send ADS-B | 0.222 (0.178 to 0.264) | 0.525 (0.495 to 0.569) | 25 % | no single limit applies | medium |
| ADS-B In plus 2000 m sensor, 20 % of aircraft send ADS-B | 0.034 (0.014 to 0.059) | 0.213 (0.173 to 0.257) | 15 % | no single limit applies | medium |

## Near collisions caused by avoiding

- ADS-B In: 0.2 % of the number without the software, inside the total ratio of 0.6 %.
- sensor 1500 m: 4.4 % of the number without the software, inside the total ratio of 7.3 %.
- sensor 2000 m: 2.3 % of the number without the software, inside the total ratio of 4.0 %.
