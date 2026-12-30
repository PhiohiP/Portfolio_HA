# The method next to others

**The problem.** Every second, choose one heading and one height so that the predicted distance to all known aircraft stays outside an enlarged well-clear volume for 40 s, with the smallest departure from the mission. If that cannot be done, choose the most room. It is a small predictive controller with a constant input over the horizon and 108 candidates, solved by trying all of them. Each candidate is judged against three paths of each aircraft: straight on, a standard turn to the left, and one to the right. The worst counts.

| Method | How it decides | Strong | Weak here |
|---|---|---|---|
| This software | Tries 36 headings and 3 heights, with turn rate, climb rate and wind, against three paths of each aircraft | Every candidate is checked, the best one is proved to be found, cost is fixed | The paths are a worst case without probabilities. Other uncertainty enters only through a buffer, the climb rate rule and the hold rule |
| NASA DAIDALUS | Computes bands of headings, speeds and heights that lead to conflict | Verified by its authors, the reference in RTCA DO-365 | Made to advise a pilot. How to fly the bands is left open |
| ACAS sXu | Looks up a table made by dynamic programming on a random model of traffic | Uncertainty is inside the optimisation. Best expected performance | Tables and tools are not openly available. Hard to check by hand |
| Velocity obstacle | Removes velocities that lead to conflict | Very cheap | Assumes instant turns and straight flight |
| Control barrier function | Corrects the wanted control as little as needed to keep a safety function positive | Proof of safety in continuous time when the model holds and enough turn rate is left | A 50 kt drone and a 100 kt aircraft often have no feasible control. Recovery needs a second rule |

A recent comparison of similar methods for drones: https://arxiv.org/pdf/2307.14894.

## What the comparison in the closed loop says
Eight other rules fly the same 12,000 encounters (`docs/RESULTS.md`, "Against other ways"). Difference = this software minus the other rule, negative is in favour of this software. The intervals are percentile intervals, not BCa.

| Other rule | NMAC, ADS-B | Well clear, ADS-B | NMAC, sensor 2 km | Well clear, sensor 2 km |
|---|---|---|---|---|
| This software without the turning paths | <!--v dn = ADS-B In: this software without the turning paths-->-0.025 (-0.065 to 0.000)<!--/v--> | <!--v dl = ADS-B In: this software without the turning paths-->-0.053 (-0.076 to -0.018)<!--/v--> | <!--v dn = sensor 2000 m: this software without the turning paths-->-0.028 (-0.046 to 0.000)<!--/v--> | <!--v dl = sensor 2000 m: this software without the turning paths-->-0.050 (-0.080 to -0.008)<!--/v--> |
| Latest conflict instead of most room | <!--v dn = ADS-B In: this software, but with no option free it takes the latest conflict and not the most room-->-0.164 (-0.250 to -0.066)<!--/v--> | <!--v dl = ADS-B In: this software, but with no option free it takes the latest conflict and not the most room-->-0.083 (-0.101 to -0.057)<!--/v--> | <!--v dn = sensor 2000 m: this software, but with no option free it takes the latest conflict and not the most room-->-0.187 (-0.233 to -0.141)<!--/v--> | <!--v dl = sensor 2000 m: this software, but with no option free it takes the latest conflict and not the most room-->-0.119 (-0.146 to -0.093)<!--/v--> |
| Turn never changes side | <!--v dn = ADS-B In: this software, but the turn never changes side-->-0.003 (-0.013 to 0.009)<!--/v--> | <!--v dl = ADS-B In: this software, but the turn never changes side-->-0.007 (-0.015 to -0.001)<!--/v--> | <!--v dn = sensor 2000 m: this software, but the turn never changes side-->-0.003 (-0.008 to 0.000)<!--/v--> | <!--v dl = sensor 2000 m: this software, but the turn never changes side-->-0.004 (-0.008 to 0.001)<!--/v--> |
| Descend | <!--v dn = ADS-B In: descend to the lowest height-->-0.046 (-0.116 to -0.009)<!--/v--> | <!--v dl = ADS-B In: descend to the lowest height-->-0.237 (-0.359 to -0.142)<!--/v--> | <!--v dn = sensor 2000 m: descend to the lowest height-->-0.089 (-0.208 to -0.023)<!--/v--> | <!--v dl = sensor 2000 m: descend to the lowest height-->-0.246 (-0.348 to -0.165)<!--/v--> |
| Turn away | <!--v dn = ADS-B In: turn away from the nearest-->-0.067 (-0.111 to -0.018)<!--/v--> | <!--v dl = ADS-B In: turn away from the nearest-->-0.188 (-0.226 to -0.150)<!--/v--> | <!--v dn = sensor 2000 m: turn away from the nearest-->-0.098 (-0.155 to -0.052)<!--/v--> | <!--v dl = sensor 2000 m: turn away from the nearest-->-0.193 (-0.241 to -0.146)<!--/v--> |
| Velocity obstacle | <!--v dn = ADS-B In: velocity obstacle-->-0.174 (-0.241 to -0.087)<!--/v--> | <!--v dl = ADS-B In: velocity obstacle-->-0.199 (-0.243 to -0.146)<!--/v--> | <!--v dn = sensor 2000 m: velocity obstacle-->-0.272 (-0.375 to -0.177)<!--/v--> | <!--v dl = sensor 2000 m: velocity obstacle-->-0.239 (-0.282 to -0.187)<!--/v--> |
| DAIDALUS, its preferred side | <!--v dn = ADS-B In: NASA DAIDALUS 2.0.4, its preferred side-->-0.025 (-0.052 to -0.006)<!--/v--> | <!--v dl = ADS-B In: NASA DAIDALUS 2.0.4, its preferred side-->-0.108 (-0.147 to -0.056)<!--/v--> | <!--v dn = sensor 2000 m: NASA DAIDALUS 2.0.4, its preferred side-->-0.027 (-0.063 to 0.006)<!--/v--> | <!--v dl = sensor 2000 m: NASA DAIDALUS 2.0.4, its preferred side-->-0.146 (-0.187 to -0.096)<!--/v--> |
| DAIDALUS, nearest side | <!--v dn = ADS-B In: NASA DAIDALUS 2.0.4, nearest side, no wait-->-0.012 (-0.031 to 0.000)<!--/v--> | <!--v dl = ADS-B In: NASA DAIDALUS 2.0.4, nearest side, no wait-->-0.091 (-0.125 to -0.047)<!--/v--> | <!--v dn = sensor 2000 m: NASA DAIDALUS 2.0.4, nearest side, no wait-->-0.049 (-0.085 to -0.011)<!--/v--> | <!--v dl = sensor 2000 m: NASA DAIDALUS 2.0.4, nearest side, no wait-->-0.111 (-0.148 to -0.065)<!--/v--> |

- **DAIDALUS, nearest side**, is the strongest other rule. The table above uses 12,000 encounters. On all 50,000 main encounters the differences are, with ADS-B, <!--v dn = ADS-B In, all main encounters: NASA DAIDALUS 2.0.4, nearest side, no wait-->-0.024 (-0.042 to -0.001)<!--/v--> in near collisions and <!--v dl = ADS-B In, all main encounters: NASA DAIDALUS 2.0.4, nearest side, no wait-->-0.099 (-0.126 to -0.061)<!--/v--> in losses of well clear, and with the sensor <!--v dn = sensor 2000 m, all main encounters: NASA DAIDALUS 2.0.4, nearest side, no wait-->-0.055 (-0.099 to 0.018)<!--/v--> and <!--v dl = sensor 2000 m, all main encounters: NASA DAIDALUS 2.0.4, nearest side, no wait-->-0.123 (-0.158 to -0.075)<!--/v-->. Use these, and not the smaller set. The lead in well clear is solid. For near collisions it is not settled: with ADS-B the interval just excludes 0, with the sensor it includes 0.
- **Where the lead comes from is only partly known.** Losses of well clear with the sensor, on the same 12,000 encounters:

| Rule | Well clear ratio |
|---|---|
| DAIDALUS, nearest side | <!--v l = sensor 2000 m: NASA DAIDALUS 2.0.4, nearest side, no wait-->0.362<!--/v--> |
| The same, but this software chooses whenever DAIDALUS has no free heading | <!--v l = sensor 2000 m: the same, but this software chooses when DAIDALUS has no free heading-->0.348<!--/v--> |
| This software without the turning paths | <!--v l = sensor 2000 m: this software without the turning paths-->0.301<!--/v--> |
| This software | <!--v l = sensor 2000 m: this software-->0.250<!--/v--> |

  So ranking the options when nothing is free explains little of the gap, and the turning paths about half of it. The rest is open. A likely part, not tested: this software judges every option with its own turn and climb rate from the present state each second, and leaves a heading that DAIDALUS still calls free. The row "takes the latest conflict" shows only that this software needs its ranking, not that DAIDALUS lacks it. An earlier version of this page said it was the reason. That was wrong.
- **Two earlier explanations were wrong** and were dropped after a reviewer tested them: turning and changing height together, and the way DAIDALUS was wired. The second explained a part, and is now the "nearest side" row.
- **Turning paths.** The first row shows what they are worth. On the tuning set they helped in all four numbers.
- **Never changing the side of the turn** makes the flight calmer: large jumps 5.7 % instead of 9.6 % and side changes 11 % instead of 14 % on the tuning set with the sensor. On the tuning set it cost a little separation in both numbers with both sensors, so it is not used. The new days show an even smaller price, so an operator who wants calm flight could choose it.
- **Velocity obstacle.** Instant turns explain only part of its weakness: with a drone that turns at 60 deg/s it gets better and stays well behind.
- DAIDALUS was not tuned for this drone beyond giving it the same volumes and rates. An expert would probably get more out of it.

## What is proved, and under which conditions
- Proved with CBMC, for any input bits: no wild memory access, the status rules, the search finds the cheapest safe candidate, a safe command is held, an advisory starts after two dangerous cycles of three and ends after five clear ones, the hold rule for lost traffic and for bad own data.
- **The proofs are built in layers.** The proof of one cycle (`p_step`) replaces the memory of lost aircraft by "any result", so it shows that *if* the memory step says an aircraft in the way was lost, this is reported. That the memory step says so correctly is covered in three pieces: `p_coast` (bounds, and reported exactly when one it looks at is in the way), `p_among` (one track stands in for one aircraft only) and `p_place` (a number that was there before stands in only when it is in the same place). The arithmetic of "in the way" and "same place" is covered by tests.
- The proof of the search works on 128 levels of the measure, which is enough to cover every order of 108 candidates.
- Not proved: that the drone avoids every aircraft. Safety in the closed loop is **measured**, with intervals. A turn sharper than 3 deg/s can break the prediction.
- There is no proof that commands settle. Shares of side changes and jumps are reported instead.

## Choices that were tried
All on January to June recordings: `results/tuning.txt`, rule in `sim/tune.py`. The rule: at most 20 % false alarms and 10 % large jumps with the sensor, then the lowest loss of well clear.

| Choice | Tried | Kept |
|---|---|---|
| When to start | 20 or 25 s ahead, at 0.64 or 0.8 of the measure, 2 or 3 cycles of 3 | 25 s, 0.8, two of three, by the rule |
| Extra gain for a reversal | none, 1.5 | 1.5, by the rule: large jumps fall by half |
| Climb rate prior | 1.5 and 2.5 m/s | 1.5 m/s, by the rule |
| Turning paths | none, 1, 2 and 3 deg/s, for 10 or 15 s | 3 deg/s for 10 s, a standard turn. 15 s was slightly better in well clear, but the rule excludes it: large jumps in 11 % of the advisories, and the limit is 10 % |
| Cost of going left | 1, 6, 12 | 12, **not** by the rule: it costs about 0.003 of well clear and follows the rules of the air |
| Horizon | 40 or 50 s | 40 s |
| Extra gain between lowest and highest height | 1.5, 2, 3, 5, only when neither keeps clear | 3, **not** by the rule: such changes fall from 2.6 to 1.6 % of the advisories and nothing else moves |
| Prefer the right when no option keeps clear | a bonus of 20 % for right | Dropped. Head-on, right goes from 52 to 63 % and left from 21 to 13 %, but losses of well clear rise from 0.288 to 0.295 |
| Memory of lost aircraft | 10 and 25 s | 25 s, the same when nothing fails |
| Predicting through the known 1 s delay | tried for version 0.3 | Dropped: no gain |
