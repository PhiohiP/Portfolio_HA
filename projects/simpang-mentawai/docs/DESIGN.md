# Design

One function, `daa_step`, runs once per second. It has no other entry point except `daa_init`.

1. **Check** ownship, wind, height band and mission data. Bad data ends the cycle with FAIL.
2. **Tracks.** Check each one, move it forward to now, and reduce a climb rate that is not known well (LLR-25).
3. **Memory.** An aircraft seen before and missing now is flown on in a straight line for up to 25 s, if it was seen three times. It counts only while it is in the way, and not when a live track stands in for it (LLR-23). A track that is new this second may do so anywhere near the expected place. One that was there before is another aircraft, unless both are in one place. Its own number counts only when the track is within reach of the expected place, because trackers can move numbers.
4. **Alerts.** For each track, the time until it would come inside 2000 ft by 250 ft.
5. **Mission check.** Fly the mission heading forward for 25 s, against traffic that flies straight on. If the result is too close in two of three cycles, an advisory starts.
6. **Search.** Fly 36 headings times 3 heights forward for 40 s, with the drone's own turn and climb rates and the wind, against three paths of every aircraft: straight on, and a standard turn to either side for 10 s (LLR-29). Take the smallest departure that keeps 1.25 times well clear. If none does, take the one with the most room and say so ("recovery").
7. **Hold.** A command that still works stays. A reversal needs a clear gain, and a change from lowest to highest a larger one. When the traffic behind it is lost, the advisory does not end for 60 s (LLR-26). When own data are bad, the last command is repeated for 10 s, with its height moved into the allowed band (LLR-27).
8. **Say why.** DEGRADED and FAIL come with flags for each cause (LLR-30), because the rest of the drone must react differently to each.
9. **End** after five seconds in a row in which the mission path has 1.2 times the room (squared measure).

## The separation measure
`max(horizontal / 762 m, vertical / 95.25 m)` squared. 1 is the edge of the enlarged volume, 0.64 the edge of the true one. Squares avoid the square root.

## Turning traffic without extra memory
After k seconds an aircraft that turns at a fixed rate has moved by its velocity, rotated and scaled: `along(k)` times the velocity to the front, `side(k)` times it to the side. The two sums are the same for every aircraft, so they are kept once for each step of the forecast, with four multiplications a step.

## Why these choices
- **A search, not a formula.** Turn rate, wind, several aircraft and three heights are easy to put in, and the whole search can be checked against an independent one and proved.
- **Heading and height, no speed change.** A winged drone at 50 kt has little speed to give.
- **Known limit: a forgotten aircraft beside a live one.** The memory of a lost aircraft ends after 25 s. With another aircraft live, the drone may then turn home toward the forgotten one. In 1,344 made-up pair scenes of a reviewer this ended in a loss of well clear 95 times, each time after the loss had been reported. A longer memory would fly a turning helicopter too far from where it is.
- **10 degree steps.** Half a step costs at most 0.4 % of speed and little room.
- **Squared numbers, fixed loops, no library.** Same output bits on the PC and on the target.
- **Parameters** come from `sim/tune.py` on January to June recordings, by a rule written in the file. Results are in `results/tuning.txt`.
