# Phase 3 model: what is published, what is assumed

## Published
| Item | Value | Source |
|---|---|---|
| Wing, tail and fin areas, spans, chords, sweep; wing dihedral | full table in `vac/aircraft.py` (`PUB`) | CFD Letters 13(12), 2021, 90-99, Table 2 |
| Length 16.49 m, empty weight 4,309 kg | landplane | Wikipedia, HandWiki. Another site gives 4,039 kg |
| MTOW 7,030 kg, MLW 6,940 kg | landplane | airforce-technology.com |
| Fuel 1,600 kg, landing stall 59 kt | landplane | PTDI booklet, 2018 |
| Floats add about 600 kg net | used as nominal | PTDI statements, 2024 |
| Float 9.4 m long, 1.28 m wide, 1.125 m high, 6.8 m3, step at 54% | per float | IJTech, article 6280 |
| Landing gear removed 365.56 kg; float 369 kg each | net 372 kg, used as the low bound | ResearchGate 370342386 |
| Float deadrise 20 deg, spacing 4.21 m full scale | wind tunnel model 1:6.3 | ResearchGate 384814025 |
| Wing section LS(1)-0417 MOD, 17% thick | one station, about 2.35 m chord | CAD section supplied by the author, checked against the published coordinates; `airfoil/n219_section.stp` |

Deadrise is not settled: the IJTech article lists 8.7 to 28.8 deg by station, and another study tests 20, 25 and 30.

## Assumed (nominal and range in `ASM`)
Airfoil away from the checked station (LS(1)-0417 MOD assumed along the whole span), structural box size, allowable stress, minimum skin, elastic axis, wing mass factor, engine position, mass and mount stiffness, tail arm, CG, fuel extent, clean lift coefficient, tail and fuselage stiffness. All are engineering estimates, not N219 data.

## How stiffness was obtained
The wing box is sized so that ultimate up-bending from the worst of four mass cases stays within the allowable stress. Skin thickness then gives bending and torsional stiffness. Loads are preliminary (Schrenk lift, symmetric, no down-bending or landing). Phase 4 replaces them.

## Comparison data
- N219 half-wing tunnel model, ground vibration test, clean: 3.20, 5.09, 13.2, 18.2 Hz. Journal of Physics Conf. Ser. 1005, 012040. The scale is 1:6; ratios are compared.
- N219 half wing, MSC Nastran: 15 mode frequencies and flutter table, 165 m/s at -58,000 ft. Sari et al., IARAS, 2021, full text.
- N219 half-wing tunnel model, scale 1:6: flutter at 40.5 and 24.0 m/s with root springs. J. Phys. Conf. Ser. 1005, 012040; Warta Ardhia 42(4), 2016.
