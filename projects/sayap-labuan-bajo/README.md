# Sayap Labuan Bajo: loads and structures study of an N219-class amphibian

By Heart Alphionanda, Aerospace Engineering, Institut Teknologi Bandung.

A simulated Part 23 loads and structures study of a 19-seat twin-float commuter aircraft: calculations, a compliance matrix, a report, and a website where you take the aircraft apart and test it in flight.

![The workbench](figures/site.png)

## Results
- **Gusts size the wing.** 476 kNm limit bending at the root from a 4.02 g gust at 20,000 ft, against 365 kNm in the worst manoeuvre.
- **The wing holds ultimate load** with a lowest margin of 0.15, using a calculated panel allowable, a layout that can be built, stringer twist and skin shear. With pinned panel ends it is 0.14. A shell model in MYSTRAN agrees on tip deflection within 2%.
- **The tailplane root fails as modelled:** margin -0.52 at ultimate load. Plates of 2.4 mm instead of 1.4 give +0.54, or +0.18 with one side in the propeller slipstream.
- **Floats need more than the minimum.** With four compartments every flooded pair capsizes the aircraft. Ten compartments with foam survive all 45 pairs, with the assumed hull lines.
- **Flutter depends on aileron balance.** 163 m/s must be clear. With full balance the lowest flutter speed is 175 m/s; ailerons with a hinge frequency of 10 to 25 Hz flutter below that even when balanced.
- **Not a certification.** Nothing is tested or independently reviewed. Two plausible variations fail: a soft outer wing and a fuller float bow. The tailplane root fails as modelled.

## Read this first
| If you have | Open |
|---|---|
| 5 minutes | [compliance/REPORT.md](compliance/REPORT.md) |
| A calculator | [compliance/HAND_CHECKS.md](compliance/HAND_CHECKS.md), short formulas you can repeat |
| Questions about the rules | [compliance/BASIS.md](compliance/BASIS.md) and `compliance/compliance_matrix.xlsx` |
| Doubts about the tools | [VALIDATION.md](VALIDATION.md), [aeroelastic/STRENGTH.md](aeroelastic/STRENGTH.md), [aeroelastic/FLUTTER.md](aeroelastic/FLUTTER.md) |

## How this was made
Heart chose the problem, set the scope and made the design decisions. The code, the 3D model and the drafts were written with Claude, an AI assistant, under his direction. Three AI reviewers then looked for mistakes; what they found is in the report under "Changes since issue 1". No engineer or authority has reviewed the work.

The aircraft uses published figures plus one wing-section file supplied by the author (`airfoil/n219_section.stp`). See [model/SOURCES.md](model/SOURCES.md).

## How it is organised
| Folder | Content |
|---|---|
| `compliance/` | Basis, matrix, report, document register, hand checks |
| `loads/`, `aeroelastic/`, `fatigue/`, `model/` | One report per subject |
| `vac/` | The calculation code |
| `scripts/` | The steps, numbered; results go to `results/` and `figures/` |
| `fem/` | Nastran deck of the wing box, solved in MYSTRAN |
| `tests/` | 241 tests. `tests/mutation.py` plants 67 errors one at a time and checks that a test catches each |
| `sim/` | CAD model (458 parts, OpenCASCADE), terrain and the website |
| `kit/` | Start the same study for another aircraft from one JSON file: [kit/ADAPT.md](kit/ADAPT.md) |

## Run
Python 3.12 or 3.13.
```
pip install -r requirements.txt
export PYTHONPATH=.
pytest tests
```
Everything after the first two steps works from files in the repository. Times are for two cores.
```
python scripts/09_loads.py            # 30 min: loads and wing sizing
python scripts/10_tail_engine.py      # tail, fin, engine mount
python scripts/14_water_ground.py     # 8 min: water and ground loads. Add a deadrise angle (11, 30) for the sensitivity runs
python scripts/15_float.py            # float beam, pressures, compartments
python scripts/26_float_fix.py        # 8 min: float layout with foam
python scripts/33_panel_layout.py <mystran>  # stringer layout and its buckling run; without MYSTRAN it keeps the last result
python scripts/20_strength.py         # wing margins, aileron reversal
python scripts/23_fatigue.py          # safe life, crack growth
python scripts/22_controls.py         # 60 min: flutter with free control surfaces
python scripts/24_aileron_band.py     # 25 min: hinge frequency sweep
python scripts/19_flutter.py          # 60 min: locked controls, whirl flutter
python scripts/31_flaps_controls.py   # flap cases, control surface loads
python scripts/32_tail_strength.py    # tail root sections
python scripts/36_control_system.py   # pilot forces, hinge-line loads, ground gust
python scripts/39_tail_combined.py     # tailplane and fin loaded together, condition by condition
python scripts/37_tail_plate_check.py  # 1 min: thicker tail plates against flutter and wing bending
python scripts/34_flutter_boxes.py    # 5 min: convergence of the balanced aileron
python scripts/30_uncertainty.py      # 40 min: spread of the verdicts; add the word wing for the wing part only
python fem/wingbox.py <mystran>       # needs MYSTRAN, https://github.com/MYSTRANsolver/MYSTRAN
python scripts/06_build_compliance.py # matrix.csv to the workbook
python scripts/28_site_data.py        # data for the website
python scripts/29_site_docs.py        # quick checks and the website's About text
python scripts/38_manifest.py 20 33    # last step: name the scripts you just reran; without names it lists what is out of date
python -m http.server -d sim/web      # the website; loads three.js from jsDelivr
```
Solver checks on the DC-3 need DLR's Loads Kernel: `git clone https://github.com/DLR-AE/LoadsKernel`, then scripts 00 to 04. Script 13 (airfoil comparison) also needs `pip install aerosandbox`. `data/m_env_base.npz` is the bending envelope of the first sizing loop, kept unchanged because the comparison with published N219 flutter data uses that wing.

Figures: scripts 05, 08, 11, 16, 21, 25, 27 and 35. The starting model and its comparison with published N219 data: 07 and 18. Wing section: 12 and 13. Strut spacing: 17.

## The website
- `physics.js` is a six-degree-of-freedom strip model, tested without a browser in `tests/test_phase9_flight.py`. `world.js` draws Labuan Bajo from NASA SRTM relief (Mapzen terrain tiles), `cockpit.js` the flight deck, `fly.js` the five tests, `audio.js` the sound.
- Five tests, by hand or on autopilot: Storm (23.341, 23.305), Dive (23.629(c)), Landing (23.527), Leak (23.751), Years (23.574). The first design is thinner and less balanced than the study's design on purpose, so that four of its five checks fail.
- Wing load in flight is the study's critical gust case scaled by load factor. Engine figures are estimates. The capsize motion, spray, break-up pieces and float breaking load are illustrative.
- Wing, tail and float shapes follow the study. Fuselage, cabin, engines and systems are drawn by eye.
- CAD: `cd sim/cad && python build.py step` (needs `pip install cadquery`) writes the web model and `model/n219_class_amphibian.step`. The finished file is zipped in `model/`.

## Licence
Code: MIT, see [LICENSE](LICENSE). Text and figures: CC BY 4.0. The wing-section files in `airfoil/` and the CAD outline taken from them are not covered by these licences. They were supplied by the author, who states that they are not confidential.
