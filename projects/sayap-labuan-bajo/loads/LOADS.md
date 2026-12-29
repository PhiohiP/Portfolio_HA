# Flight, gust, roll, tail and engine-mount loads

2,280 distinct conditions: six payload and fuel states, three CG positions (18, 25, 32% of mean chord), four altitudes (sea level, 6,000, 12,000 and 20,000 ft), speeds from stall to VD. Limit loads. `results/load_cases.csv` holds 8,833 rows, because each of the dynamic gusts is stored at every instant where some station peaks.

![Loads](../figures/loads.png)

## Critical cases
| Load | Limit value | Case |
|---|---|---|
| Wing root up-bending | 476 kNm | Dynamic gust at VC, 6,418 kg, no fuel, 20,000 ft, 4.02 g |
| Wing root down-bending | -232 kNm | Dynamic gust at VC, 6,418 kg, no fuel, 20,000 ft, -2.07 g |
| Wing root torsion, nose-down | -58 kNm | Dynamic gust at VD, 6,418 kg, no fuel, 20,000 ft, -1.13 g |
| Highest load factor | 4.74 g | Dynamic gust at VC, lightest aircraft, 20,000 ft |
| Forward fuselage bending | -296 kNm | Dynamic gust at VC, no fuel, forward CG |
| Aft fuselage bending | 316 kNm | Manoeuvre at VD, no fuel, forward CG |
| Tailplane | +26 / -52 kN | Full elevator at VA (23.423(a)) |
| Fin | 21.8 kN | Full rudder at VA (23.441(a)(1)) |
| Fin, commuter sideslip case, estimate | about 60 kN | 15 degrees of sideslip at VD (23.441(b)); see below |
| Wing root with flaps down | 213 kNm | 2 g at VF, 112 kt |
| Flap, one side | 10.5 kN | 25 ft/s head-on gust with slipstream at 75% power, 1 g |
| Aileron | 8.1 kN, 0.95 kNm at the hinge | VC, 14.7 degrees |

## Findings
1. **Gusts size the wing.** The gust gives 476 kNm at the root; the worst manoeuvre gives 365 kNm.
2. **The lightest aircraft has the highest load factor but not the highest wing bending.** Bending peaks with full payload in the fuselage and no fuel in the wing, at 6,418 kg.
3. **High altitude is worse.** The rule keeps the full gust speed from sea level to 20,000 ft, and thin air gives less relief. The first issue of this study stopped at 12,000 ft and was too low by about 7%.
4. **The rule's gust formula is not conservative here.** The dynamic solution gives 3 to 19% more load factor. The formula allows heave only. This model also pitches and flexes. The design uses the higher value.
5. **Shorter gusts are worse than the rule's.** The rule fixes the half-length at 12.5 chords, 26.6 m. At 15 m the root sees 522 kNm, 10% more. The increase is larger outboard, 17% at 4.2 m, and the wing box margin falls to -0.04: it would just fail (see [STRENGTH.md](../aeroelastic/STRENGTH.md)). A transport-aircraft rule would have asked for this sweep.

| Gust half-length, m | 9 | 12 | 15 | 20 | 26.6 (rule) | 35 | 50 | 107 |
|---|---|---|---|---|---|---|---|---|
| Root bending, kNm | 469 | 509 | 522 | 511 | 476 | 436 | 402 | 313 |

6. **Flaps-down cases do not size the wing.** 23.345 asks for 2 g, 25 ft/s gusts, a head-on gust and slipstream at VF. The highest root bending is 213 kNm.

## How the wing was sized
The box plates carry the bending envelope at ultimate load with 12% reserve at every station. The compression allowable comes from a buckling calculation of the stiffened panel, not from a fixed number. Loads and stiffness were iterated until root bending changed by less than 1%: 463, 478, 476 kNm. The box weighs 384 kg.

| Issue | Root bending | Box | What changed |
|---|---|---|---|
| Phase 3 estimate | 355 kNm | 286 kg | Schrenk lift, no dynamics |
| Phase 4, first issue | 437 kNm | 341 kg | Dynamic gust to 12,000 ft, 20 elastic modes, 280 MPa assumed |
| Now | 476 kNm | 384 kg | 20,000 ft, 40 modes, panel allowable, 12% reserve |

## Errors found by review and corrected
- **Altitude.** Gusts stopped at 12,000 ft; 23.333(c) goes to 20,000 ft.
- **Too few elastic modes.** Twenty modes gave 3.5% less root bending than 30, 40, 60 or 80. The study now uses 40, and a test compares 40 with 70.
- **Aileron chord.** Six chordwise boxes made the aileron 33% of the chord instead of 25%. There are now eight.
- **Rough-air speed for the fin.** The fin gust used 130 kt; the study's own VB is 135 to 150 kt.
- **Case count.** The first issue quoted 7,690 cases. Most of them were instants of the same gusts.
- Earlier: the wing had no zero-lift angle, and the section moment was not scaled with Mach number.

## Airfoil
![Section fit](../figures/airfoil_fit.png)

The section was identified as LS(1)-0417 MOD from a CAD section supplied by the author. Between the nose and the flap cove it matches the published contour at 2.35 m chord with 1.9 mm RMS and 3.4 mm maximum error. The nose is deeper than the published shape and the aft lower side is a flap cove, so the raw contour looks 20% thick on a 2.0 m chord. It is the 17% section without its flap. The setting angle comes out at 2.0 degrees if the file axis is the aircraft axis. The same airfoil is assumed along the whole span.

## Checks
| Check | Result |
|---|---|
| Manoeuvre limits against published N219 limits, flaps up | +3.04 / -1.22 here, +3.0 / -1.2 published |
| Gust solver with heave only against the 23.341 formula | 2.948 against 2.955 g light; 2.316 against 2.293 g heavy |
| Root bending by short formula, rigid wing | see [HAND_CHECKS.md](../compliance/HAND_CHECKS.md) |
| Root bending with 40 against 70 elastic modes | within 0.5% |
| Force and moment balance after trim | zero to rounding |

## Weak points
- **The section moment is computed, not measured.** -0.084 at zero lift comes from NeuralFoil for the published LS(1)-0417 MOD contour. The deeper nose of the N219 section would make it about -0.10, which adds about 9 kNm to root torsion at VD. NASA TP-1919 holds wind tunnel values and should replace it.
- Gust response depends on fuselage and float pitching moment, estimated by slender-body theory. Without it the dynamic load factor drops about 11%. The spread is in `results/uncertainty.json`.
- Lift is linear. At 3.04 g near stall the lattice keeps a straight lift line up to stall, where real flow starts to separate.
- Aileron (62 to 95% span, 25% chord, 20 degrees), elevator (25 up, 15 down) and rudder (25 degrees) travel are assumed. The tailplane down-load is a linear, no-pilot-limit upper value.
- Propeller inertia and engine mass are estimates, so mount loads are indicative.

## Not done
Engine failure (23.367), sudden engine stoppage and maximum engine acceleration (23.361(b)), gust with gyroscopic load on the mount (23.371(c)), tie-down loads (23.415(c)), tabs (23.407, 23.409), secondary controls (23.405).

## The commuter sideslip case
23.441(b) asks commuter aircraft to hold the largest sideslip the rudder can give, from VA to VD, and then return the rudder to neutral. With constant pilot force the linear model gives 54 degrees at VA, 29 at VC and 15 at VD. The first two are past fin stall and mean nothing. The value at VD is inside the linear range and gives **about 60 kN on the fin, 2.7 times the rudder kick**.

It rests on weak directional stability from an assumed body moment, so it is an estimate and not a design load. It probably governs the fin and the rear fuselage. The fuselage loads above do not include it.

## First check of the tail
All tail loads assume aerodynamic balance or tabs, so that full control travel is available. They are upper values. `scripts/32_tail_strength.py` compares root sections with the panel allowable, using a stringer twist factor from a shell run of a tail panel.

**The tailplane root in the model fails: margin -0.52 at ultimate load** with 1.4 mm plates. It needs 1.9 mm, or 2.2 mm with one side in the slipstream. The proposal is 2.4 mm for tailplane and fin. It adds about 44 kg. `scripts/37_tail_plate_check.py` reran the two cases that matter with those plates: root gust bending stays 476 kNm and flutter with free controls stays 175 m/s.

## Tailplane and fin together (23.427)
The tailplane sits on the fin, so its roll goes into the fin root. `scripts/39_tail_combined.py` takes fin force and tailplane roll from one lattice solution, condition by condition.

| Condition | Fin force | Tailplane roll | Fin root bending | Tailplane load in the same condition |
|---|---|---|---|---|
| Rudder kick at VA | 21.8 kN | 6.5 kNm | 47.6 kNm | -4.7 kN |
| 15 degrees of yaw at VA | 16.6 kN | 6.3 kNm | 38.1 kNm | -4.7 kN |
| Lateral gust at VB | 16.1 kN | 6.1 kNm | 36.8 kNm | -4.7 kN |
| Commuter sideslip at VD, estimate | 59.7 kN | 22.8 kNm | 137 kNm | -22.2 kN |
| Full elevator at VA, 100% and 80% | 0 | 8.9 kNm | 8.9 kNm | -46.6 kN |

With 2.4 mm plates the lowest fin margin is +0.22, in the sideslip estimate. The lateral gust together with the largest vertical gust gives 34 kNm at the tailplane root, below the 44 kNm of the elevator case. The slipstream edge just reaches the tailplane. As a bound, one side sits fully in the slipstream of take-off power at VA: dynamic pressure up 51% over 60% of the half-span. The root bending rises to 57 kNm and the margin with 2.4 mm plates is +0.18. Propeller swirl on the fin and the joint itself are not covered.

## Control system loads
`scripts/36_control_system.py` covers 23.393 to 23.399 and the hinge moments of 23.415. Gearing, wheel size and surface weights are assumed.

| Control | 125% of hinge moment, unbalanced surface | One pilot, the most | Both pilots, 75% each (23.399(b)) | Ground gust, 88 ft/s |
|---|---|---|---|---|
| Ailerons | 2,375 Nm, pair | 455 Nm | 682 Nm | 208 Nm each |
| Elevator | 2,968 Nm | 515 Nm | 772 Nm | 597 Nm |
| Rudder | 2,464 Nm | 206 Nm | 309 Nm | 716 Nm |

The two-pilot case sizes the control runs. The wheel must also take a single tangential force of 79 lbf (23.397(b), 1.25 times the couple force) and one hand at 100 lbf in pitch. No autopilot is assumed. Without balance or tabs one pilot could hold only 2.6 degrees of rudder at VA; the 60 kN sideslip estimate would be about 6 kN. The hinge moments must be computed again once the balance is designed.
