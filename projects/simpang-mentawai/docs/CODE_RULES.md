# Code rules

Checked with the MISRA C:2012 add-on of cppcheck 2.13 (`make misra`), which covers many but not all rules, and without the paid rule texts.

1. No heap, recursion, function pointers or library calls.
2. Every loop has a constant bound known when it is compiled.
3. Fixed-width integers. Floats are single precision with an `F`.
4. No comparison of floats with `==`.
5. Every `if`, `else if` chain ends in an `else`.
6. One exit per function.
7. Input is range-checked before use. NaN must fail the check.
8. No warning with `-Wall -Wextra -Wpedantic -Wconversion -Wshadow -Wfloat-equal`.
