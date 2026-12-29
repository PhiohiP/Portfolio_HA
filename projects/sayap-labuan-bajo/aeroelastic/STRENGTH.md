# Wing box strength

Limit loads from [LOADS.md](../loads/LOADS.md) and [WATER_GROUND.md](../loads/WATER_GROUND.md), times 1.5. Wing box only. The tail root sections have a first check in LOADS.md; fuselage, floats, fittings and mounts are not checked.

## Margins at ultimate load
| Mode | Lowest margin | Where |
|---|---|---|
| Upper panel, buckling and crippling with skin shear | 0.15 | 4.2 m from the centreline |
| Spar web shear | 0.52 | Root |
| Lower panel, tension with shear | 0.72 | Root |
| Yield at limit load | 0.90 | Root |

A margin of 0 means the part just holds ultimate load.

## Where the compression allowable comes from
The first issue assumed 280 MPa everywhere and sized the box to it, so its margin of 0.04 proved nothing. `vac/panel.py` now computes the allowable from a panel design:

- skin with Z stringers, 7075-T6, sized with ribs every 375 mm, skin 60% of the smeared thickness
- crippling by Needham's angle method, column strength by Johnson and Euler with end fixity 1.5, effective skin width after skin buckling
- stringer pitch and height chosen at each thickness for the highest average stress

280 MPa was too low at the root and too high outboard. The box is sized to the lower of the two at each station, with 12% more plate than ultimate load needs.

### A layout that can be built
The best panel at each station would need a different number of stringers. The layout keeps 21 stringer bays from root to tip, so the pitch narrows with the box, and tapers the height. Gauges are 0.9 mm or more.

| Station | Smeared plate | Stringer pitch | Height | Ultimate stress | Margin |
|---|---|---|---|---|---|
| 0.0 m | 5.55 mm | 60 mm | 24 mm | 253 MPa | 0.38 |
| 2.0 m | 4.40 mm | 54 mm | 21 mm | 249 MPa | 0.32 |
| 4.2 m | 2.85 mm | 48 mm | 19 mm | 247 MPa | 0.15 |
| 5.3 m | 2.31 mm | 44 mm | 17 mm | 214 MPa | 0.17 |
| 6.4 m | 1.81 mm | 41 mm | 16 mm | 167 MPa | 0.23 |

### One bay checked by linear buckling
`scripts/33_panel_layout.py` models five stringer bays of the 4.2 m station with 2,400 shell elements and solves them in MYSTRAN (SOL 105), ends pinned. The Z stringers twist as they bend, which the column formula does not know. The loss depends on length:

| Bay length | Shell model | Euler | Factor |
|---|---|---|---|
| 125 mm | 484 MPa | 2,194 MPa | 0.22 |
| 165 mm | 407 MPa | 1,259 MPa | 0.32 |
| 204 mm | 379 MPa | 824 MPa | 0.46 |
| 250 mm | 341 MPa | 548 MPa | 0.62 |
| 306 mm | 273 MPa | 366 MPa | 0.74 |

Fixed ends shorten the buckling half-wave, so they help a twisting stringer much less than Euler's formula says. The factor is therefore read at the rib pitch divided by the square root of the end fixity. At fixity 1.5 and ribs every 250 mm that is 204 mm. That rule is still a little kind to stiff ends: a 250 mm bay with clamped ends buckles at 402 MPa where the rule gives 484. The factor is therefore cut in step with the half-wave, from no cut with pinned ends to 17% with clamped ends. At fixity 1.5 this takes 0.46 to 0.43. Along the span the factor changes little, 0.58 to 0.63 for a 250 mm bay.

| Lowest margin | Value |
|---|---|
| Formulas alone, end fixity 1.5 | 0.39 |
| With stringer twist | 0.18 |
| With twist and skin shear, **used in this study** | **0.15** |
| The same with pinned ends, fixity 1.0 | 0.14 |
| The same with fixity 2.0 | 0.16 |

**Correction.** An earlier issue used one factor, 0.655, for every end fixity. It quoted a margin of 0.19 for 23 stringer bays and ribs every 300 mm. Done properly, that layout has 0.07. The layout now has 21 bays with thicker stringers and ribs every 250 mm.

The plates were sized for ribs every 375 mm. The extra ribs, about 20 kg, are not in the mass model; the report lists all such items. At the worst gust length, 15 m, which the rule does not ask for, the margin is -0.04. An earlier 0.09 used the increase at the root for the whole span; outboard the increase is larger.

## Check with a shell model
`fem/wingbox.py` writes the same box as a Nastran deck: skins and webs as CQUAD4, stringers as CROD, 26 ribs. It is solved in [MYSTRAN](https://github.com/MYSTRANsolver/MYSTRAN), an open solver that reads Nastran decks. The table compares it with the beam model used in the study.

| Clamped wing box | Beam model | Shell, 5,876 elements | Shell, 22,880 elements |
|---|---|---|---|
| Tip deflection at limit bending | 0.546 m | 0.558 m | 0.559 m |
| Tip twist at limit torsion | -1.618 deg | -1.619 deg | -1.620 deg |
| First vertical bending | 5.21 Hz | 5.12 Hz | 5.12 Hz |
| In-plane bending | 14.2 Hz | 10.7 Hz | 10.6 Hz |
| Second vertical bending | 20.9 Hz | 18.8 Hz | 18.8 Hz |

- **Skin stress:** the shell model gives 3 to 8% less than the beam formula, which leaves out the spar webs. The formula is on the safe side.
- **In-plane bending disagrees.** The study's beam includes an allowance for the trailing-edge structure that the shell box leaves out, and has no shear flexibility. The published N219 tunnel wing is also softer in-plane than this model (see [MODEL.md](../model/MODEL.md)).
- The shell model shares geometry, loads and plate sizes with the study. It checks the beam method, not the design.

## What this does not show
- No test. 23.305, 23.307 and 23.641 stay open.
- End fixity 1.5 at the ribs is an assumption. It moves the margin only between 0.14 and 0.16. The crippling curve and the stringer twist matter more, and the curve has no independent check here.
- Needham and Johnson-Euler curves scatter by about 10% against panel tests. The twist correction comes from linear buckling runs of five bay lengths, and four stations at one length. [REPORT.md](../compliance/REPORT.md) shows how the margin moves over the assumed ranges.
- The 7075-T6 yield of 434 MPa is a producer minimum for bare sheet, not a statistical design value. The same data sheet has a lower set, 58 ksi or 400 MPa, that appears to be for clad sheet. A seaplane may need clad sheet.
- No cut-outs, joints, fuel pressure, rib crushing or fittings. The 1.15 fitting factor is not used yet.
- Bare spar webs would buckle well below limit load. They need stiffeners or a tension-field design.

## Sources
- Bruhn, Analysis and Design of Flight Vehicle Structures, chapters C7 and C9
- Alloy 7075 sheet and plate, producer data sheet: https://protolabs.com/media/30ji1cdv/7075_t651-cnc.pdf (minimum yield 63 ksi, 434 MPa, for T6 sheet)
