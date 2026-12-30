# Tool assessment

What could each tool hide, and how is that checked here? None is qualified to DO-330.

| Tool | If it is wrong | Second check |
|---|---|---|
| arm-none-eabi-gcc 13.2 | Wrong machine code | All unit tests run on its output, and 3000 scenes match the PC build bit for bit (hash) |
| gcov 14 (MC/DC) | Reports coverage that is not there | Planted errors show whether the tests notice a change |
| cppcheck 2.13 with MISRA add-on | Misses a rule violation | Compiler warnings, address and undefined-behaviour checks |
| CBMC 5.95 | Reports a proof that does not hold | `proof/run.py` also runs the proofs on eighteen copies of the code with an error planted, and they must fail |
| tools/mutate.py | Counts an error as caught when it was not | Control run of unchanged code; only a named failure counts. It was wrong twice before (`docs/PROBLEMS.md` 2 and 10) |
| NASA DAIDALUS 2.0.4 | Same mistake as this code | Written by others with a different method |
| sim/sim.c | Wrong risk ratio | Rates checked by hand and with a separate program (0 of 400 differ) |
| QEMU 8.2 | Differs from a real chip | Open |
