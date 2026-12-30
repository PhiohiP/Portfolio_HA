/* Same scenes on the PC and on the target: prints a hash of every output bit,
 * and on the target the instruction count of the heaviest cycle. */
#include "daa.h"
#include <stdio.h>
#include <string.h>
static unsigned long long r = 11; static float R(float lo, float hi) { r = r*6364136223846793005ULL + 1442695040888963407ULL; return lo + (hi - lo)*((float)(r >> 40)/16777216.0F); }
#ifdef __arm__
#define ST(x) (*(volatile uint32_t *)(0xE000E000U + (x)))
static void t0(void) { ST(0x14) = 0xFFFFFF; ST(0x18) = 0; ST(0x10) = 5; } static uint32_t t1(void) { return 0xFFFFFF - ST(0x18); }
#endif
static int k_; static void scene(daa_input_t *in, int n) { int i; memset(in, 0, sizeof *in); in->own = (daa_state_t){R(-9,9),R(-9,9),R(60,120),R(-4,4),25.72F,0}; in->wind_e = R(-4,4); in->mission_vn = 25.72F; in->mission_alt = 100; in->alt_min = 18.3F; in->alt_max = 121.9F; in->n_traffic = (uint32_t)n; for (i = 0; i < n; i++) in->traffic[i] = (daa_track_t){(uint32_t)i + 1U + (uint32_t)(k_ / 3 % 2), {R(-2500,2500),R(-2500,2500),R(20,200),R(-70,70),R(-70,70),R(-3,3)},R(0,2),R(0,2)}; k_++; }
int main(void) { uint32_t h = 2166136261U; int k, act = 0; daa_ctx_t c; daa_input_t in; daa_output_t o; daa_init(&c); memset(&o, 0, sizeof o);
  for (k = 0; k < 3000; k++) { uint32_t q[20], i; scene(&in, k % 9); if (k % 7 == 0) daa_init(&c); daa_step(&c, &in, &o); daa_step(&c, &in, &o); if (k % 5 == 0) in.n_traffic = (uint32_t)(k % 3); if (k % 11 == 0) in.surv_age = 9; if (k % 13 == 0) in.own.u = -9000; daa_step(&c, &in, &o); act += o.active; for (i = 0; i < 8; i++) q[i] = (uint32_t)o.alert[i]; q[8] = (uint32_t)o.status; q[9] = o.active; q[10] = o.recovery; q[11] = (uint32_t)o.dir; memcpy(q + 12, &o.alt, 4); memcpy(q + 13, &o.score, 4); q[14] = (uint32_t)c.clear_count; q[15] = c.history; q[16] = c.n_mem; q[17] = (uint32_t)c.blind; q[18] = (uint32_t)c.bad_own; memcpy(q + 19, &c.last_alt, 4); for (i = 0; i < 20; i++) h = (h ^ q[i])*16777619U; }
  printf("output hash %08lx over %d scenes, %d with an advisory\n", (unsigned long)h, k, act);
#ifdef __arm__
  { uint32_t w = 0, idle = 0, t; for (k = 0; k < 400; k++) { scene(&in, 8); daa_init(&c); c.active = false; for (int z = 0; z < 3; z++) daa_step(&c, &in, &o); for (int j = 0; j < 8; j++) in.traffic[j].id += 50; in.traffic[0].s.e += 9; c.active = false; c.history = 3; t0(); daa_step(&c, &in, &o); t = t1(); if (t > w) w = t; c.active = true; c.dir = k % 36; c.alt_idx = k % 3; t0(); daa_step(&c, &in, &o); t = t1(); if (t > w) w = t; }
    in.n_traffic = 0; daa_init(&c); t0(); daa_step(&c, &in, &o); idle = t1(); printf("ticks heaviest %lu, no traffic %lu\n", (unsigned long)w, (unsigned long)idle); }
  { static const float x[3] = {1.5F, 2.5F, 3.5F}; volatile float s = 0; uint32_t t; int n = 100000; (void)x; (void)s; t0(); __asm volatile("1: subs %0,#1\n bne 1b" : "+r"(n)); t = t1(); printf("calibration: 200000 instructions = %lu ticks\n", (unsigned long)t); }
#endif
  return 0; }
