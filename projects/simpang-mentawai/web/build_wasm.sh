#!/bin/sh
# build_wasm.sh SRC_DIR OUT.wasm
clang --target=wasm32 -O2 -ffp-contract=off -fno-builtin-memset -fno-builtin-memcpy -nostdlib -I"$1" -Wl,--no-entry -Wl,--allow-undefined -Wl,-z,stack-size=65536 "$(dirname "$0")/src/flight.c" -o "$2"
