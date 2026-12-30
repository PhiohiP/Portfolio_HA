MEMORY { F (rx) : ORIGIN = 0x08000000, LENGTH = 1024K  R (rwx) : ORIGIN = 0x20000000, LENGTH = 128K }
_estack = 0x20020000;
SECTIONS { .text : { KEEP(*(.vec)) *(.text*) *(.rodata*) . = ALIGN(4); __init_array_start = .; KEEP(*(.init_array*)) __init_array_end = .; __preinit_array_start = .; __preinit_array_end = .; } >F
 .ARM.exidx : { __exidx_start = .; *(.ARM.exidx*) __exidx_end = .; . = ALIGN(4); } >F
 _sidata = LOADADDR(.data); .data : { _sdata = .; *(.data*) . = ALIGN(4); _edata = .; } >R AT>F
 .bss : { _sbss = .; *(.bss*) *(COMMON) . = ALIGN(4); _ebss = .; } >R end = .; _end = .; }
