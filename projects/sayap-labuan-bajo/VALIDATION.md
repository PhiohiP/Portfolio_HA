# Validation of the solvers

This page covers the first check, on DLR's DC-3 model. Later checks: [aeroelastic/FLUTTER.md](aeroelastic/FLUTTER.md) (N219 tunnel data, convergence), [aeroelastic/STRENGTH.md](aeroelastic/STRENGTH.md) (MYSTRAN shell model), [compliance/HAND_CHECKS.md](compliance/HAND_CHECKS.md).

Model: DLR DC-3, mass case M3 (11,884 kg), sea level. Loads Kernel 2026.12, PanelAero 2025.8.

## Results
| Check | Reference | This repo | Difference |
|---|---|---|---|
| Goland wing flutter speed | 137.16 m/s (published) | 136.95 m/s | -0.2% |
| Goland wing flutter frequency | 70.7 rad/s (published) | 70.0 rad/s | -1.0% |
| DC-3 torsion flutter, no structural damping | 173.9 m/s (Loads Kernel KE) | 174.1 m/s | +0.1% |
| DC-3 torsion flutter, 2% modal damping | 204.0 m/s (Loads Kernel PK) | 204.2 m/s | +0.1% |
| Same, MSC Nastran | 203 m/s (DLR paper) | 204.2 m/s | +0.6% |
| Trim angle of attack, nz = 1 / -1 / 2.5 | 1.53 / -8.75 / 9.32 deg (Loads Kernel) | 1.58 / -8.81 / 9.37 deg | within 0.06 deg |
| Wing-root bending, nz = 1 / -1 / 2.5 | -268 / 250 / -655 kNm (Loads Kernel) | -270 / 251 / -661 kNm | within 0.9% |
| Wing-tip deflection, nz = 2.5 | 1.55 m (DLR paper) | 1.56 m | +0.6% |
| Design gust speeds, ten gradients | 10.4 to 15.6 m/s (DLR paper) | 10.36 to 15.64 m/s | match at the printed precision |
| Critical gradient for up-bending | 23 m (DLR paper) | 23 m | match |
| Gust root bending, up peak, ten gradients | Loads Kernel | | -0.8 to -3.0% |
| Gust root bending, rebound peak | Loads Kernel | | -1.4 to -9.4% (explained in F4) |

## Findings
**F1. The 174 m/s crossing is real.** Loads Kernel's KE method leaves the modal damping matrix out of the equation; its PK method includes it. The same matrices solved here with damping ratio 0 and 0.02 give both numbers. The KE curve reaches g = 0.04 (twice 0.02) at 204 to 205 m/s, the PK answer.

**F2. The 194.5 m/s crossing is not flutter.** It is the in-plane wing bending mode at 7.2 Hz. The doublet lattice method gives it almost no aerodynamic damping (|g| < 0.0006), so its sign change is numerical noise. The match with the paper's 195 m/s is a coincidence and must not be quoted as validation.

**F3. Which number may be used for compliance?** AC 25.629-1B Method 1 analyses without added damping: no significant mode may cross g = 0 below VD or g = 0.03 below 1.15 VD. For this mode those crossings are 174.1 and 198.3 m/s. Method 2 allows modal damping in the analysis only when full-scale tests support it. With no test data, this project uses Method 1, so 204 m/s is not a usable result.

*Correction from phase 2:* AC 25.629-1B is guidance for transport aircraft. The N219-class study falls under Part 23, which requires analysis clear to 1.2 VD, and AC 23.629-1B describes g = +0.03 as the usual inherent damping in V-g plots. The DC-3 numbers above stay valid as solver checks; the margin to use from now on is in `compliance/BASIS.md`.

**F4. Loads Kernel's time-domain gust solution is slightly conservative here.** It replaces the aerodynamic matrices by a four-lag rational fit. Using the same fit in the independent solver brings all thirty compared peaks within 0.9%, so the fit causes the difference. Peaks from direct interpolation are up to 3% lower for up-bending and 9.4% lower for rebound.

**F5. Two bookkeeping traps.** The DC-3 flutter job uses air loads at Mach 0.50, while 204 m/s is Mach 0.60. Matching Mach to speed gives 175.4 m/s (no damping) and 208.7 m/s (2%). Separately, station WL01 carries 5.8 kN more shear than WR01 in symmetric flight; WL03 and WR03 agree, which points to centreline nodes being assigned to the left side only. Bending is unaffected.

## Open
- The DLR paper prints 195 m/s for Loads Kernel's PK result, the current tutorial says 205 m/s, and this run gives 204 m/s. The cause is unknown; a changed model or solver version is possible.
- Theodorsen strip theory gives 157 m/s (no damping) and 198 m/s (2%) with full 2-D lift, and 183 and 222 m/s with circulatory lift cut to 80%. It confirms the mechanism, not the exact speed.

## What this does not prove
- Trim uses a separate vortex lattice, but the DC-3 flutter and gust checks reuse PanelAero's doublet lattice matrices. They verify the equations and solution, not the unsteady aerodynamics.
- Splines, mode shapes and mass come from DLR's model in every check.
- Nothing is compared with flight or ground-vibration tests. This is verification, not validation in the certification sense.
- Flutter was checked for one mass case at one altitude. VNE (119.7 m/s) stands in for VD in the figure.

## Sources
- Carvalho et al., DLR 2025, https://elib.dlr.de/216705/
- FAA AC 25.629-1B, sections 7.1.3.3 and 7.1.3.4
- Goland 1945, as quoted in https://scholarworks.uaeu.ac.ae/ (Matter, thesis, table comparison)

## How good are the tests?
`tests/mutation.py` plants one realistic error at a time in a copy of the code, the scripts or the stored files and runs the tests. In the first full run 64 of 67 were caught. The three that slipped through were a drag factor read in the wrong unit, ignored float foam, and an ignored stringer twist factor. Three tests now cover them. The log is `results/mutation_log.txt`.

That list was written alongside the tests, so it measures the list, not the chance of catching a new error. Errors planted by a separate reviewer give a fairer figure: 15 of 20 caught, then 6 of 12, then 5 of 12; the last two rounds aimed at newer scripts, the notes and the simulator. Each round led to new tests. `tests/test_phase13_provenance.py` reruns seven quick scripts, holds slow results to their script, their inputs and the solver pins by hash, and pins the simulator. `tests/test_phase14_rules_and_tables.py` checks rule constants by a second formula and reads the tables of the notes back. The hashes were first recorded on 29 December 2026. They show that script and result belong together, not that either is right.

An earlier count of "57 of 57" was wrong: one unrelated test was failing at the time, so every error looked caught. The script now stops unless the unchanged copy passes first.
