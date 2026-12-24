# Jatuh Sampit

**A dead rocket is falling, and nobody can say where. What do you tell people?**

A 3D story in two missions. You have the watch while a real rocket stage comes down, see 1,000 simulated futures burn out around the Earth, and decide what to say before anybody can be sure. "Jatuh" is Indonesian for fall. Sampit is a town in Borneo.

![A dead rocket stage above the night side of Earth](site/still.webp)

## The missions

| Mission | What fell | What you decide |
|---|---|---|
| Sumenep, 2016 | A Falcon 9 second stage. Its helium tanks landed on small islands off Madura | Whether to call the boats in, and whether to close the sky |
| Sampit, 2026 | A ZhuQue-2E second stage. A large metal plate landed on a palm oil plantation | Whether to give one time, when to go home, and what to call the thing they found |

A third mode, Beat the machine, asks you to guess when real objects fell in December 2026, against physics and a neural network.

## What it found

| Question | Answer |
|---|---|
| How good was the public forecast window for Sampit? | **279 of 1,000** simulated falls landed inside it. The real one came about two hours after its centre. |
| Did any simulated fall match the real place? | **One** landed within 50 km of Sampit. It was not adjusted to. |
| Does a neural network help? | On 41 objects from December 2026 its average error was **21% lower** than physics alone. Only two of them were rockets. |

Both Indonesian falls were worked out after they happened. They are reconstructions, not predictions. The people, calls and decisions are invented; "What is real" in the story lists which parts are.

## How it is made

| File | What it does |
|---|---|
| `site/main.js` | Orbit, Earth, the thousand futures, the story and the picture grade |
| `site/island.js`, `plant.js` | The beach in 2016 and the plantation in 2026 |
| `site/rocket.js`, `people.js` | The stage and the figures |
| `site/audio.js` | Every sound, synthesised |
| `site/ml.js` | Beat the machine |
| `analysis/` | Orbit and re-entry model, the network, the blind forecasts, and `NOTES.md` with method and limits |
| `art/` | Scripts that made the figures, the metal and the game's creatures |

## Run it

No build step. From the repository root:

```bash
python -m http.server 8000     # open http://localhost:8000/projects/jatuh-sampit/site/
```

## Data and licences

Orbits: [Fallen by Tilak Kumar](https://github.com/Tilakkumar13/fallen), from CelesTrak, CC BY 4.0. 2016 orbit: Ted Molczan, SeeSat-L. 2026 orbit: Astronomical Society of Brunei Darussalam. Forecast: The Aerospace Corporation. Identification: BRIN. Earth imagery: NASA GIBS. Figures: [MakeHuman](http://www.makehumancommunity.org) base mesh, CC0 1.0, with poses, clothes and hair made here. [three.js](https://threejs.org) r160 is in `site/lib/` under the MIT licence. Fonts: Six Caps and Archivo Narrow, SIL Open Font License.
