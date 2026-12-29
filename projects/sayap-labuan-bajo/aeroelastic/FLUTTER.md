# Flutter, whirl flutter and aileron reversal

![Flutter](../figures/flutter.png)

## Results
Sea level, 12,000 and 20,000 ft, four mass cases. Wing torsion is taken 20% softer than the sized box, which matches published N219 frequencies.

| Item | Result | Required |
|---|---|---|
| Lowest flutter speed, controls locked | 241 m/s EAS, MTOW, full fuel, 20,000 ft | 163 m/s, 1.2 VD (23.629(c)) |
| Balanced controls, free or at 3.25 Hz | 175 m/s, MTOW, full fuel, 20,000 ft | 163 m/s |
| Tail and fuselage stiffness from 40 to 200% | 218 m/s or more | 163 m/s |
| Wing torsional stiffness that still passes, controls locked | about 50% of the sized box | |
| Engine pitch mode needed to avoid whirl flutter | about 4.7 Hz. At 4.5 Hz whirl flutter starts at 152 m/s | published N219 value 7.98 Hz |
| Whirl flutter, engine mount at the N219 frequency | 298 m/s or more at 1,600 to 2,200 rpm | 163 m/s |
| Aileron effectiveness at 1.2 VD, 80% torsion | 0.76; reversal at 270 m/s | above 163 m/s |
| Aileron reversal, full torsion | 300 m/s | above 163 m/s |

Wing box margins are in [STRENGTH.md](STRENGTH.md).

## Convergence
| Elastic modes | Controls locked, 12,000 ft | Balanced aileron, free, on the wing before the last resize |
|---|---|---|
| 34 | 255 m/s | not run |
| 45 | 252 m/s | 166.6 m/s |
| 60 | 250 m/s | 166.6 m/s |
| 80 | 250 m/s | 166.9 m/s |
| 110 | not run | 166.6 m/s |

The first issue used 34 modes and reported balanced ailerons as "clear to 170 m/s", because the search stopped there. A review found that the answer jumped between 162 and 173 m/s as modes were added. The cause was the root count, not the physics: its frequency grid was too coarse and at some mode counts it counted turns of the determinant that were not there. With a finer grid 45, 60, 80 and 110 modes agree within 0.4 m/s. The air loads now cover reduced frequencies up to 5.5 instead of 2, so no mode in use relies on extrapolation. The lowest locked speed, 241 m/s, is at 20,000 ft. The first issue also capped the air loads at Mach 0.55; at 20,000 ft that made balanced ailerons look 11 m/s better than they are.

## Why the published 165 m/s looked wrong
An earlier phase compared this model's 297 m/s with 165 m/s from Sari et al. (2021) and could not explain the gap. The full paper does.

1. **165 m/s is not a sea level speed.** The paper gives it at about -58,000 ft, a fictitious altitude used to find a matched point. The air there is 4.2 times as dense, so 165 m/s true is about 337 m/s equivalent.
2. **At that density this model gives 153 to 170 m/s.**
3. **The paper's speed table (519 to 695) has no unit.** Read as knots, 564.7 is 290 m/s, and this model gives 289 to 320 m/s with matched frequencies. Read as ft/s it would be 172 m/s, which needs a wing whose engine mode falls to 5.0 Hz; the paper prints 7.98 Hz. Knots is our inference, not a statement in the paper.
4. **The altitude trend agrees.** From sea level to 10,000 ft the table rises by 1.121 for mode 6, this model with matched frequencies by 1.121 to 1.131.

| Mode, half wing | Paper [Hz] | This model, matched [Hz] |
|---|---|---|
| First bending | 4.43 | 4.41 |
| Engine | 7.98 | 8.36 |
| Named "wing torsion" (mode 6) | 14.9 | 16.2, mixed bending and engine motion |
| Named "wing torsion" (mode 10) | 26.2 | 28.8, true outboard torsion |

### The 14.9 Hz mode
The mode was first listed here as unexplained. The mismatch is most likely in the name. Three checks support that:

1. In this model the "engine" mode at 8.4 Hz stores 64% of its strain energy in wing torsion. So the published 7.98 Hz already fixes the inboard torsional stiffness.
2. Forcing true wing torsion down to 14.9 Hz with uniform stiffness pulls the engine mode to 5.0 Hz, even with a mount 50 times stiffer. The paper prints 7.98 Hz.
3. Softening only the outer wing (to 24%) can fit both 14.9 and 7.98 Hz, so frequencies alone do not settle it. That wing then fails two other checks:

| Check | Published | Uniform stiffness | Soft outer wing |
|---|---|---|---|
| Clean wing, torsion / bending frequency | 5.69 (tunnel model) | 5.66 | 3.23 |
| Instability at -58,000 ft | 165 m/s | 153 | 93 |

If the soft outer wing were real, flutter would fall to 145 m/s, below the 163 m/s required. A ground vibration test must settle this.

## Against the tunnel test
A 1:6 half wing with springs in the root fluttered at 40.5 m/s (moderate spring) and 24.0 m/s (soft). Speeds are compared as V / (semi-chord x bending frequency), because the model mass is not published. With fuel in the wing this model gives 9.5 to 11.2 against 11.0, and 5.0 to 6.4 against 6.5. With an empty wing it is up to 45% low. In most cases the first instability here is divergence, close to flutter; the papers report flutter.

### Chordwise boxes, present wing, maximum weight, 20,000 ft
| Boxes across the chord | Elastic modes | Free hinge | 3.25 Hz |
|---|---|---|---|
| 8 | 45 | 177 m/s | 175 m/s |
| 8 | 60 | 177 m/s | 175 m/s |
| 8 | 80 | 177 m/s | 175 m/s |
| 12 | 60 | 183 m/s | 181 m/s |
| 16 | 60 | 186 m/s | 184 m/s |

More boxes raise the speed. The study uses 8 and quotes the lowest value, so the published margin is on the safe side but not converged.

## Free and sprung control surfaces
Each surface has its own hinge degree of freedom, mass, balance weight and air loads. Search range 30 to 200 m/s, lightest and full-fuel aircraft, three altitudes. A separate check of the two other mass cases gave 182 and 187 m/s, so they do not govern.

![Controls](../figures/controls_fatigue.png)

| Hinge free (control disconnected) | No balance | 50% | 75% | 90% | 100% |
|---|---|---|---|---|---|
| Aileron | 30 or less | 30 or less | 39 | 171 | 177 |
| Elevator | 59 | 68 | 78 | clear | clear |
| Rudder | 72 | clear | clear | clear | clear |

- **All surfaces need full mass balance.** With 100% balance the lowest speed is 175 m/s with surfaces free or at 3.25 Hz, the aileron frequency in the published paper. This covers a disconnected control circuit under 23.629(f).
- **Aileron hinge frequencies of 10 to 25 Hz are a trap.** Balanced ailerons flutter there at 111 to 162 m/s, by coupling with higher wing modes. With 3% structural damping the lowest value found is 149 m/s.
- **The ailerons are made heavier on purpose.** At 6 kg/m2, typical for this size, the balanced aileron flutters at 167 m/s, only 3% above the requirement. At 8 kg/m2 it moves to 175 m/s. That costs about 7 kg per aileron with its balance weight, which the mass model does not yet include.
- Design rule: 100% balance, ailerons of 8 kg/m2, and a hinge frequency of 3.25 Hz or less, or 30 Hz or more.
- Assumed: tail surface mass 6 kg/m2, CG at 42% and gyration radius at 50% of the control chord, hinge at 75% (aileron) and 67% (tail), ailerons from 62 to 95% span. Tabs are not modelled.
- [REPORT.md](../compliance/REPORT.md) shows how the speed spreads when these values vary.

## Errors found and fixed
- **The root count could see roots that are not there.** See Convergence above.
- **The fin pushed the wrong way.** Its panels were numbered in the opposite sense to the aerodynamic code's normal, so the fin was destabilising and produced a false tail flutter near 130 m/s. A test now checks every surface.
- **Mode tracking missed instabilities.** The p-k tracker lost one flutter branch and cannot see divergence. The Nyquist count finds both and needs no tracking. It agrees with the exact neutral point within 0.3%.

## Limits
- Propeller: rigid blades, quasi-steady air loads, 0.20 m chord and 30.5 kg m2 inertia assumed.
- Floats and fuselage carry mass but no unsteady air loads.
- 1% structural damping in every result unless stated.
- Air loads are linear and subsonic. 1.2 VD at 20,000 ft is Mach 0.71, and the air loads are computed at that Mach number. Transonic effects are not covered.

## Published speeds are lower than the ones used here
The paper lists MC 0.292 and MD 0.365. At 12,000 ft that is 154 and 193 knots equivalent, against 190 and 264 here. 23.335(a)(3) allows VC of 0.9 VH, which would explain it. The speeds here are conservative for flutter and gust.

## Sources
- Sari, Pratama, Harus: Estimate Flutter Speed Half Wing Model of N219 using MSC NASTRAN, Int. J. of Mechanical Engineering 6, 2021, 25-33 (CC BY 4.0)
- Syamsuar et al.: J. Phys. Conf. Ser. 1005, 012040, 2018, and Warta Ardhia 42(4), 2016, 165-172
