#!/bin/sh
# Build for an emulated STM32F405 (Cortex-M4F), run the tests there, compare
# with the PC bit by bit, and report instructions, stack and size.
cd "$(dirname "$0")/.." || exit 1; T=$(mktemp -d)
CC="arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -mfloat-abi=hard -mfpu=fpv4-sp-d16 -ffp-contract=off -Isrc"; LD="-nostartfiles -T target/f405.ld --specs=rdimon.specs -Wl,--no-warn-rwx-segments"
Q="qemu-system-arm -M netduinoplus2 -nographic -semihosting-config enable=on,target=native -icount shift=0"
$CC -std=c99 -O2 -fstack-usage -c src/daa.c -o $T/daa.o || exit 1
$CC -std=gnu99 -w -O2 target/start.c target/bench.c $T/daa.o $LD -lm -o $T/b.elf || exit 1
$CC -std=gnu99 -w -O2 -DLESS=20 target/start.c test/test_daa.c $T/daa.o $LD -lm -o $T/t.elf || exit 1
gcc-14 -std=gnu99 -O2 -ffp-contract=off -Isrc src/daa.c target/bench.c -o $T/pc
echo "PC:     $($T/pc)"; $Q -kernel $T/b.elf | sed 's/^/target: /'
echo "target unit tests, a twentieth of the random scenes: $($Q -kernel $T/t.elf | tail -1)"
arm-none-eabi-size $T/daa.o; awk '{print "stack", $2, "bytes", $1}' $T/daa.su | sed 's/src.daa.c:[0-9:]*//'
