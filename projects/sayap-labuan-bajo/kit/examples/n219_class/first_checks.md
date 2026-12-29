# N219-class twin-float amphibian: first Part 23 checks

Basis: 14 CFR Part 23, 2014 text, commuter category. Hand formulas from the rule, before any flexible-aircraft analysis.

| Item | Value | Rule |
|---|---|---|
| Design cruising speed VC, minimum | 190 kt EAS | 23.335(a) |
| Design dive speed VD, minimum | 264 kt EAS | 23.335(b) |
| Manoeuvring speed VA | 140 kt EAS | 23.335(c) |
| Rough-air speed VB, upper simple route | 139 kt EAS | 23.335(d) |
| Manoeuvre load factor | +3.04 / -1.22 | 23.337 |
| Gust load factor at VC, maximum / light weight | 3.20 / 3.94 | 23.341 |
| Which one sizes the wing first | gust |  |
| Must be clear of flutter to 1.2 VD | 316 kt, 163 m/s EAS | 23.629(c) |
| Landing sink speed | 3.05 m/s, 32 kJ to absorb | 23.473(d) |
| Water load factor at the step | 4.16 | 23.527 |
| Float buoyancy reserve | 93% (80% needed, 6.33 m3 per float) | 23.751(a)(1) |

Assumed inputs: clmax_clean.

Not checked here: everything that needs a structural model. See `kit/ADAPT.md`.
