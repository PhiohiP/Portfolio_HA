# Plans

Short plans in the DO-178C pattern, sized for one student. They describe what is really done, not what a company would do.

## Software aspects of certification
- **What it is:** the avoidance core, about 720 lines of C with comments, one function called once per second. It receives tracks, ownship state, wind and the allowed height band. It returns alerts and one heading and height command.
- **What it is not:** the sensor, the tracker, the radio link, the autopilot and the terrain database.
- **Level:** `docs/SAFETY.md` points to B. An authority decides. Coverage is measured to the level A criterion because it is cheap here.
- **Basis:** PM 37/2020 asks for detect and avoid before flight beyond visual line of sight. It does not name a software standard, so the use of DO-178C is a choice of this project.
- **Previously developed software:** none in the airborne code. NASA DAIDALUS is a test reference only.
- **Rule set:** ASTM F3442/F3442M-23 (`docs/ASSUMPTIONS.md`, A1).

## Development
- Requirements are written first at system, high and low level. Code carries the low-level tag. Changing a requirement means changing its test in the same commit.
- C99, rules in `docs/CODE_RULES.md`. Compiler for the target: arm-none-eabi-gcc 13.2, `-O2 -ffp-contract=off`.

## Verification
| Step | Command | Pass rule |
|---|---|---|
| Unit tests with address and undefined-behaviour checks | `make test` | No failure |
| Trace | `make test` | No gap |
| Coverage | `make coverage` | 100 % of statements, branches and MC/DC outcomes |
| Comparison with NASA DAIDALUS | `make oracle` | No conflict disagreement; headings within 5 % of the boundary |
| Proof | `make proof` | Fourteen successful, and the planted errors make them fail |
| Planted errors | `make mutation` | None missed without a written reason |
| Same results on the target | `make target` | Same hash, all unit tests pass |
| Risk ratio | `make risk` | Upper end of the 95 % interval within the limit |

Tuning uses January to June. Each version is scored on days that were never simulated before:

| Version | Scored on | State of those days now |
|---|---|---|
| 0.2 | 16 days of July to December | Seen |
| 0.3 | 42 other days | Seen once by the author, and used by the reviewers for their own trials |
| 0.4 | 26 other days | Seen once by the author, and used by the reviewers for their own trials |
| 0.5 | 40 new days, not simulated or looked at before the code was frozen | Seen once. Code frozen at tag `v0.5-frozen` before the first run |
| 0.5.1, 0.5.2 | The same 40 days, run again in full | Two rules for lost aircraft changed after the evaluation (`docs/PROBLEMS.md` 51 and 58). The new code was compared with the old one on 22 set-ups for each change. All main cases gave the same output bit for bit; a few encounters in 25,000 changed where tracks are very noisy or two tracks meet. One value, the reach in height, was widened after the first comparison showed that noise set it off. Nothing was tuned for a better ratio |

The ideas that went into 0.4 and 0.5 came from reviews that had looked at the days before. The parameters were chosen on January to June only. A second pair of rows uses the 68 days of 0.3 and 0.4 and the new days together, for narrower intervals; they are not free of that history.

The American model encounters come from a random generator. New seeds are used for each version, but the model itself was known while the code was written.

## Configuration management
- Git holds everything. A baseline is a tag. Results carry the hash of `src/` they were made from (`results/baseline.txt`).
- A problem gets a number in `docs/PROBLEMS.md` before it is fixed.

## Quality assurance
- Checks that a program can do are programs. What a second person must do is listed as open in `docs/DO178C.md`.
