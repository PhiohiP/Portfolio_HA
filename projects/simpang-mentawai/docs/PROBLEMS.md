# Problem reports

The "reviews" below were done by AI reviewers in the role that is named, not by people.

| No. | Found by | Problem | Effect | Closed by |
|---|---|---|---|---|
| 1 | Hand check of the encounter rate | Encounter weights were half the right size | None on risk ratios, wrong absolute rates | Fixed in `sim/encounters.py` |
| 2 | Reading the planted-error result | The NASA comparison did not build for changed code, and that was counted as "caught" | 40 false catches | A failed build now stops the run |
| 3 | Planted errors | 36 errors went unnoticed although coverage was 100 % | Weak tests of the search and of values at the boundary | Independent exhaustive search in the tests, boundary cases |
| 4 | Unit test LLR-18 | The test scene had no conflict in it | Test only | Scene corrected |
| 5 | Risk study | 52 % of harmless passes started a manoeuvre with a 2 km sensor | Nuisance, needless manoeuvres | HLR-04 changed: later start, true volume, two of three cycles |
| 6 | Review of limits | Turning in wind changes ground speed, and the core ignored it | Wrong predicted path in wind | HLR-10, LLR-21 |
| 7 | Review of limits | Height limits were fixed numbers, wrong over hills | Command could be below terrain | LLR-22, height band is now an input |
| 8 | Trace check | An edit put a requirement row inside another row | Document only | Row restored |
| 9 | Coverage after change 6 | The check on north wind was hidden behind the speed check | Untested branch | Test input corrected |
| 10 | Planted-error result that made no sense (46 did not compile) | An old copy of the header stayed in the work folder, so good changes failed to build | Wrong counts, never published | Folder is cleaned for every change, a control run of the unchanged code comes first, and only a named failure counts as caught |
| 11 | Risk study on Indonesian traffic | With 8 s of pilot delay the limits are missed. Starting earlier by the delay was tried in three forms and did not close the gap | Pilot in the loop is not supported | SYS-6 added, trial code removed |
| 12 | Review by a drone operator | When the sensor or the track is lost during a manoeuvre, the drone turned back at once. NMAC ratio rose from 0.063 to 0.582 | Dangerous | HLR-11, LLR-23, LLR-26: lost aircraft are flown on from memory, commands are held |
| 13 | Same review | A noisy climb rate made the software believe that traffic would pass above or below | Late start, the 1.5 km sensor was "unclear" | HLR-12, LLR-25: climb rates count only as far as they are accurate. The simulated tracker measures height over a longer time |
| 14 | Same review | The reference for height was not stated. 27 m of difference made the ADS-B case fail | Undefined interface | Requirement on one pressure reference, rows with 27 m error in the study, earlier start |
| 15 | Review by a control researcher | The proof said "never fails silently for any input", but removing the check on track age did not break it | Claim too wide | `p_step` states the full condition for every status, and seven planted errors must make the proofs fail |
| 16 | Same review | With two aircraft the weight of one was used, not the product | False alarms 50 % instead of 40 %, NMAC 0.065 instead of 0.093 | `sim/sim.c`, two-way bootstrap |
| 17 | Same review | Encounters from the same aircraft on the same day were treated as independent flights | Intervals too narrow | Aircraft-days are drawn as one, BCa intervals |
| 18 | Same review | The study could not be rebuilt from the repository | Not reproducible | `make encounters` with hashes, `make tune`, `make risk`, tuning rule in `sim/tune.py` |
| 19 | Same review | The American set was used to choose a rule and again to score it | Result too kind | New seeds, and Indonesian days nobody had looked at (`traffic/README.md`) |
| 20 | Same review | Reversals and "no way out" were not reported, although common | Hidden weakness | Reported in `docs/RESULTS.md`, LLR-24 reduces reversals |
| 21 | Planted errors after change 12 | Six errors in the new memory code went unnoticed | Weak tests | Tests with own position away from zero, wind, and the vertical edge |
| 22 | Last proof run | `proof/run.py` gave `p_hold` no mission heading, so it did not start | Script only | Default heading, `p_hold` run again |
| 23 | Second review, drone operator | With one sensor silent and ADS-B still working, the held command ignored the live tracks. NMAC ratio 0.024 became 0.230 | Dangerous, new in 0.3 | LLR-26 rewritten: a command is frozen only when nothing is live |
| 24 | Same | An aircraft lost by a working sensor was remembered for 25 s only. NMAC ratio 0.395 when lost after 3 s | Worse than a dead sensor | The same 60 s hold, whatever the reason |
| 25 | Same | One second of bad own data cleared the advisory and the memory | Loss of well clear 0.252 became 0.355, and 0.568 with five seconds | LLR-27 |
| 26 | Same | A mission height outside the band stopped all avoidance | NMAC ratio 0.623 in an injected case | LLR-28 |
| 27 | Same | With eight live tracks a lost aircraft was dropped without a word | Silent failure | Room for eight lost aircraft, reported even without room |
| 28 | Same | Head-on, the drone went left as often as right | Against the rules of the air | Cost for going left raised from 1 to 12. It costs 0.003 of the well-clear ratio on the tuning set, within the noise |
| 29 | Second review, control researcher | The tuning script took parameters from the header, so it did not lead to the shipped values | Not reproducible | Every parameter is set in `sim/tune.py`. The rule then chose 25 s, and the code follows it |
| 30 | Same | Two explanations in `docs/METHOD.md` were wrong when tested: turn combined with height, and instant turns | Wrong reasons for a right result | Text corrected, two baselines added |
| 31 | Same | The radar of the trial fails also when it misses nothing | Wrong advice | Rows that change one thing at a time |
| 32 | Same | All rules used one straight-line prediction | Turning helicopters break it | Tried with three paths on the tuning set. It helped, so it became LLR-29 |
| 33 | Second review, aviation consultant | The example aircraft could not fly the example route against 5 m/s of wind | The example did not work | Range table, other aircraft |
| 34 | Same | The row "camera as measured" did not use the measured errors | Too kind | Rows rebuilt from the published spreads |
| 35 | Same | The traffic estimate used helicopter behaviour for Caravan flights | Ten times too high for the known flights | Two lines, one for each kind |
| 36 | Same | The website said that medicine waits for boats. No source says so | Overclaim | Reworded, and both statements about medicine stock are quoted |
| 37 | Third review, drone operator | A lost aircraft was taken for another one that flew within 760 m, and forgotten without a word. Helicopters in a disaster fly in pairs | Silent failure. In 369 of 1,344 made-up pair scenes the drone lost well clear with the forgotten one | LLR-23: only a new track, or one in the same place, can stand in, and only once |
| 38 | Same | With bad own data the last height was repeated even below the allowed band | Could fly into rising ground | LLR-27 |
| 39 | Same | DEGRADED did not say why, while the plan asks for a different reaction to each cause | The autopilot could not choose | LLR-30 |
| 40 | Same | No document said that the study lets the drone go down to 18 m over flat ground | Hidden assumption | A11, rows with 60 and 80 m |
| 41 | Same | Changes from lowest to highest height rose from 0.2 % to 2.9 % of the advisories in version 0.4, without comment | Restless, unexplained | They come from judging turning paths: the best way out flips when the aircraft turns. LLR-24 asks for three times the score when neither height keeps clear. On the tuning set that takes them from 2.6 % to 1.6 % at no cost |
| 42 | New proof for change 37 | The first version of `p_among` could not fail: a table of answers was left at "no". The planted error showed it | A proof without content | Table set to any value, the planted error now fails |
| 43 | Third review, aviation consultant | The weather window compared the worst hour for the boat with the best hours for the drone, and called waves alone the BMKG limit | "26 to 174 days" said too much | Hourly, three wave models, the same test for both. The answer is now "not known" |
| 44 | Same | Radar cost for each flight counted one set, the model buys two | Half the true share | Corrected |
| 45 | Same | "14 of 15 health centres are across the water" was wrong | Demand too high | 9 to 12, from a district regulation |
| 46 | Same | The plan asked for $60,000 of radar on a route where the known traffic gives one near collision in thousands of years | Solution larger than the problem | Three stages with triggers in `docs/OPERATION.md` |
| 47 | Same | Hidden markers with a bar broke the tables on GitHub | Unreadable | Other separator, and `make test` counts the cells of every table |
| 48 | Third review, control researcher | The comparison with DAIDALUS used the smaller set, where this software looks best | Lead in near collisions printed too large | Rows on all main encounters. That lead is now called not settled |
| 49 | Same | Nobody could say why this software leaves fewer losses of well clear than DAIDALUS | A result without a reason | Rows with one thing changed. The first answer, ranking by room, was wrong (see 53) |
| 50 | Same | `docs/METHOD.md` gave the wrong reason for leaving out the 15 s turn, and `results/tuning.txt` was older than its script | Text only | Corrected, tuning run again |
| 51 | Fourth review, control researcher | An aircraft got a new track number and was lost within two seconds. The new track had been seen too rarely to be remembered, so the loss was not noticed | Silent failure, also in 0.4. In an injected case the NMAC ratio went from 0.18 to 0.86 | A track that stands in takes over the count of sightings (LLR-23). Unit test, proof, planted error, study row |
| 52 | Same change | The count also decides whether a hold ends | An aircraft seen again under a new number could have been held as lost | It ends the hold, tested |
| 53 | Fourth review, control researcher | The reason given for the lead over DAIDALUS failed the opposite test: DAIDALUS with this software's choice when nothing is free hardly improves | Wrong reason, third time on this question | Withdrawn. The page now shows what is explained and what is open |
| 54 | Same, and drone operator | Fixed-wing aircraft near airports may miss the 0.30 limit with the 2 km sensor. Only a table showed it | Weak point not said | Verdict column, README, route rule for Rokot airport |
| 55 | Fourth review, drone operator | The plan bought radars after a disaster, sent the drone to landing sites nobody had named, and passed the airport on the first route | Plan not usable | Stop rule, landing rules for each route, time windows |
| 56 | Fourth review, aviation consultant | The equipment triggers assumed 750 flight hours, and the first stage misses the 2023 limits without saying so | Too kind | Triggers for each size of service, limits and SORA level in the stage table |
| 57 | Fifth review, aviation consultant | The stage table said that ADS-B with a camera meets the 2023 limits. It holds only when half of the aircraft send ADS-B | Overclaim | Limits judged for aircraft without ADS-B: only stage 3 meets them. Triggers now use 20 %. That also showed that stage 1 reaches no SORA level when only 20 % send |
| 58 | Fifth review, control researcher | A tracker can move the number of a lost aircraft to another one. The number alone was believed, so the loss was not noticed | Silent failure in all versions. In an injected case the NMAC ratio went from 0.32 to 0.59 | LLR-23: a number counts only within reach of the expected place. Unit test, proof, planted error, study row |
| 59 | First try of change 58 | A reach of 95 m in height was too small for a sensor with 8.6 degrees of elevation error: noise looked like another aircraft | Needless LOST reports | 305 m in height |
| 60 | Fifth review, control researcher | The study row for two aircraft, one of them lost, used 400 m between them, the kind case | Weak point not shown | Rows with 1,000 m |
| 61 | Same | `p_among` assumed an empty memory, so it did not see when the hold may end | Proof too narrow | Any memory, two more planted errors |
