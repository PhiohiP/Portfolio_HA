# Assumptions

| No. | Assumption | Why | What changes if it is wrong |
|---|---|---|---|
| A1 | The rule set is ASTM F3442/F3442M-23, not the active F3442-26 | The new edition is paid and could not be used. The project owner chose the older one on 29 December 2026 | Every "meets" and "fails" has to be judged again. The risk ratios themselves stay |
| A2 | The limits are 0.18 and 0.40 with ADS-B Out, 0.30 and 0.50 without | Taken from public FAA and ASSURE reports that quote the 2020 and 2023 editions. The standard itself was not read | Same as A1 |
| A3 | Well clear is 2000 ft by 250 ft, and NMAC is 500 ft by 100 ft | Same reports | The volumes in `src/daa.h` and `sim/sim.c` change, and the study has to be run again |
| A4 | DO-178C applies, at level B (`docs/SAFETY.md`) | PM 37/2020 asks for detect and avoid but names no software standard | More or fewer objectives in `docs/DO178C.md` |
| A10 | A turning aircraft makes a standard turn, 3 deg/s, for 10 s | Used by the software to judge commands (LLR-29), chosen on the tuning set. The recorded aircraft fly as they flew | Sharper turns can still break the prediction |
| A5 | Low flight over Java and Bali stands in for Mentawai | No recordings of low flight over Mentawai were found in the archive | New encounters and a new risk study |
| A6 | Sensor errors are as listed at the top of `sim/sim.c`: independent from second to second, tracks never mixed up between two aircraft, the tracker knows how accurate it is, and the drone knows its own position exactly | No product has been chosen. `docs/SENSORS.md` compares them with products | New risk study with the real sensor. `docs/RESULTS.md` has rows with slow errors and with a wrong claimed accuracy. Moved track numbers are studied in two rows only, own position errors not at all |
| A7 | Wind is 5 m/s with gusts in every row that does not say otherwise | A common value at low height over sea, not measured for this route | Rows with 0 and 10 m/s are given |
| A8 | About 25 % of the simulated seconds are flown on in a straight line, because the recording is shorter than the window | Receivers lose low aircraft | Turns in those seconds are missing |
| A11 | Allowed heights are 18 to 122 m (60 to 400 ft) over flat ground, and the mission flies at 100 m | Room to descend is worth a lot: about 85 % of the advisories use the lowest height at some moment. Over trees or hills it is not there | Rows with a lowest height of 60 and 80 m are in `docs/RESULTS.md` |
| A9 | Pilots do not see the drone and do not react | Worst case for a small drone | Real ratios may be lower |

Assumptions about the rest of the aircraft are in `docs/SAFETY.md`.
