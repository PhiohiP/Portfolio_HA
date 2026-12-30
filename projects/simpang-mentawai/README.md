# Simpang Mentawai

Detect-and-avoid software for a small delivery drone, written the way airborne software is written: requirements first, then code, tests, coverage, proof and a safety measurement. The setting is a drone that carries small medical items in the Mentawai Islands. *Simpang* means a crossing, and to turn aside.

This is a student study. It is not approved, not flight tested and not DO-178C compliant. `docs/DO178C.md` lists what is missing.

## Main result

**In simulation, with a sensor that sees aircraft at 2 km all round and with the sensor errors assumed here, 4 % of the near collisions remain (95 % interval 2 % to 7 %), and 24 % of the losses of well clear.** With the 68 days of the two versions before added, the interval is 3 to 9 %, but the ideas for this version came from those days. That meets the 2023 limits of ASTM F3442 as public reports quote them. It was measured on recorded Indonesian low flights from 40 days that were not simulated before the code was frozen.

What it does not show: that a light sensor on the market does this. Three small radars would, if they reach their data sheets on every pass. The radar and the camera measured in one flight trial would not (`docs/SENSORS.md`).

| Case (Indonesian traffic unless named) | NMAC risk ratio (95 % interval) | Loss of well clear ratio (95 %) | False alarms | 2023 limits |
|---|---|---|---|---|
| ADS-B In | 0.006 (0.003 to 0.011) | 0.098 (0.074 to 0.146) | 10 % | meets |
| sensor 1500 m | 0.073 (0.045 to 0.116) | 0.368 (0.320 to 0.434) | 12 % | meets |
| sensor 2000 m | 0.040 (0.015 to 0.071) | 0.240 (0.197 to 0.292) | 16 % | meets |
| sensor 2000 m, both sets | 0.043 (0.026 to 0.087) | 0.248 (0.216 to 0.293) | 17 % | meets |
| ADS-B In, 8 s until the manoeuvre | 0.051 (0.031 to 0.080) | 0.275 (0.234 to 0.348) | 10 % | meets |
| sensor 3000 m, 8 s until the manoeuvre | 0.137 (0.102 to 0.206) | 0.413 (0.369 to 0.474) | 18 % | meets |
| sensor 2000 m, two aircraft at once | 0.049 (0.024 to 0.146) | 0.248 (0.202 to 0.313) | 29 % | meets |
| sensor 2000 m, United States model | 0.075 (0.062 to 0.093) | 0.309 (0.299 to 0.319) | 17 % | meets |
| sensor 2000 m, loses the aircraft 3 s after | 0.181 (0.131 to 0.285) | 0.308 (0.264 to 0.368) | 16 % | meets |
| one small radar, data sheet, 120 deg forward | 0.483 (0.432 to 0.535) | 0.572 (0.544 to 0.613) | 9 % | fails |
| three small radars, data sheet, all round | 0.039 (0.021 to 0.074) | 0.238 (0.197 to 0.286) | 14 % | meets |
| the same three radars, 10 % never seen, 5 false tracks an hour, range 1500 m in rain | 0.168 (0.132 to 0.235) | 0.422 (0.373 to 0.482) | 18 % | meets |
| radar with the spreads of a Canadian trial, all round | 0.513 (0.458 to 0.569) | 0.714 (0.688 to 0.746) | 17 % | fails |
| camera with the spreads of the same trial, all round | 0.279 (0.228 to 0.334) | 0.627 (0.594 to 0.675) | 29 % | fails |

A risk ratio is the chance of an event with the software divided by the chance without it. Limits: 0.18 and 0.40 with ADS-B, 0.30 and 0.50 with a sensor. "Meets" and "fails" use the whole interval. All rows have 5 m/s of wind, a drone at 50 kt that turns at 10 deg/s, and 1 s of delay unless named. "Both sets" adds 68 days that scored the two versions before. All 106 rows, with sensitivity, failures, products and behaviour: **`docs/RESULTS.md`**.

**Against others in the same simulation, 2 km sensor:** loss of well clear 0.240 here and 0.364 with NASA DAIDALUS flown by a simple rule. For near collisions the two cannot be told apart, with few events behind that. Descending, turning away and a velocity obstacle rule leave more of both (`docs/METHOD.md`).

**Who the other aircraft are:** 99.3 % of the near collisions away from airports are with helicopters (both sets). Small airliners such as the Caravan are low only near a runway.

## Would I build it?

- **Ask first.** Nobody has published how many deliveries wait, or on how many days boats stop. Three letters are ready (`docs/QUESTIONS.md`). More stock at the health centres comes before any drone.
- **Start small.** On an ordinary day the sky there is almost empty. A notice, ADS-B In and this software may be enough for the first routes. That is an argument from an empty sky: this step meets no limit by itself, and DGCA would have to accept it.
- **Pay for a sensor when helicopters come:** a light camera first, which still misses the 2023 limits, and an all-round 2 km sensor (about $60,000), which would meet them if it keeps to its data sheets (`docs/OPERATION.md`).

## How this was made

Heart chose the problem, set the scope and made the design decisions. The code, the proofs, the website and the documents were written with Claude, an AI assistant, under his direction. The reviews in `docs/PROBLEMS.md` came from three AI reviewers, one each for flying drones, for control and for the aviation business. No engineer, operator or authority has reviewed the work.

## Read next

| Question | File |
|---|---|
| Is there a need, and what is not known about it? | `docs/PROBLEM.md`, `docs/QUESTIONS.md` |
| Why a drone, why this software? What is new? | `docs/ALTERNATIVES.md`, `docs/METHOD.md` |
| Which drone, route, traffic, failures and approval steps? | `docs/OPERATION.md` |
| Which sensor, weight and price? | `docs/SENSORS.md` |
| How does the code work? | `docs/DESIGN.md`, `docs/REQUIREMENTS.md` |
| Safety, level, assumptions | `docs/SAFETY.md`, `docs/ASSUMPTIONS.md` |
| What went wrong on the way | `docs/PROBLEMS.md` |

## Evidence

- `src/daa.c`: 675 lines of C, no heap, no recursion, no library calls.
- Coverage: 100 % of statements and branches, and 262 of 262 condition outcomes (masking MC/DC, GCC 14).
- Against NASA DAIDALUS 2.0.4: no disagreement in 20 million conflict predictions, and 99.84 % agreement on 2.1 million headings with straight flight. Every difference, in both directions, lies within 3.3 % of the boundary.
- Proof with CBMC, 14 properties. Among them: for any input bits, FAIL is reported exactly when ownship or mission data are unusable, and every listed cause of DEGRADED is reported; the search returns the cheapest safe candidate; a command that keeps clear is not changed; an advisory starts and ends by its rule. 18 planted errors make the proofs fail, as they should. `docs/METHOD.md` says what is not proved.
- Planted errors: 445, of which 2 do not compile, 26 cannot change behaviour, 417 are caught and 0 are missed.
- On an emulated STM32F405 (Cortex-M4F): the same output bit for bit, and 20,766 checks pass there. The PC runs 87,963, because the emulator gets a twentieth of the random scenes. 5.5 KB of code and about 1,300 bytes of stack.

## Limits

- The near collisions come from 33 aircraft-days in the new set, with an effective number of about 9, so the intervals are rough.
- With the 2 km sensor, fixed-wing aircraft near airports may miss the limit: NMAC ratio 0.196 (0.095 to 0.352), limit 0.30. With ADS-B In it is 0.016 (0.000 to 0.045).
- With two aircraft about 1 km apart and one of them lost by the sensor, the NMAC ratio is 0.319 (0.269 to 0.358). That does not clearly meet the limit of 0.30.
- The sensor is a model. Nothing was flown.
- Low flight over Java and Bali stands in for Mentawai. Only aircraft with ADS-B are in the recordings.
- An aircraft in the simulation never reacts to the drone, except in one row of `docs/RESULTS.md`, and about 25 % of the simulated seconds extend a recording in a straight line.
- In 67 % of the advisories with the 2 km sensor there is a moment when no option keeps the enlarged distance, and in 13 % the turn changes side.
- 2.3 of the 4.0 % of near collisions that remain are caused by avoiding.
- No avoidance during take-off, landing and hover.
- The rule set is an older one on purpose (`docs/ASSUMPTIONS.md`, A1).

## Website

`web/` lets a visitor fly the drone past recorded aircraft, then watch the software do the same. The flight code in `src/` is compiled to WebAssembly without changes, and `web/check.mjs` gives the same result as `sim/sim.c` on 120 of 120 encounters. Serve the folder and open `index.html`.

## Run it

| Command | Time | Needs |
|---|---|---|
| `make test coverage misra` | 1 minute | gcc 14, cppcheck, python3 |
| `make target` | 1 minute | arm-none-eabi-gcc, qemu |
| `make oracle` | 1 minute | DAIDALUS built, `DAIDALUS=` its C++ folder |
| `make mutation` | 15 minutes | same |
| `make proof` | 1 hour | cbmc |
| `make encounters` | 3 minutes | numpy. Rebuilds every encounter file from this repository and checks the hashes |
| `make tune` | 30 minutes | Repeats the choice of parameters |
| `make risk` | 1 hour | Repeats the study and writes `docs/RESULTS.md` |
| `make need` | seconds | Weather, range and cost tables |

Versions used: `results/versions.txt`.

## Sources

- PM 37/2020, Ministry of Transportation, Indonesia
- ASTM F3442/F3442M limits as quoted in FAA BAA004 and ASSURE A23 and A68 reports
- JARUS SORA Annex D, tactical mitigation performance
- NASA DAIDALUS, https://github.com/nasa/daidalus (used as a reference, not included)
- MIT Lincoln Laboratory encounter models, https://github.com/Airspace-Encounter-Models/em-model-manned-bayes (`sim/models`)
- Low-level flights: adsb.lol, Open Database License 1.0. Terrain: AWS Terrain Tiles. Airports: OurAirports
- Waves: MFWAM, ERA5-Ocean and ECMWF WAM through the Open-Meteo marine archive. Wind and rain: ERA5 through the Open-Meteo archive
- Similar work: a collision avoidance system for DO-178C level B, Polytechnique Montreal 2025, arXiv 2509.16844
