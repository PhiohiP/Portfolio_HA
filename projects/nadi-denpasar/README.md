# Nadi Denpasar

**What happens to an airport when its check-in system is attacked, and which backup saves the day?**

A 3D model of Bali airport where every dot is a passenger, a replay of the real September 2025 attack in Europe, a short game, and the analysis behind them. "Nadi" is Indonesian for pulse.

![Bali airport at dusk with its check-in system down](site/still.webp)

## What it found

| Question | Answer |
|---|---|
| Can you see the attack in open flight data? | Yes. On 20 September 2025 a typical Brussels flight left **76 minutes** after its usual time. Amsterdam: 3 minutes early. |
| What if it hit Bali? | In the model, a typical flight leaves about **1 h 50** late (middle 80% of runs: 1 h 30 to 2 h 50). |
| Which single backup helps most? | Offline passenger lists, best in 59 of 60 runs, if they halve the extra time. |

The outage in Bali is invented. This project is about recovery and says nothing about how to attack a system.

## Run it

No build step. From the repository root:

```bash
python -m http.server 8000     # open http://localhost:8000/projects/nadi-denpasar/site/
```

`analysis/` holds the working scripts, with paths shortened; `analysis/NOTES.md` has the method and limits.

## Data and licences

Flights: [adsb.lol](https://www.adsb.lol/docs/open-data/historical/), Open Database License 1.0; `site/europe.json` and `site/day.json` are derived databases under the same licence. Map: [Overture Maps](https://overturemaps.org), © OpenStreetMap contributors, ODbL. Routes: vradarserver standing data, CC0. Elevation: AWS Terrain Tiles. Airports: OurAirports.
