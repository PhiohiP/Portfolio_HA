# Safety assessment

A first functional hazard assessment for the avoidance core. It follows the usual ARP4761 order in short form. No one else has reviewed it.

## Operation
Delivery flight in the Mentawai Islands, below 400 ft, beyond visual line of sight, mostly over sea and forest. The hospital at Tuapejat is about 15 km from the only airport on Sipora, so every route keeps clear of its flights by time (`docs/OPERATION.md`). Under JARUS SORA this is low air risk (ARC-b) away from airports. The design aims at the medium level (ARC-c), so that a route near a busier area is not excluded.

| SORA Annex D level | System risk ratio | Loss of function per flight hour |
|---|---|---|
| Low (ARC-b) | 0.66 | below 1 in 100 |
| Medium (ARC-c) | 0.33 | below 1 in 1,000 |

## Hazards

| No. | Failure | Effect | Class proposed | What covers it |
|---|---|---|---|---|
| H1 | Avoidance lost, and nobody is told | Next encounter is unprotected | Major | LLR-15 to LLR-19, LLR-23, LLR-28, LLR-30. Proofs `p_step`, `p_coast`, `p_among`, `p_place`: unusable data, too many tracks and a lost aircraft in the way always change the status and give the cause. Three exceptions, all on purpose. A lost aircraft within 500 ft and 100 ft of one that is still seen counts as the same one. When the sensor starts a new track near the expected place in the same second, that track is taken for the lost one. And when the tracker moves a number to another aircraft less than about 300 m away, that is not noticed. Not covered: an aircraft the sensor never saw |
| H2 | Command steers toward traffic, and nobody is told | Can turn a safe pass into a collision | Hazardous | Exhaustive search test, proof `p_search`, comparison with DAIDALUS, planted errors. The risk study counts these as "induced" |
| H3 | Avoidance lost, and it is reported | Mission ends, aircraft lands | Minor | FAIL and DEGRADED status |
| H4 | Needless manoeuvre | Late delivery, more battery used | Minor | LLR-20, false alarm rate in the risk study |
| H5 | Command below terrain or obstacles | Loss of the drone | Major | LLR-22, LLR-27, proof `p_step`: the command stays in the given band whenever the band is usable, also with bad own data. The band itself comes from outside |
| H6 | Program stops or runs over its time | Same as H1 unless a watchdog sees it | Major | Fixed loops, target timing. A watchdog outside the item is assumed |
| H7 | Traffic, sensor or own data lost in the middle of a manoeuvre | Without a rule, the drone turns back into the traffic. This was so in version 0.2, and in part in 0.3 | Hazardous | LLR-23, LLR-26, LLR-27. Section "When something fails" in `docs/RESULTS.md`. **Weak case:** two aircraft about 1 km apart, one of them lost. The loss is reported, but the drone goes on steering by the other one and by memory, and the NMAC ratio is <!--v nmac = sensor 2000 m, two aircraft 1000 m apart, one of them lost after 3 s-->0.319 (0.269 to 0.358)<!--/v-->, which does not clearly meet the 0.30 limit. If the tracker also moves the number of the lost one to the other, it is <!--v nmac = sensor 2000 m, two aircraft 1000 m apart, one lost and the other gets its number-->0.381 (0.334 to 0.427)<!--/v--> and fails |
| H8 | Heights from two different references | Traffic looks above or below when it is level | Hazardous | One reference is required (`docs/REQUIREMENTS.md`). Risk study rows with 27 m error |
| H9 | False track | Needless manoeuvre, or a turn away from real traffic | Major | LLR-20. Risk study row "one ghost track a minute" |
| H10 | Drone's own position wrong but believable (GPS error) | A sensor on the drone still sees traffic relative to it. ADS-B positions are compared with a wrong own position | Hazardous with ADS-B alone | Not covered here. The navigation system must report its accuracy |
| H11 | Wrong time stamps on tracks | Traffic is placed where it was or will be | Major | A track older than 5 s is refused. A wrong clock is not detected here |
| H12 | Radio link lost | None on avoidance | None | No link is used |
| H13 | Take-off, landing and hover | No avoidance below 5 m/s of airspeed | Hazardous | Not covered by the software. A person at each site clears the sky (`docs/OPERATION.md`) |
| H14 | More than eight aircraft at once | The ninth is not seen | Major | DEGRADED (LLR-17). The caller puts the most urgent first |

## Software level
H2, H7 and H8 are Hazardous in the usual ARP4761 table, and Hazardous points to **level B**. So level B is the starting point.

A lower level can be argued only from how rare a crossing is. On an ordinary day the known flights give about 0.03 near collisions per 100,000 flight hours without any avoidance, and each weekly hour of low helicopter flight adds about 0.8 (`docs/OPERATION.md`). After a disaster it can be 50 to 60, more than a thousand times the ordinary day. An error in the software matters only during such a crossing. Whether that reasoning is accepted is for the authority. This project does not claim it.

The evidence here was made with level C in mind and goes beyond it in places: coverage meets the level A measure. The independence that level B asks for is missing (`docs/DO178C.md`).

## Effect of losing the function
If the function is lost for a share p of the time, the total ratio is RR + p (1 - RR). With RR = 0.04 and p = 0.001 it is 0.041. The hardware that must reach p is outside this project.

## Assumptions to confirm
1. Another program checks that `daa_step` is called every second.
2. The autopilot follows the command within the delay in the risk study.
3. The height band comes from a terrain and obstacle source with its own checks.
4. The sensor reports when it last worked.
