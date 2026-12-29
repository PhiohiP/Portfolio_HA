# Use this for another aircraft

Works for propeller aeroplanes inside the 2014 Part 23 limits: 19,000 lb and 19 passengers at most.

## Step 1: first checks, about a minute
Copy a file in `kit/aircraft/`, change the numbers, then:
```
PYTHONPATH=. python -m vac.kit kit/aircraft/yours.json kit/examples/yours
```
You get:
- `first_checks.md`: design speeds, load factors, gust, flutter clearance speed, landing sink speed, float buoyancy.
- `vn.png`: flight envelope at maximum and light weight.
- `matrix.csv`: every loads and structures paragraph, filtered for your configuration. All rows start Open. Rows marked "To decide" need a decision from you.

List every guessed input under `assumed`. The report prints that list.

Two worked examples are included: the N219-class amphibian and a DHC-6 Series 300 on wheels.

## Step 2: the flexible aircraft model
The deep analyses do not read the JSON file. They use `vac/aircraft.py`, and these places hold N219-class numbers:

| What | Where |
|---|---|
| Published geometry and masses | `PUB` in `vac/aircraft.py` |
| Assumed values with low and high bounds | `ASM` in `vac/aircraft.py` |
| Wing, tail and engine positions | `lifting_surfaces` and `build` in `vac/aircraft.py` |
| Plate reserve over ultimate load | `PLATE` in `vac/aircraft.py`; panel data in `vac/panel.py` |
| Float shape and struts | `FLOAT` in `vac/water.py`; `GEAR`, `STRUT`, `STEP`, `Z_KEEL` in `vac/ground.py` |
| Control surfaces | `SURF` and `MASS` in `vac/controls.py` |
| Propeller | `vac/propeller.py` |
| Flight profile for fatigue | `vac/fatigue.py` |

Layouts the model cannot represent without new code: strut-braced wings, swept wings above about 10 degrees, T-tails with a flexible fin joint, single-engine aircraft.

## Step 3: run in order
`07` model, `09` to `11` flight loads, `14` to `17` water and ground, `19` to `22` and `24` flutter and controls, `20` strength, `23` and `25` fatigue, `26` and `27` floats, `06` workbook. Repeat `09` until the wing stops changing. It took four rounds here.

## Step 4: claim only what you ran
- Change a status to Analysed only with an `evidence:` note that names a script. `tests/test_phase2.py` checks this.
- Paragraphs that need a physical test stay Open, however good the analysis is.
- Replace assumptions with data first. Here a wrong airfoil assumption changed tail and fuselage loads by up to 40%.
