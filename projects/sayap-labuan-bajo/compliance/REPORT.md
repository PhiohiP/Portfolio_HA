# N219-class amphibian: loads and structures report

Issue 2, 29 December 2026 · Heart Alphionanda, Institut Teknologi Bandung

This is a simulated study of the loads, strength, flutter, fatigue and float stability of a 19-seat amphibian, checked against 14 CFR Part 23.

**The tailplane root, as modelled, does not hold ultimate load: margin -0.52. It needs thicker plates. The proposed 2.4 mm instead of 1.4 gives +0.54.** This case assumes full elevator, which needs aerodynamic balance or tabs.

With the nominal assumptions, the simulated wing and floats stay within the Part 23 limits checked here, for full gusts from sea level to 20,000 ft. Two plausible variations do not: a softer outer wing flutters at 145 m/s where 163 is required, and a fuller float bow capsizes with some pairs of compartments flooded. The lowest wing margin is 0.15. With pinned panel ends it is 0.14, and about 4% of the samples in the uncertainty study fail. A gust shorter than the rule asks for takes it to -0.04. No paragraph is shown compliant, because nothing has been tested or independently reviewed.

## Status

21 of the 108 applicable entries have a result for this aircraft. Another 32 have loads, but the strength of the part was not checked in full.

| Status | Entries | Meaning |
| --- | --- | --- |
| Analysed | 21 | The result the paragraph asks for exists, with stated assumptions. Not independently reviewed |
| Loads only | 32 | The load is defined. Strength of the part that carries it was not checked in full |
| Open | 43 | No complete evidence, or a test is needed |
| Out of scope | 12 | Needs a detail design or cabin design |
| Not applicable | 21 | The configuration does not have the feature, or another route was chosen |
| Total | 129 |  |

The compliance matrix lists every entry with its method, evidence and result.

## Aircraft and basis

The basis is 14 CFR Part 23 through Amendment 23-62, commuter category. It stands in for Indonesia's CASR Part 23, which is KM 25 of 2001 as amended by PM 45 of 2014. The 2001 text was not found. A real float version of the N219 would be judged as a changed product, probably a significant change. [BASIS.md](BASIS.md) gives the reasons and the points to agree with the authority.

| Item | Value |
| --- | --- |
| Layout | High wing, twin turboprop, twin amphibious floats, 19 passengers |
| Maximum weight, take-off / landing | 7,030 / 6,940 kg |
| Maximum zero wing fuel weight | 6,418 kg |
| Wing area and span | 41.5 m², 19.5 m |
| Wing section | LS(1)-0417 MOD |
| Design cruising speed VC | 190 kt EAS, the rule minimum |
| Design dive speed VD | 264 kt EAS, the rule minimum |
| Altitude covered | Sea level to 20,000 ft |
| Floats | 9.4 m long, 6.8 m³ each, 4.21 m apart |

The geometry comes from published figures and one CAD wing section supplied by the author. Speeds published for the N219 are lower (154 and 193 kt at 12,000 ft), so the speeds here are conservative for gust and flutter.

## Loads

Gusts size the wing and water landings size the forward fuselage. The study ran 2,280 distinct flight conditions and 456 water and ground cases on a flexible aircraft model.

| Limit load | Value | Case |
| --- | --- | --- |
| Wing root bending, up | 476 kNm | Gust at VC, 6,418 kg, no fuel, 20,000 ft, 4.02 g |
| Wing root bending, down | -232 kNm | Down gust, same weight and altitude, -2.07 g |
| Wing root torsion, nose down | -58 kNm | Gust at VD, no fuel, 20,000 ft |
| Forward fuselage bending | +307 / -328 kNm | Bow and stern water landing |
| Aft fuselage bending | +316 kNm | Manoeuvre at VD, forward centre of gravity |
| Tailplane | +26 / -52 kN | Full elevator at VA |
| Fin | 21.8 kN | Full rudder at VA (23.441(a)) |
| Fin, commuter sideslip case, estimate | about 60 kN | With balance or tabs; about 6 kN without. 15° of steady sideslip at VD, rudder back to neutral (23.441(b)). Linear estimate, not a design load. It would bend the fuselage sideways by about 490 kNm at the centre of gravity, against 177 for the rudder kick |
| Water load factor at the step | 4.16 | 6,940 kg, 20 degree deadrise |
| One main wheel, up | 79 kN | Level landing at 3.0 g |

The rule's gust formula is not conservative here. The dynamic solution gives 3 to 19% more load factor, because the aircraft also pitches and flexes. The design uses the higher value.

![Up-bending of the wing at limit load: the dynamic gust is highest](../figures/bending.png)

## Flutter and controls

Two speeds matter: 163 m/s is required (1.2 VD, 23.629(c)). The lowest flutter speed is 241 m/s with controls locked, and 175 m/s with balanced controls that are free or on the published 3.25 Hz hinge. The second margin is 7%. It is on the safe side: with more chordwise boxes in the wing the speed rises to 184 m/s.

| Check | Result |
| --- | --- |
| Flutter, controls locked, worst loading and altitude | 241 m/s |
| Balanced controls, free or at 3.25 Hz | 175 m/s |
| Propeller whirl flutter, 1,600 to 2,200 rpm | 298 m/s or more |
| Aileron reversal, wing torsion 20% softer | 270 m/s |
| Aileron free, 75% balanced | Flutter at 39 m/s |
| Balanced aileron at a hinge frequency of 10 to 25 Hz | Flutter at 111 to 162 m/s |

The last two rows drive the design rules below. Flight flutter tests remain mandatory under 23.629(b).

![Flutter speed against mass balance with the control disconnected](../figures/balance.png)

## Wing strength and fatigue

The wing box holds ultimate load with a margin of 0.15 or more. That uses a stringer layout that can be built, and it includes stringer twist and skin shear. A shell model of the box, solved in MYSTRAN from a Nastran deck, gives the same tip deflection within 2% and skin stresses 3 to 8% lower.

| Item | Result |
| --- | --- |
| Lowest margin at ultimate load, compression panel | 0.15 at 4.2 m |
| Lowest margin, spar web shear | 0.52 |
| Lowest margin, tension with shear | 0.72 |
| Box mass | 384 kg |
| Safe life, scatter factor 8 | 24,300 flight hours |
| Crack growth from 1.27 mm to critical | 34,000 flight hours |
| First inspection, then repeat | 17,000, then every 8,800 flight hours |

The compression allowable comes from a calculated stiffened panel in 7075-T6. A buckling run of one panel bay in MYSTRAN showed that the Z stringers twist, which costs about half of the elastic column stress at the end fixity used here. The loss depends on the bay length, so five lengths were run, and one bay with clamped ends. The layout answers with 21 thicker stringers and ribs every 250 mm. If the panel ends were fully pinned, the margin would be 0.14. The spar webs need stiffeners, since bare webs would buckle well below limit load. A first check of the tail root sections shows the tailplane fails with the 1.4 mm plates of the stiffness model; it needs 1.9 mm, or 2.2 mm with one side in the slipstream. The fin needs 2.1 mm if the sideslip estimate holds. The proposal is 2.4 mm for both: +0.54 for the tailplane, +0.18 with one side in the propeller slipstream, and +0.22 for the fin estimate. Fuselage, floats and fittings were not checked for strength.

## Float layout

Ten equal compartments per float, with foam filling 30% of the ninth and 70% of the tenth, keep the aircraft upright with any two flooded in calm water. Four compartments meet the minimum number in 23.751(b) but fail 23.751(a)(2): every pair capsizes the aircraft.

| Condition, all 45 pairs | Capsize | Largest heel | Smallest righting arm |
| --- | --- | --- | --- |
| Maximum weight, five centre of gravity positions | 0 | 2.3° | 0.23 m |
| Centre of gravity 0.2 m higher | 0 | 2.4° | 0.24 m |
| Light, 5,100 kg | 0 | 1.4° | 0.93 m |
| Fuller bow, aft centre of gravity | 8 |  |  |
| Fuller bow, float 0.31 m further aft | 0 | 2.6° | 0.20 m |

![Four compartments against ten with foam](../figures/float_fix.png)

The fix costs about 80 kg of payload: 44 kg of foam and an estimated 36 kg for twelve more bulkheads.

## How sure are these verdicts?

Each assumption was varied over a range set by judgement or by published scatter. The last column is the share of samples that fail in those ranges. It is not a probability for a real aircraft. For the righting arm the nominal value is already the worst centre of gravity and the finest hull mesh, so most samples lie above it. The crippling curve drives the wing spread, followed by stringer twist. That curve comes from published tests, but this study has not checked it independently, so it decides how real the 0.15 margin is. A panel test would settle it. For flutter the worst of 80 samples is 163.1 m/s, only just above the requirement; with no failure in 80 samples the true share could still be about 4%. Wing torsion drives it.

| Verdict | Nominal | 5 to 95% range | Samples failing |
| --- | --- | --- | --- |
| Wing panel margin at ultimate | 0.15 | 0.01 to 0.24 | 3.7% |
| Aileron flutter speed, balanced, 163 m/s needed | 175 m/s | 167 to 196 m/s | 0% |
| Safe life, flight hours | 24,300 | 16,000 to 38,000 | no fixed limit |
| Righting arm, worst flooded pair | 0.23 m | 0.24 to 0.51 m | 0% |

Outside these ranges sit the assumptions that could reverse a verdict:

| Assumption | If it is wrong | What settles it |
| --- | --- | --- |
| Outer wing torsion stiffness | A published 14.9 Hz mode could mean a soft outer wing. Flutter would fall to 145 m/s | Ground vibration test |
| Float hull lines | With a fuller bow, eight pairs capsize it unless the float moves aft | Float lines plan |
| Deadrise of 20 degrees at the step | Another paper lists 11 degrees. The step load factor would be 6.32, not 4.16, and forward fuselage bending would rise from 328 to 498 kNm | Float lines plan |
| Float volume of 6.8 m³ net of wheel wells | If wells take 0.47 m³ per float, the 80% reserve is gone | Float lines plan |
| Aileron mass and hinge position | The flutter margin moves by up to about 10% | Surface drawings |
| Landplane fatigue spectra | Waves and salt corrosion are not covered | Measured seaplane loads |
| CASR 23 matches the 2014 US text | Some paragraphs could differ | KM 25 of 2001 |

## Design rules from the analysis

- Balance ailerons, elevators and rudder to 100% of their hinge mass moment, and hold the weights to 24 g (23.659).
- Build the ailerons at about 8 kg/m². At a typical 6 kg/m² the flutter margin is only 3%.
- Keep the aileron hinge frequency at 3.25 Hz or less, or at 30 Hz or more.
- Keep the engine pitch mode above about 4.7 Hz. Below that, whirl flutter starts under 163 m/s.
- Build ten equal compartments per float, with foam in the two aft ones. Inspect or weigh the foam periodically.
- Give the landing gear about 0.33 m of effective travel for a 3.0 g landing.
- Use 7075-T6 upper panels with 21 stringer bays and ribs every 250 mm, and fit stiffeners to the spar webs.
- Give the tailplane and fin roots plates of 2.4 mm. This adds about 44 kg. A rerun shows the same wing bending and flutter speeds.
- Fit aerodynamic balance or servo tabs. The tail loads in this report assume them, so that full control travel is available. Without them the largest pilot force of 23.397 holds only 8 to 19% of the hinge moments, with the gearing assumed here: about 2.6 degrees of rudder at VA. The commuter sideslip estimate would then fall from 60 to about 6 kN. The tailplane root would still fail, in a gust, with a margin of -0.31.

These changes are not in the mass model:

| Item | Added mass |
| --- | --- |
| Extra ribs, 250 instead of 375 mm apart (24 ribs, 1 mm webs) | about 20 kg |
| Ailerons at 8 kg/m² instead of the lighter wing-mass value | 14 kg |
| Tailplane and fin plates | about 44 kg |
| Float bulkheads and foam | about 80 kg |
| **Total** | **about 160 kg, 2.3% of take-off weight** |

The take-off weight is fixed, so this comes out of payload or fuel. If the mass were simply added instead, the gust bending at the root would rise by 1.3% to 482 kNm and flutter with balanced controls would stay at 175 m/s.

## What is still open

More analysis could still add evidence for these:

- Engine failure (23.367)
- Sudden engine stoppage and maximum acceleration (23.361(b)), gust with gyroscopic load on the mount (23.371(c))
- Tie-down loads (23.415(c)), tabs (23.407, 23.409) and secondary controls (23.405)
- Strength of the tail beyond its root sections, and of the fuselage, floats, fittings and engine mounts
- Fatigue of anything other than the wing lower skin

Only tests or test data can close these:

- Sideslip data for the commuter fin case (23.441(b))
- Static strength (23.305, 23.307, 23.641, 23.651)
- Vibration and flight flutter tests (23.629(a), (b))
- Gear drop tests (23.723 to 23.727)
- Float leak and flotation tests (23.751)
- Fatigue and damage tolerance (23.573, 23.574)

## How the tools were checked

| Tool | Checked against |
| --- | --- |
| Trim, manoeuvre and gust loads | DLR Loads Kernel on its DC-3 model; a short formula for root bending |
| Flutter solver | DLR model, the published Goland wing (0.2%), and N219 wind tunnel and Nastran results |
| Wing box | Shell model in MYSTRAN, 5,876 and 22,880 elements; buckling run of one panel bay |
| Gust response | The 23.341 formula, within 1% with heave only |
| Crack growth rate | NASA 2024-T351 measurements, within 15% above 11 MPa√m |
| Whole code base | 241 automated tests; 67 of 67 deliberately planted errors caught, three of them only after a gap in the tests was closed. This list was written alongside the tests; a separate reviewer's own errors were caught 15 times out of 20, then 6 out of 12 and 5 out of 12 as they moved to weaker spots; tests were added after each round |

The comparison with the N219 tunnel model is mixed. It agrees when the wing holds fuel, and is up to 45% low with an empty wing. The unsteady air loads in the DC-3 checks come from the same lattice code, so those checks verify the solution, not the aerodynamics.

## Changes since issue 1

Three AI reviewers checked issue 1. They found gusts stopped at 12,000 ft instead of 20,000, loads 3.5% low from too few elastic modes, a compression allowable that was assumed and not derived, and a flutter search that stopped too early. The wing was resized: root bending rose from 437 to 476 kNm and the box from 341 to 384 kg. The old flutter count also reported roots that do not exist at some mode counts; its frequency grid is now finer.

## Sources

- [14 CFR Part 23, 2014 edition](https://www.govinfo.gov/content/pkg/CFR-2014-title14-vol1/xml/CFR-2014-title14-vol1-part23.xml)
- [PM 45 of 2014, amendment to CASR Part 23](https://peraturan.bpk.go.id/Details/103759/permenhub-no-45-tahun-2014)
- [AC 23.629-1B, flutter substantiation](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC23-629-1b.pdf)
- [AC 23-19A, airframe guide](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_23-19A.pdf)
- FAA AC 23-13A, fatigue and damage tolerance, 2005
- NASA/TM-2005-213907, fatigue crack growth of aluminium, 2005
- Sari, Pratama and Harus, flutter speed of an N219 half wing in MSC Nastran, Int. J. of Mechanical Engineering 6, 2021
- Syamsuar et al., N219 half-wing flutter tests, J. Phys. Conf. Ser. 1005, 012040, 2018
- [DLR Loads Kernel](https://github.com/DLR-AE/LoadsKernel) and [MYSTRAN](https://github.com/MYSTRANsolver/MYSTRAN)

The repository file `model/SOURCES.md` lists the source of every geometry and mass value.
