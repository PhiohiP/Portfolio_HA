# Water loads, ground loads and float flooding

Limit loads from 14 CFR 23.471 to 23.533 and 23.751, applied to the flexible aircraft from phase 4. Six payload and fuel states, CG at 18, 25 and 32% of mean chord. Raw output: `results/water_ground.json`, `results/float.json`.

![Water and ground loads](../figures/water_ground.png)

## Critical results
| Item | Limit value | Case |
|---|---|---|
| Water load factor, step | 4.16 (4.61 at 5,079 kg) | 6,940 kg, 20 degree deadrise, 59 kt. Each float counts as a hull at half weight |
| Water load on one float | 142 kN step, 118 kN bow, 72 kN stern | Bow and stern values without the 0.8 reduction, which applies only to the aircraft |
| Wing root down-bending | -208 kNm | Step landing with most fuel, flexible aircraft. Flight gives -232 and governs |
| Wing root torsion, nose-down | -44 kNm | Step landing. Flight gives -58 |
| Forward fuselage bending | +307 / -328 kNm | Bow / stern landing. Flight gives +143 / -296 |
| Aft fuselage bending | +297 / -133 kNm | Stern / bow landing. Flight gives +316 / -16 |
| Aft fuselage torsion | 84 kNm | Side load on wheels (23.485) |
| Float bending at the struts | 249 kNm bow, 204 kNm stern | Float as a beam on two struts |
| Float bottom pressure, plating | 373 kPa bow keel, 187 kPa step keel | 23.533(b) |
| Float bottom pressure, frames | 123 kPa bow, 62 kPa step | 23.533(c) |
| One main wheel | 79 kN up, 34 kN aft | Level landing, n = 3.0 |
| One nose wheel | 37 kN up, 16 kN aft | Three-point landing |

## Findings
1. **Four compartments per float meet 23.751(b) but not 23.751(a)(2), and there is a light fix.** Paragraph (b) asks for at least four. Paragraph (a)(2) asks the aircraft to stay upright with any two flooded, and with four, all six pairs capsize it. Ten equal compartments without foam still lose one of 45 pairs at mid CG and three at aft CG. Ten equal compartments with foam in the two aft ones survive every pair; see "Float layout" below.
2. **Water landings size the fuselage, not the wing.** Forward fuselage bending exceeds the flight envelope in both directions, and aft fuselage down-bending is eight times the flight value.
3. **Between root and engine the water cases beat the flight envelope in torsion.** The wing box is sized by up-bending, so it does not change. The strength check uses the combined envelope.
4. **Flexibility matters.** Down-bending at the root grows from -157 to -208 kNm, and the rebound reaches +224 kNm, a load the rigid calculation misses completely.
5. **The rule load is a hard landing.** The impact theory needs 3.0 to 3.5 m/s sink speed (3 to 9 degrees trim) to reach 4.16 g. That is the ground-landing limit of 3.05 m/s or more, so the rule value covers more than a calm-water landing.
6. **The gear needs about 0.33 m of effective travel** for n = 3.0 at 3.05 m/s, or 0.41 m for the minimum n = 2.67.

## Float layout

![Float layout](../figures/float_fix.png)

Proposed: ten watertight compartments of equal volume per float, closed-cell foam filling 30% of compartment 9 and 70% of compartment 10. Equal volumes keep 23.751(b) satisfied. The step and the outside shape do not move, so the water loads above still apply.

The rule only says "reasonable assurance". This study's own test is stricter than just floating: heel 10 degrees or less and at least 0.10 m of righting arm left.

| Condition, all 45 pairs | Capsize | Largest heel | Smallest righting arm |
|---|---|---|---|
| Maximum weight, five CG positions | 0 | 2.3 deg | 0.23 m |
| CG 0.2 m higher | 0 | 2.4 deg | 0.24 m |
| Light, 5,100 kg | 0 | 1.4 deg | 0.93 m |
| Bow-heavy lines, aft CG | 8 | | |
| Bow-heavy lines, float 0.31 m further aft | 0 | 2.6 deg | 0.20 m |

- **Mass:** about 80 kg per aircraft: 44 kg of foam and 36 kg for twelve more bulkheads. It comes out of payload, because maximum weight is held. The flight loads were not rerun for this mass, which is about 1% of maximum weight. Foam at 32 kg/m3 is the common 2 lb/ft3 marine flotation grade; 3 kg per bulkhead is an estimate.
- **It depends on the hull lines.** If the real float carries more volume forward, this layout fails unless the float moves about 0.31 m aft. That would move the step and require new water loads. A lines plan settles it.
- **Foam ages.** Suppliers warn that years of immersion cost it buoyancy, so the foam needs a periodic inspection or weighing.
- Foam in compartment 10 alone (60%, 26 kg) also passes at maximum weight, but one pair falls below the 0.10 m limit if the CG is 0.2 m higher.
- Not covered: waves, wind, flooding while under way, and more than one float flooded.

## Checks
| Check | Result |
|---|---|
| Impact solver against the NACA Report 1103 fit, seven approach parameters | within 2.8% |
| Step draft at peak load, approach parameter zero | 0.6586, same as the report |
| Righting arm of a two-box float against the metacentre formula | within 3% |
| Slow pulse through the flexible model against the static load | within 1% |
| Force and moment transfer, inertia relief | closes to rounding |

The impact solver and the reported fit solve the same equation. This verifies the solution, not the physics.

## Assumed, not N219 data
- Hull lines, deck rounding, strut positions, step 0.35 m behind the nominal CG, wheel positions, wheel inertia, strut efficiency, stall speed with take-off flap 68 kt. Two float shapes were tried because the lines are unknown.
- **Strut spacing moves fuselage bending.** From 1.8 to 3.8 m spacing, bow landing gives 105 to 191 kNm and stern landing -180 to -260 kNm (static, no fuel).
- Deadrise 20 degrees everywhere, from one tunnel model. The float paper (IJTech 6280) lists 8.7 to 28.8 degrees by station, 11 at the step; The same table has printing errors, so it is not used. The runs below show what depends on it.

| Deadrise at every station | Step factor | Forward fuselage bending | Wing root, down | One float, up |
|---|---|---|---|---|
| 11 degrees | 6.32 | +483 / -498 kNm | -268 kNm | 215 kN |
| 20 degrees | 4.16 | +307 / -328 kNm | -208 kNm | 142 kN |
| 30 degrees | 3.06 | +209 / -233 kNm | -155 kNm | 104 kN |

At 11 degrees the fuselage loads rise by about half and the water landing, not the gust, sets wing down-bending. The wing box is sized by up-bending and still holds.
- Landing stall speed 59 kt is the landplane value. The float paper uses 45.4 kt, which would need a lift coefficient near 5.
- The impact theory assumes dry chines. The water reaches past the float edge here, so real peak loads at a given sink speed are lower.
- Capsizing uses float buoyancy only. Fuselage and wing buoyancy, which act once the deck is under, are left out.
- No aerodynamic damping in the landing response, 2% structural damping.

## Not done
Steering loads (23.499(d), (e)), drop tests, landing with flaps-down lift distribution, waves as such, retraction and door loads, water loads on wheels and wells.
