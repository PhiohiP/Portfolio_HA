# Method and limits

**Question.** When a dead rocket stage is about to fall, what can honestly be said about when and where?

The full working protocol, with the rules frozen before scoring and every change made after, is in Indonesian in `PROTOCOL.id.md`.

## Two falls, 1,000 futures each
- **Sumenep, 26 September 2016.** Falcon 9 second stage, NORAD 41730. Start: Ted Molczan's published final orbit, 23:52 UTC the day before. Errors: 1 km in perigee, 10% in drag (1 sigma). Script: `ens.py`.
- **Sampit, 18 October 2026.** ZhuQue-2E second stage, NORAD 101070. Start: the last public orbit, 06:56:31 UTC. Drag is the unknown. The spread comes from three estimates that do not use the landing place: the decay rate in the orbit data, the 2016 stage scaled by size and mass, and the value that reproduces the public forecast of 08:37 UTC. Log mean 0.0057 m²/kg, standard deviation 0.70, used as they came out. Script: `zq_ens.py`.
- Gravity with J2 to J4, NRLMSISE-00 air density with observed space weather, Runge-Kutta steps. Breakup is set at 78 km. The falling piece after that has an assumed drag.

| Sampit, out of 1,000 | |
|---|---|
| Land inside the forecast window, 07:37 to 09:37 UTC | 279 |
| Still above 78 km when the window closes | 708 |
| Land in a box around Indonesia (11°S to 6°N, 95°E to 141°E) | 32 |
| Land within 50 km of Sampit | 1, at 27 km |

The stage was reported down at about 10:33 UTC. Both falls were worked out after the event, so neither is a prediction. With a spread this wide, a median close to the real time is partly luck.

## The neural network (`v2.py`)
- A recurrent network reads four days of drag history and corrects the time the physics gives. Five networks are averaged.
- Trained on 21,817 simulated cases, then on 5,732 real ones from 142 objects, all before 28 November 2026. Tested on 41 objects that fell in December and were kept out of training.
- Average error over lead time, per object: 0.209 for physics alone, 0.165 with the network, 21% lower. Bootstrap 95% interval of the gain: 0.005 to 0.092. Better on 25 of 41.
- 39 of the 41 are satellites. The two rockets gave mixed results.
- The "90%" ranges held only 78 to 85% of the reference times. They are too narrow.
- Reference times are each object's last orbit plus physics, not sightings.
- It was not used for Sampit, which had one public orbit instead of four days of them.

## Blind forecasts
`blind_forecasts.csv` holds forecasts for 61 objects that were still in orbit, made from data up to 24 December 2026, 01:30 UTC. They have not been scored yet.

## Data
Orbits: [Fallen by Tilak Kumar](https://github.com/Tilakkumar13/fallen), from CelesTrak, CC BY 4.0. 2016 orbit: [Ted Molczan, SeeSat-L](https://www.satobs.org/seesat/Sep-2016/0203.html). 2026 orbit and sightings: [Astronomical Society of Brunei Darussalam](https://bruneiastronomy.org/web/2026/10/2026-oct-18-space-debris-re-entry-over-brunei/). Forecast: [The Aerospace Corporation](https://aerospace.org/reentries/101070). Space weather: CelesTrak.

The scripts are the working ones. They expect the data folders above beside them, which are not included.
