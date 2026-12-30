# Requirements

Item: the avoidance core in `src/`. It takes tracks and ownship state, and returns alerts and one avoidance command per second. The sensor, tracker, radio link and autopilot are outside the item.

## System level

| ID | Requirement | Where it comes from |
|---|---|---|
| SYS-1 | The aircraft shall detect and avoid other aircraft before it may fly beyond visual line of sight | PM 37/2020 (Indonesia) |
| SYS-2 | Well clear is 2000 ft horizontally or 250 ft vertically. A near mid-air collision (NMAC) is within 500 ft and 100 ft | Lincoln Laboratory small UAS well clear study; ASTM F3442 |
| SYS-3 | Risk ratio against aircraft with ADS-B Out: NMAC at most 0.18, loss of well clear at most 0.40 | ASTM F3442/F3442M-23 |
| SYS-4 | Risk ratio against other aircraft: NMAC at most 0.30, loss of well clear at most 0.50 | ASTM F3442/F3442M-23 |
| SYS-5 | The aircraft turns at 10 deg/s, climbs or descends at 500 ft/min or more, and flies at 50 kt or more. SORA Annex D asks for 3 deg/s; this design needs more | JARUS SORA Annex D; this design |
| SYS-6 | A command is flown without a pilot in between, within 2 s in total | Risk study: 3 s still meets the limits with a 2 km sensor. 8 s needs a 3 km sensor and leaves little room |

The limits are those of the 2023 edition, as quoted in public reports. The active edition is F3442-26. Using the older one is assumption A1 in `docs/ASSUMPTIONS.md`.

## High level

| ID | Parent | Requirement |
|---|---|---|
| HLR-01 | SYS-1 | Accept up to eight tracks once per second and leave out any that are invalid or older than 5 s |
| HLR-02 | SYS-2 | Predict loss of well clear on straight paths |
| HLR-03 | SYS-1 | Give a caution at 60 s and a warning at 25 s before predicted loss of well clear |
| HLR-04 | SYS-3 SYS-4 | Start avoiding when the mission path comes within 12 % of the well-clear volume in the next 25 s, seen in two of the last three cycles |
| HLR-05 | SYS-3 SYS-4 | Command the smallest departure that keeps the well-clear volume, enlarged by 25 %, clear for 40 s, also if the traffic starts a standard turn to either side. If none does, command the largest predicted separation and say so |
| HLR-06 | SYS-5 SYS-6 | Command only headings on a 10 degree grid and heights inside the band allowed at this place |
| HLR-07 | SYS-3 SYS-4 | Keep a command while it is safe, reverse it only for a clear gain, and end avoidance only after five clear seconds |
| HLR-08 | SYS-1 | Report any lost, invalid or excess data. Never fail silently |
| HLR-09 | SYS-1 | Use no heap, no recursion and no unbounded loop |
| HLR-10 | SYS-1 | Allow for wind |
| HLR-11 | SYS-1 | Losing sight of traffic, losing the sensor, or a few seconds of bad own data during a manoeuvre shall not end or reverse the manoeuvre |
| HLR-12 | SYS-4 | Trust a measured climb rate only as far as it is accurate |

## Low level

| ID | Parent | Requirement |
|---|---|---|
| LLR-01 | HLR-08 | A range check rejects values outside the limits, NaN and infinity |
| LLR-02 | HLR-08 | A state is valid only when all six values are in range |
| LLR-03 | HLR-02 | Conflict is true when some time in the window puts the relative position strictly inside the cylinder |
| LLR-04 | HLR-06 | Find the grid heading nearest to a velocity |
| LLR-05 | HLR-06 | The turn between two grid headings is the short way, -17 to 18 steps |
| LLR-06 | HLR-06 | One step moves one grid heading toward the target |
| LLR-07 | HLR-06 | One step moves the height by 2.54 m at most and stops at the target |
| LLR-08 | HLR-04 | The separation measure is below 1 exactly inside the enlarged volume, and is capped at 100 |
| LLR-09 | HLR-04 | A candidate's score is its smallest separation measure over 40 one-second steps, all tracks and all paths of LLR-29 |
| LLR-10 | HLR-05 | Of the safe candidates take the cheapest: 2 per 10 degrees of turn, 12 more for going left, 6 for a height change. With none safe, take the highest score. The first one found wins a tie |
| LLR-11 | HLR-07 | The initial context has no advisory |
| LLR-12 | HLR-07 | Hold a command while its score is at least 1. In recovery change only for a gain above 20 %. End after five cycles in a row with the mission path at 1.2 or more |
| LLR-13 | HLR-03 | Set the alert level of each track from LLR-03 at 25 s and 60 s |
| LLR-14 | HLR-09 | One call is one complete cycle, and the same input and context give the same output |
| LLR-15 | HLR-08 | Bad ownship, wind, height band or mission data gives FAIL |
| LLR-16 | HLR-08 | A sensor silent for more than 3 s gives DEGRADED |
| LLR-17 | HLR-08 | More than eight tracks gives DEGRADED, and the first eight are used. The caller puts the most urgent first |
| LLR-18 | HLR-01 | Move each track forward by its age |
| LLR-19 | HLR-01 | A rejected track gives DEGRADED, and the others are still used |
| LLR-20 | HLR-04 | Start when the mission path scores below 0.8 over 25 steps, against traffic that flies straight on, in two of the last three cycles. The true well-clear boundary is at 0.64, because the measure is squared and uses the enlarged volume |
| LLR-21 | HLR-10 | Take heading and speed from ground velocity less wind, and add the wind back when flying a candidate |
| LLR-22 | HLR-06 | The candidate heights are the mission height and the lowest and highest heights allowed at this place |
| LLR-23 | HLR-11 | A track seen at least three times that disappears is flown on in a straight line for up to 25 s. While it is in the way of the mission or of the present path it is used like any other track and gives DEGRADED. It counts as found again when its number comes back within 305 m, to the side and in height, of the expected place (40 m and 5 m more for each further second out of sight), or when one live track stands in for it: a number not known before and inside the enlarged volume around the expected place, or a known number inside the NMAC volume around it. One track stands in for one aircraft only and takes over its count of sightings |
| LLR-24 | HLR-07 | A reversal is a heading change of 90 degrees or more, or a change between the lowest and highest height. It needs 1.5 times the score that another change needs, and a change of height between lowest and highest 3 times when the new command does not keep clear either |
| LLR-25 | HLR-12 | Multiply a climb rate by P / (P + sd x sd), with P = 1.5 x 1.5 (m/s)2 |
| LLR-26 | HLR-11 | When traffic in the way is lost, or the sensor is silent with no live track, do not end the advisory for 60 s, and do not change the command while no track is live. The hold ends when the lost aircraft is seen again, or, once it is out of the way, when a track appears that was not there before |
| LLR-27 | HLR-11 | When own data turn bad during an advisory, repeat the last command with FAIL for 10 s at most, then clear everything. Move the repeated height into the allowed band; when the band is unusable too, command the present height if it is known. Without an advisory, give no command |
| LLR-28 | HLR-06 | A mission height outside the allowed band is moved to the nearest end of the band and gives DEGRADED |
| LLR-29 | HLR-05 | Judge a command against three paths of each aircraft: straight on, and turning left or right at 3 deg/s for 10 s and then straight. The worst counts. The start and the end of an advisory use the straight path only |
| LLR-30 | HLR-08 | Give the cause of DEGRADED and FAIL as a sum of flags: sensor silent, aircraft lost, unusable track, too many tracks, mission height outside the band, own data unusable. No flag when the status is OK |

Heights are pressure heights with one reference for ownship, traffic and the allowed band. A sensor that measures height relative to the drone adds the drone's own pressure height. Two aircraft on different pressure settings differ by about 8 m per hPa, and the risk study shows what 27 m does.
