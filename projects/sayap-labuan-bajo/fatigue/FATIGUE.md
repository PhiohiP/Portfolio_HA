# Fatigue and crack growth of the wing

![Controls and fatigue](../figures/controls_fatigue.png)

## Results
| Item | Result |
|---|---|
| Critical place | Lower skin at the wing root, 6,418 kg with payload and no fuel |
| Stress in level flight / once per flight / on the water | 43 / 64 / -11 MPa |
| Mean life | 194,000 flight hours |
| **Safe life**, scatter factor 8 for analysis | **24,300 flight hours** |
| Share of damage | gust 52%, ground-air-ground 36%, manoeuvre 12% |
| Crack from 1.27 mm to critical (156 mm at limit load) | 34,000 flight hours |
| First inspection, half of that life | 17,000 flight hours |
| Repeat inspection, half of the time from 12.7 mm to critical | 8,800 flight hours |

**Thicker plates bought this life.** The first box, sized for static strength alone, gave 11,500 hours. The present box carries 12% more plate than ultimate load needs. Another 10% less stress would give 41,900 hours, 10% more would give 14,600.

Short flights cost life: 20-minute flights give 20,200 hours, 90-minute flights 28,700. Many island routes are short, so this matters.

## Method
- Spectra: AC 23-13A Tables A1-6 (gust) and A1-8 (manoeuvre), twin-engine unpressurised general usage, which the circular also gives for short commuter flights. Landing impact and taxi are read from Figures A1-15 and A1-16.
- S-N: Figure A2-2, complete aluminium wings and tailplanes, digitised by eye. Figure A2-1 gives the same lives within 35%.
- Flight: 0.65 hours at 0.9 VC (171 KEAS, 198 KTAS at 10,000 ft), 129 nautical miles.
- Loads: flexible aircraft model, all wing stations inside 8 m. Gust bending per g is multiplied by 1.28, the ratio of the dynamic gust result to the manoeuvre result.
- Miner's rule, one ground-air-ground cycle per flight.
- Crack growth: single crack at a 4.8 mm hole, no retardation, rate fitted to measured 2024-T351 data in NASA/TM-2005-213907 (within 15% above 11 MPa sqrt(m); up to 65% fast at the lowest point).

## What this does not show
- **23.574 is not closed.** Commuter aircraft need damage tolerance supported by test evidence. This is analysis.
- The spectra come from landplanes. Waves, porpoising and salt corrosion are not in them. Doubling the water impact changed the life by less than 1%, but wave loading is a different spectrum.
- Assumed: hole size, detectable crack 12.7 mm, first flaw 1.27 mm, toughness 90 MPa sqrt(m), stress-ratio exponent 0.68, inspection factor 2. A 156 mm crack would pass two stringers at the root, so the real critical size needs a stiffened-panel analysis. A critical size of 50 mm would cut the time from 12.7 mm to critical by about a third.
- Tail, fuselage, float and engine-mount fatigue are not done.

## Sources
- FAA AC 23-13A, 29 September 2005
- NASA/TM-2005-213907, Forth, Wright, Johnston, 2005
