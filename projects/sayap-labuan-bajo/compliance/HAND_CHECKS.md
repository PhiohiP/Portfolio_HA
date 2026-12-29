# Quick checks

Short calculations you can repeat with a calculator. A script fills in the numbers. Root bending uses a separate method. The compression row leaves out stringer twist and skin shear on purpose, so it comes out higher than the study. The other rows confirm that the rule formulas were applied correctly.

| Quantity | Short formula | Study | Difference |
| --- | --- | --- | --- |
| Manoeuvre load factor | 3.04 | 3.04 | +0.0% |
| VC, kt | 190 | 190 | -0.0% |
| VD, kt | 264 | 264 | -0.0% |
| Gust load factor by the rule formula | 3.73 | 3.73 | +0.0% |
| Root bending, limit, kNm | 455 | 476 | -4.4% |
| Lowest compression margin | 0.221 | 0.155 | +42.6% |
| Water load factor at the step | 4.16 | 4.16 | +0.0% |
| Reserve buoyancy | 0.935 | 0.935 | +0.0% |

## 1. Design speeds and manoeuvre load factor

- W = 7,030 kg = 15,498 lb, S = 41.5 m² = 446.7 ft², W/S = 34.70 lb/ft²
- n = 2.1 + 24,000 / (W + 10,000) = 3.04 (23.337)
- VC = k √(W/S), k = 32.19: VC = 189.6 kt (23.335(a))
- VD = 1.391 VC = 263.7 kt (23.335(b)); 1.2 VD = 316 kt = 162.8 m/s (23.629(c))

## 2. Gust load factor at VC, 20,000 ft

- Weight 6,418 kg, no fuel: W/S = 31.67 lb/ft²; mean chord 6.98 ft; density 0.001266 slug/ft³; lift slope 5.875 per radian
- Mass ratio μ = 2 (W/S) / (ρ c a g) = 37.9; Kg = 0.88 μ / (5.3 + μ) = 0.772
- Δn = Kg U V a / (498 W/S) with U = 50 ft/s: 2.73, so n = 3.73 (23.341(c))
- The study uses its dynamic solution, 4.02, which is higher because the aircraft also pitches and flexes

## 3. Wing root bending

- Lift on one wing at n = 4.02, with 3% added for the tail download: 130 kN
- Centre of lift, mean of an ellipse and the wing plan (Schrenk): 4.25 m from the centreline
- Relief: wing 381 kg at 4.08 m and engine 370 kg at 2.55 m, both at n
- M = 130 × 4.25 − 98 = 455 kNm limit

## 4. Wing box, weakest station

- 4.2 m from the centreline: chord 2.22 m, box 321 mm high and 999 mm wide, plate 2.85 mm (skin and stringers together)
- Limit bending 150 kNm, ultimate 225 kNm
- Plate stress = M / (h w t) = 247 MPa at ultimate load
- Panel allowable at this thickness 302 MPa (vac/panel.py): margin = 302 / 247 − 1 = 0.22
- The study gets less, because it also counts the twist of the stringers, skin shear and a stringer layout that can be built (aeroelastic/STRENGTH.md)
- On the website the first design has 82% of this plate thickness, which is why its upper skin is overloaded

## 5. Water landing load factor

- Each float counts as a hull at half weight: 7,650 lb (23.525(c))
- n = 0.012 VSO² / (tan β^(2/3) W^(1/3)) with VSO = 59 kt, β = 20°: 4.16 (23.527)

## 6. Float reserve buoyancy

- Two floats of 6.8 m³ in fresh water hold 13,600 kg; reserve over 7,030 kg = 93% (80% needed, 23.751(a)(1))
- Volume that may be lost to wheel wells before the reserve falls to 80%: 0.47 m³ per float
