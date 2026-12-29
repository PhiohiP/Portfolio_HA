# Document register

Every evidence code in `matrix.csv` points to one of these. All are issue 2 of 29 December 2026 unless noted. "Checked by" stays empty until a person other than the author signs.

| Code | Document | Section | Calculation | Checked by |
|---|---|---|---|---|
| LR-01 | [loads/LOADS.md](../loads/LOADS.md) | Flight loads | `scripts/09_loads.py` to `results/loads.json` | |
| LR-02 | [loads/LOADS.md](../loads/LOADS.md) | Gust | `scripts/09_loads.py` to `results/loads.json` | |
| LR-03 | [loads/LOADS.md](../loads/LOADS.md) | Tail, flaps and control surfaces | `scripts/10_tail_engine.py`, `scripts/31_flaps_controls.py`, `scripts/32_tail_strength.py`, `scripts/36_control_system.py`, `scripts/37_tail_plate_check.py`, `scripts/39_tail_combined.py` | |
| LR-04 | [loads/WATER_GROUND.md](../loads/WATER_GROUND.md) | Ground loads | `scripts/14_water_ground.py`, `scripts/15_float.py` | |
| LR-05 | [loads/WATER_GROUND.md](../loads/WATER_GROUND.md) | Water loads and float layout | `scripts/14_water_ground.py`, `scripts/15_float.py`, `scripts/26_float_fix.py` | |
| LR-06 | [loads/LOADS.md](../loads/LOADS.md) | Engine mount | `scripts/10_tail_engine.py` | |
| SR-01 | [aeroelastic/STRENGTH.md](../aeroelastic/STRENGTH.md) | Whole document | `vac/panel.py`, `scripts/33_panel_layout.py`, `scripts/20_strength.py`, `fem/wingbox.py` | |
| AR-01 | [aeroelastic/FLUTTER.md](../aeroelastic/FLUTTER.md) | Whole document | `scripts/19_flutter.py`, `scripts/22_controls.py` | |
| FR-01 | [fatigue/FATIGUE.md](../fatigue/FATIGUE.md) | Whole document | `scripts/23_fatigue.py` | |
| HC-01 | [compliance/HAND_CHECKS.md](HAND_CHECKS.md) | Whole document | short formulas, filled in by `scripts/29_site_docs.py` | |
