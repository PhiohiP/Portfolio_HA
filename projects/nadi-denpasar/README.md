# Nadi Denpasar

**What happens to an airport when its check-in system is attacked, and which backup saves the day?**

Walk through a 3D Ngurah Rai as its duty manager on the day check-in goes dark, fly over it, see the real September 2025 attack in Europe, and read the analysis behind it. "Nadi" is Indonesian for pulse.

![The duty manager facing the check-in lines at dusk](site/still.webp)

## What it found

| Question | Answer |
|---|---|
| Can you see the attack in open flight data? | Yes. On 20 September 2025 a typical Brussels flight left **76 minutes** after its usual time. Amsterdam: 3 minutes early. |
| What if it hit Bali? | In the model, a typical flight leaves about **1 h 50** late (middle 80% of runs: 1 h 30 to 2 h 50). |
| Which single backup helps most? | Offline passenger lists, best in 59 of 60 runs, if they halve the extra time. |

The outage in Bali is invented. This project is about recovery and says nothing about how to attack a system.

## How it is made

The people are eighteen realistic bodies built from the MakeHuman base mesh, dressed for Bali with cloth, head wraps and flowers made here, and moved by recorded human motion. The clouds are a small volumetric simulation, lit from six sides so that they follow the sun. Carvings are Balinese vines turned into real relief. A camera pass adds contact shade, floor reflections, sunbeams and the colour grade. The daytime sun is held low on purpose, so that every hour looks golden. The line at the desks is the queue model's own number for that minute, international hall only.

| File | What it does |
|---|---|
| `site/model.js`, `bali.js` | The queue model and the backups, shared with the analysis |
| `site/human.js`, `street.js` | People and everything they do |
| `site/post.js` | Contact shade, reflections, sunbeams, glow, colour |
| `art/` | The scripts that made the people, motion, clouds, leaves and carvings |
| `site/terminal.js`, `build.js`, `tex.js`, `plants.js` | The terminal and its garden |
| `site/world.js`, `crowd.js` | Southern Bali from open maps, light and sky, aircraft |
| `site/walk.js`, `shift.js` | Walking and the shift |

## Run it

No build step. From the repository root:

```bash
python -m http.server 8000     # open http://localhost:8000/projects/nadi-denpasar/site/
```

`analysis/` holds the working scripts, with paths shortened; `analysis/NOTES.md` has the method and limits.

## Data and licences

Flights: [adsb.lol](https://www.adsb.lol/docs/open-data/historical/), Open Database License 1.0; `site/europe.json` and `site/day.json` are derived databases under the same licence. Map: [Overture Maps](https://overturemaps.org), © OpenStreetMap contributors, ODbL. Routes: vradarserver standing data, CC0. Elevation: AWS Terrain Tiles. Airports: OurAirports.

People: [MakeHuman](http://www.makehumancommunity.org) assets, CC0 1.0. Surfaces and leaves: [Poly Haven](https://polyhaven.com), CC0 1.0. Motion: the data used in this project was obtained from mocap.cs.cmu.edu; the database was created with funding from NSF EIA-0196217. BVH conversion by Bruce Hahne.
