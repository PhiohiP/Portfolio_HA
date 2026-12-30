/* Smallest start-up for an STM32F405 (Cortex-M4F). Turns the FPU on. */
#include <stdint.h>
#include <string.h>
extern uint32_t _sidata, _sdata, _edata, _sbss, _ebss, _estack; extern int main(void); extern void initialise_monitor_handles(void); extern void exit(int); extern void __libc_init_array(void);
void _init(void) {} void _fini(void) {}
void reset(void) { *(volatile uint32_t *)0xE000ED88 |= 0xFU << 20; __asm volatile("dsb; isb"); memcpy(&_sdata, &_sidata, (size_t)((char *)&_edata - (char *)&_sdata)); memset(&_sbss, 0, (size_t)((char *)&_ebss - (char *)&_sbss)); __libc_init_array(); initialise_monitor_handles(); exit(main()); }
static void stop(void) { exit(99); }
__attribute__((section(".vec"), used)) static void (*const vec[16])(void) = {(void (*)(void))&_estack, reset, stop, stop, stop, stop, stop, 0, 0, 0, 0, stop, stop, 0, stop, stop};
