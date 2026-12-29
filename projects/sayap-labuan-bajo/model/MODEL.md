# Phase 3 report: N219-class structural and aerodynamic model

Phase 4 resized the wing: box mass 323 kg, first symmetric bending 4.48 Hz. The numbers below are the phase 3 starting point.

![Geometry](../figures/model_geometry.png)

## Model
Three-dimensional beams for wing, fuselage, tail and fin; 346 lifting-surface panels; engines on flexible mounts; floats as rigid masses. Four mass cases from 5,079 to 7,030 kg.

| Quantity | Nominal | 5-95% range |
|---|---|---|
| First symmetric wing bending, MTOW with payload | 4.12 Hz | 3.6 to 4.7 |
| First antisymmetric bending, same case | 5.83 Hz | not computed |
| Clean cantilever wing: first bending | 4.40 Hz | 3.8 to 5.0 |
| Clean cantilever wing: first torsion | 26.8 Hz | 23.3 to 30.6 |
| Limit root bending, preliminary | 355 kNm | 343 to 364 kNm |
| Wing mass | 723 kg | 627 to 828 kg |

Range: 300 Latin hypercube samples over 18 assumptions. Thickness ratio drives the frequencies most.

## Checks
| Check | Result |
|---|---|
| Beam elements against closed-form cantilever | within 0.4% |
| Mass and CG closure, four cases | mass exact, CG within 0.001 mm |
| Six rigid-body modes | zero strain energy to rounding |
| Node count 18 against 72 per wing half | bending within 0.4% |
| Lift and neutral point, PanelAero against this repo's lattice | identical; same method, so this checks coding only |
| Float buoyancy against 23.751(a)(1) | 93% reserve, 80% required. Two-compartment flooding: see loads/WATER_GROUND.md, float layout |

## Comparison with published N219 results
![Comparison](../figures/model_vs_published.png)

- **Agrees:** second-to-first bending ratio 4.21 against 4.12 measured; torsion-to-bending ratio 6.09 against 5.69. Neither was tuned.
- **Disagrees:** in-plane ratio 3.04 against 1.59. The tunnel wing may not scale in-plane stiffness; this is not confirmed.
- **Looked wrong, now explained:** the nominal half wing flutters near 300 m/s; the published figure is 165 m/s. That figure belongs to a fictitious altitude of -58,000 ft. See [aeroelastic/FLUTTER.md](../aeroelastic/FLUTTER.md).

Phase 6 also explains the published 14.9 Hz "torsion" mode, most likely a naming issue.

## Limits
- Lattice static margin is 48% of mean chord. A slender-body estimate for fuselage and floats lowers it to about 29%. It is still high and depends on the assumed tail arm and CG, so phase 4 must sweep CG.
- No control surfaces, flaps, propeller aerodynamics or float strut flexibility yet.
- Whirl flutter is covered in phase 6 with assumed propeller data.
