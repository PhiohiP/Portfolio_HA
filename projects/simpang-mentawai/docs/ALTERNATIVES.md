# Alternatives, and what is new here

## Ways to serve the health centres

| Way | Time, weather | Cost | What it cannot do |
|---|---|---|---|
| **More stock at each health centre** | Always there | Lowest. Some medicine expires | Blood, samples, rare items |
| Small test machines on site | Hours, no transport | A machine and its supplies at each centre. No price looked up | Tests that need the hospital laboratory, blood |
| Public boats | [3.5 hours](https://journeybeyondhorizon.com/how-to-get-to-the-mentawai-islands/) Padang to Tuapejat, selected days, cancelled in high seas | Rp 350,000 a seat to Tuapejat and 400,000 to Sikakap [in 2024](https://www.bucketlistly.blog/posts/how-to-get-to-mentawai) | Any day, any island |
| Chartered long boat, Tuapejat to Sikakap and back | 7 to 9 hours, not in high seas | $170 to $450, and $110 to $290 to Muara Siberut, estimated from fuel. Assumed: 12 to 18 litres an hour for each of three 40 hp engines, Rp 10,000 to 15,000 a litre, Rp 0.6 to 1 million for the crew. No published price was found | High seas |
| Scheduled aircraft | [40 minutes, one return flight a week](https://www.flightconnections.com/flights-from-pdg-to-rki) in September 2026 | Subsidised seat price | Only Rokot on Sipora |
| Helicopter | Fast, most weather | Highest. No price was found | Routine use |
| **Drone**, out and back | Two to three hours for 108 km each way, with a stop to refuel | $125 to $270 a flight at 750 flights a year, $380 to $820 at 250 (`need/range_cost.py`) | Patients, anything over a few kilograms |

**What the drone price is made of.** Two aircraft ($75,000 to $150,000 each) and two sensor sets ($60,000 each) over five years, plus a yearly running cost of $40,000 to $120,000. The running cost is **assumed**: pilots $12,000 to 36,000, maintenance 15,000 to 45,000, insurance 7,500 to 24,000, energy, permits and data link 5,500 to 15,000. Hydrogen comes on top: $3 to $24 a flight, assumed at $20 to $100 a kilogram. The two sensor sets are $96 of a flight at 250 flights a year and $32 at 750. (An earlier version gave half of that.)

**Against the boat.** Flights a year at which the drone costs the same as the chartered boat, from a cheap drone and a dear boat to the other way round, hydrogen included:

| Route | With the sensor sets | Without them |
|---|---|---|
| Muara Siberut, 63 km | 330 to 2,100 | 250 to 1,800 |
| Saumanganyak, 80 km | 270 to 1,800 | 200 to 1,500 |
| Sikakap, 108 km | 210 to 1,400 | 160 to 1,200 |

The demand guess is 230 to 620 for **all** routes together (`docs/PROBLEM.md`). So on price the boat wins in most of this range, and most clearly on short routes. The drone needs a reason other than price: days on which the boat cannot go, or hours that matter.

**A rule to decide.** Stock comes first. A drone is worth a closer study only if all three hold:
1. Items that cannot be stocked are needed urgently at least 20 times a month over all islands (about 210 a year is the lowest break-even).
2. The boat they would use costs more than about $170 a trip, or often cannot go.
3. DGCA accepts the first equipment stage in `docs/OPERATION.md`.

A World Bank study of islands in Lake Victoria points the same way: cost parity with boat and road at an aircraft price of about $19,000, while it takes $75,000 as the normal price, for at least 4 kg and 100 km (https://documents1.worldbank.org/curated/en/800891621396276151/txt/Unlocking-the-Lower-Skies-The-Costs-and-Benefits-of-Deploying-Drones-across-Use-Cases-in-East-Africa.txt).

## Ways to keep the drone away from aircraft

| Way | For | Against, on this route |
|---|---|---|
| People watching along the route | Simple, accepted everywhere | An 80 km route over sea needs dozens of people and boats |
| Closed airspace (NOTAM) | No equipment on the drone | A notice does not stop an aircraft that has not read it. Needs AirNav each time |
| Radar on the ground | Several products, no weight on the drone | One set sees 2 to 3 km of small aircraft, so a chain of sites is needed |
| ADS-B In only | Light and cheap, long range | Blind to every aircraft that does not send, and many low flyers do not |
| A pilot who steers after an alert | Keeps a person in charge | See the pilot rows in `docs/RESULTS.md`: 8 s of delay cost most of the margin |
| **Automatic avoidance on the drone** | Works without a link | Needs a sensor that sees all round, and an authority that accepts it |

A first service would start with a notice, ADS-B In and automatic avoidance, and add a sensor on the drone when the traffic asks for it. The stages and triggers are in `docs/OPERATION.md`.

## Avoidance software that exists

| Software | What it is | Why it is not simply used here |
|---|---|---|
| NASA DAIDALUS | Open reference for DAA guidance. Gives bands of safe and unsafe headings to a pilot | It says what is unsafe, not what to fly. It is C++ with dynamic memory. Used here as the yardstick |
| ACAS sXu (RTCA DO-396) | Optimised tables for small drones, the strongest existing answer | Not openly available. A company should look at it first |
| PX4 and ArduPilot avoidance | Open source, simple rules on ADS-B | No risk ratio against these limits was found |
| Commercial systems (Casia and others) | Sensor and avoidance in one box | Closed. A user cannot check the logic |

## What this project adds
1. **A measurement on Indonesian traffic.** Encounters are made from recorded low flights in Indonesia. A web search in December 2026 (Indonesian and English, "risk ratio", "detect and avoid", "Indonesia") found no earlier public one.
2. **One complete open chain.** Requirement, code, test, coverage, proof, planted errors and risk ratio can all be rerun from this folder.
3. **Choices that came out of the measurement**, each with its numbers: judging a command also against traffic that starts to turn, how far to trust a climb rate, and what to do when the traffic, the sensor or the drone's own data disappear in the middle of a turn.

What is not new: searching a small set of manoeuvres, several assumed intruder paths, the well-clear volumes, and the risk ratio method.
