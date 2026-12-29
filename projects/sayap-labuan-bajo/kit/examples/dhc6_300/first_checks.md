# DHC-6 Twin Otter Series 300, on wheels: first Part 23 checks

Basis: 14 CFR Part 23, 2014 text, commuter category. Hand formulas from the rule, before any flexible-aircraft analysis.

| Item | Value | Rule |
|---|---|---|
| Design cruising speed VC, minimum | 177 kt EAS | 23.335(a) |
| Design dive speed VD, minimum | 247 kt EAS | 23.335(b) |
| Manoeuvring speed VA | 132 kt EAS | 23.335(c) |
| Rough-air speed VB, upper simple route | 133 kt EAS | 23.335(d) |
| Manoeuvre load factor | +3.17 / -1.27 | 23.337 |
| Gust load factor at VC, maximum / light weight | 3.42 / 4.51 | 23.341 |
| Which one sizes the wing first | gust |  |
| Must be clear of flutter to 1.2 VD | 296 kt, 152 m/s EAS | 23.629(c) |
| Landing sink speed | 3.05 m/s, 26 kJ to absorb | 23.473(d) |

Published VMO is 170 kt against the default minimum VC of 177 kt. 23.335(a)(3) lets VC drop to 0.9 VH, so a lower published value is not a contradiction.

Assumed inputs: vso_kt, clmax_clean, light_kg.

Not checked here: everything that needs a structural model. See `kit/ADAPT.md`.
