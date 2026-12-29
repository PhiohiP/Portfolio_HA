# Certification basis and method

Study aircraft: an N219-class twin-turboprop amphibian on twin floats, 7,030 kg, 19 passengers. Built from published figures and one wing section. Not a certification.

## Basis
**14 CFR Part 23 through Amendment 23-62, as printed in the 1 January 2014 edition. Commuter category. Scope: Subpart C, 23.601 to 23.629, the strength-test paragraphs of Subpart D that Subpart C points to, 23.721 to 23.729(a), and 23.751 to 23.757. Appendices C (basic landing conditions), D (wheel spin-up) and I (seaplane loads) are used where those paragraphs call for them.**

Outside the scope: 23.231(b), 23.237 and 23.239 (handling on water), 23.251 (vibration and buffeting) and 23.1529 (continued airworthiness). A real float programme needs all of them.

| Decision | Reason |
|---|---|
| Commuter category | 23.3(d): multiengine, 19 passengers or fewer, 19,000 lb or less. The aircraft is 15,498 lb. |
| 2014 text, not today's Part 23 | Indonesia's CASR Part 23 is Ministerial Decree KM 25 of 2001 as amended by [PM 45 of 2014](https://peraturan.bpk.go.id/Details/103759/permenhub-no-45-tahun-2014), dated 12 September 2014 and listed as in force. PM 45 was read through; in this scope it changes only 23.561(e), 23.562, 23.571(d) and 23.629. Its 23.629(c) also asks for 1.2 VD. The FAA rewrote Part 23 as performance-based rules later, in Amendment 23-64. No paragraph in this scope changed between the 2014 and 2016 US editions. |
| US text as stand-in for CASR 23 | Everything else rests on KM 25 of 2001, which was not found. **To confirm with DKPPU: that KM 25 matches the US text used here, paragraph by paragraph.** |
| New design, not a change to the N219 | An assumption of this study, because the N219 type design is not available to it. A real amphibian version would be judged as a changed product. [AC 21.101-1B](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_21.101-1B.pdf) lists adding floats to a Part 23 aircraft as an example of a significant change, so affected areas could be held to a later amendment. The N219's own certification basis is not public. |
| Full gusts from sea level to 20,000 ft | 23.333(c) sets them there. The study covers that whole range, so it needs no altitude limitation below 20,000 ft. Above 20,000 ft nothing is covered. |

## Points to agree with the authority
Not decided by this study. Each would need an issue paper, a special condition or an equivalent level of safety.

1. **Composite floats.** 23.573(a) does not name floats. [AC 23-19A](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_23-19A.pdf), paragraphs 201 to 207, points to NAS 807 and TSO-C27, asks for static tests with defects and impact damage, and says fatigue substantiation is generally not required for composite floats.
2. **Foam as permanent buoyancy.** The two-compartment flooding result depends on it. Ageing, water uptake and inspection need an agreed standard.
3. **Waves in the fatigue spectrum.** AC 23-13A spectra come from landplanes.
4. **Wheels retracted into floats.** Open wheel wells take buoyancy away; see 23.751(a) in the matrix.
5. **Separate land and water weights.** AC 23-19A paragraph 117 accepts them. This study uses one landing weight, 6,940 kg.

## Rules for claiming a status
| Status | Meaning |
|---|---|
| Analysed | The paragraph asks for a load, a speed, a stability or a buoyancy result, and one exists for this aircraft with stated assumptions. Not independently reviewed. Not "compliant" |
| Loads only | The load is defined, but the paragraph asks for structure designed to carry it, and that strength was not checked in full |
| Open | No complete evidence, or a test is needed. `tests/test_phase2.py` fails if a paragraph that needs a test is given another status |
| Out of scope | Needs a detail design or cabin design |
| Closed: N/A | Does not apply; the reason is in the note |

EASA's proposed memorandum CM-S-014 (modelling and simulation) guides verification and record keeping. Only the 2020 consultation version was found, so it is guidance here and not part of the basis. Whether this matrix also serves an EASA CS-23 route was not checked.

## What reading the rule changed in the plan
1. **Flutter margin.** Phase 1 quoted 1.15 VD from transport-aircraft guidance. Part 23 requires analysis clear to **1.2 VD** (23.629(c)).
2. **Flight flutter tests are mandatory** (23.629(b)). This project cannot close flutter, only prepare it.
3. **Whirl flutter is required for turboprops** (23.629(e)).
4. **The gust is different.** Part 23 uses derived gusts of 50, 25 and 66 ft/s with one fixed length (half-length 12.5 chords, about 27 m here), not the CS-25.341 sweep. Shorter gusts load this wing more; see [loads/LOADS.md](../loads/LOADS.md).
5. **Full gusts reach 20,000 ft.** The first issue stopped at 12,000 ft. A review found it; the wing was resized.
6. **Twin floats raise the water load factor.** Each float counts as a hull at half weight, giving 4.2 instead of 3.3 at 20 degrees deadrise.

## Sources
- 14 CFR Part 23, 2014 edition: https://www.govinfo.gov/content/pkg/CFR-2014-title14-vol1/xml/CFR-2014-title14-vol1-part23.xml
- PM 45 of 2014 (CASR 23 amendment): https://peraturan.bpk.go.id/Download/94447/PM_45_TAHUN_2014.pdf
- AC 23.629-1B, flutter: https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC23-629-1b.pdf
- AC 23-13A, fatigue, 29 September 2005
- AC 23-19A, airframe guide for Part 23
- AC 21.101-1B, changed product rule
- Means of compliance codes: Appendix A to AMC 21.A.15(b)
- N219 figures: airforce-technology.com, Wikipedia, PTDI booklet (2018)

Documents named in the matrix are listed in [REGISTER.md](REGISTER.md).
