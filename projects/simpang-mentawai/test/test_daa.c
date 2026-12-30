/* Requirements-based tests. Each T("ID ...") names the requirement it checks. */
#include "daa.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
#include <stdlib.h>
static int n_ok, n_bad, stop_first; static const char *cur;
#ifndef LESS
#define LESS 1                       /* the slow emulator runs a twentieth of the random scenes */
#endif
#define T(id) (cur = id, printf("TEST %s\n", id))
#define CK(c) do { if (c) n_ok++; else { n_bad++; printf("FAIL %s line %d: %s\n", cur, __LINE__, #c); if (stop_first) { fflush(stdout); exit(1); } } } while (0)
static daa_input_t base(void) { daa_input_t i; memset(&i, 0, sizeof i); i.own = (daa_state_t){0,0,100,0,25.72F,0}; i.mission_vn = 25.72F; i.mission_alt = 100; i.alt_min = 18.3F; i.alt_max = 121.9F; for (uint32_t k = 0; k < 8; k++) i.traffic[k].id = k + 1; return i; }
static daa_input_t with(daa_state_t s) { daa_input_t i = base(); i.n_traffic = 1; i.traffic[0].s = s; return i; }
/* the same aircraft, now 5 km abeam and level */
static daa_input_t gone(void) { return with((daa_state_t){5000,0,100,0,25.72F,0}); }
/* run a scene for n cycles, aircraft moving in a straight line */
static daa_output_t runs(daa_ctx_t *c, daa_input_t *i, int n) { daa_output_t o; for (; n > 0; n--) { daa_step(c, i, &o); for (uint32_t k = 0; k < i->n_traffic && k < 8; k++) { i->traffic[k].s.e += i->traffic[k].s.ve; i->traffic[k].s.n += i->traffic[k].s.vn; } } return o; }
static daa_output_t once(const daa_input_t *i) { daa_ctx_t c; daa_output_t o; daa_init(&c); daa_step(&c, i, &o); daa_step(&c, i, &o); return o; }
static bool near(float a, float b, float e) { return fabsf(a - b) <= e; }
/* Independent double-precision replay of a candidate, written from the
 * requirement and not from the code. */
static double replayx(const daa_input_t *in, int from, int to, double alt, int hz, int paths) {
  double x = 0, y = 0, u = in->own.u, m = 100, v = hypot(in->own.ve - in->wind_e, in->own.vn - in->wind_n); int k, w, d = ((to - from + 53) % 36) - 17; unsigned q; static double pe[8][3], pn[8][3];
  static double ve[8][3], vn[8][3]; const double lim = 762.0*762.0;
  for (q = 0; q < in->n_traffic; q++) for (w = 0; w < paths; w++) { pe[q][w] = in->traffic[q].s.e - in->own.e; pn[q][w] = in->traffic[q].s.n - in->own.n; }
  for (k = 1; k <= hz; k++) { int st = k < abs(d) ? k : abs(d); double a = (from + (d < 0 ? -st : st))*M_PI/18, sa = sin(a), ca = cos(a); x += v*sa + in->wind_e; y += v*ca + in->wind_n; u = alt > u ? fmin(u + 2.54, alt) : fmax(u - 2.54, alt);
    for (q = 0; q < in->n_traffic; q++) { const daa_state_t *s = &in->traffic[q].s; double c1 = s->u + s->vu*k - u, sv = c1*c1/(95.25*95.25); for (w = 0; w < paths; w++) { if (k <= 10) { double tr = (w == 0 ? 0 : w == 1 ? 1 : -1)*k*M_PI/60, sr = sin(tr), cr = cos(tr); ve[q][w] = s->ve*cr + s->vn*sr; vn[q][w] = s->vn*cr - s->ve*sr; } pe[q][w] += ve[q][w]; pn[q][w] += vn[q][w]; { double dx = pe[q][w] - x, dy = pn[q][w] - y, sh = (dx*dx + dy*dy)/lim, sm = sh > sv ? sh : sv; if (sm < m) m = sm; } } } }
  return m; }
static double replayh(const daa_input_t *in, int from, int to, double alt, int hz) { return replayx(in, from, to, alt, hz, 1); }   /* traffic flies straight on */
static double replay1(const daa_input_t *in, int from, int to, double alt) { return replayx(in, from, to, alt, 40, 1); }
static double replay(const daa_input_t *in, int from, int to, double alt) { return replayx(in, from, to, alt, 40, 3); }            /* and may turn */
#define SEE(x) do { int z_; for (z_ = 0; z_ < 3; z_++) daa_step(&c, &(x), &o); } while (0)
int main(int argc, char **argv) {
  (void)argv; stop_first = argc > 1;                              /* any argument: stop at the first failure (tools/mutate.py) */
  float s; int i, j;
  T("LLR-01 range check rejects values outside, NaN and infinity");
  CK(daa_in_range(1,0,2)); CK(daa_in_range(0,0,2)); CK(daa_in_range(2,0,2)); CK(!daa_in_range(-0.1F,0,2)); CK(!daa_in_range(2.1F,0,2)); CK(!daa_in_range(NAN,0,2)); CK(!daa_in_range(INFINITY,0,2)); CK(!daa_in_range(-INFINITY,0,2));
  T("LLR-02 each state field is checked on both sides");
  { const float hi[6] = {100000,100000,20000,350,350,100}, lo[6] = {-100000,-100000,-500,-350,-350,-100};
    daa_state_t z = {0,0,0,0,0,0}; CK(daa_state_ok(&z));
    for (i = 0; i < 6; i++) { daa_state_t q = z; float *f = (float *)&q; f[i] = hi[i]; CK(daa_state_ok(&q)); f[i] = hi[i]*1.01F; CK(!daa_state_ok(&q)); f[i] = lo[i]; CK(daa_state_ok(&q)); f[i] = lo[i]*1.01F; CK(!daa_state_ok(&q)); f[i] = NAN; CK(!daa_state_ok(&q)); } }
  T("LLR-03 conflict prediction, hand-worked cases");
  { daa_state_t r = {0,1609.6F,0,0,-50,0};                      /* reaches 609.6 m at t = 20 s */
    CK(!daa_conflict(&r,609.6F,76.2F,19.9F)); CK(daa_conflict(&r,609.6F,76.2F,20.1F));
    r.e = 609; CK(daa_conflict(&r,609.6F,76.2F,60)); r.e = 610; CK(!daa_conflict(&r,609.6F,76.2F,60));   /* passes abeam */
    r.e = 0; r.u = 76; CK(daa_conflict(&r,609.6F,76.2F,60)); r.u = 76.3F; CK(!daa_conflict(&r,609.6F,76.2F,60)); r.u = -76; CK(daa_conflict(&r,609.6F,76.2F,60)); r.u = -76.3F; CK(!daa_conflict(&r,609.6F,76.2F,60));
    r = (daa_state_t){0,3000,176.2F,0,-100,-5};                 /* in height band 20..50.5 s, in range 23.9..36.1 s */
    CK(daa_conflict(&r,609.6F,76.2F,60)); CK(!daa_conflict(&r,609.6F,76.2F,23)); CK(daa_conflict(&r,609.6F,76.2F,24.5F));
    r = (daa_state_t){0,3000,176.2F,0,-100,-2.5F}; CK(!daa_conflict(&r,609.6F,76.2F,60)); /* descends too late */
    r = (daa_state_t){0,3000,-176.2F,0,-100,5}; CK(daa_conflict(&r,609.6F,76.2F,60));
    r = (daa_state_t){0,3000,0,0,-100,10}; CK(!daa_conflict(&r,609.6F,76.2F,60));         /* climbs clear in 7.6 s */
    r = (daa_state_t){0,1000,0,0,50,0}; CK(!daa_conflict(&r,609.6F,76.2F,60));            /* opening */
    r = (daa_state_t){0,500,0,0,50,0}; CK(daa_conflict(&r,609.6F,76.2F,60));              /* already inside */
    r = (daa_state_t){500,0,100,0,0,-1}; CK(daa_conflict(&r,609.6F,76.2F,60)); CK(!daa_conflict(&r,609.6F,76.2F,20)); /* no horizontal motion */
    r = (daa_state_t){609.6F,0,0,0,0,0}; CK(!daa_conflict(&r,609.6F,76.2F,60));           /* boundary is outside */
    r = (daa_state_t){0,0,76.2F,0,0,0}; CK(!daa_conflict(&r,609.6F,76.2F,60));
    r = (daa_state_t){0,0,176.2F,0,0,-5}; CK(!daa_conflict(&r,609.6F,76.2F,20));          /* touches the edge at t_max */
    r = (daa_state_t){612,0,0,-0.05F,0,0}; CK(daa_conflict(&r,609.6F,76.2F,60));          /* slow closing still counts */
    r = (daa_state_t){0,0,76.25F,0,0,-0.0011F}; CK(daa_conflict(&r,609.6F,76.2F,60)); }
  T("LLR-04 nearest heading and speed");
  for (i = 0; i < 36; i++) for (j = -4; j <= 4; j += 4) { float a = (10*i + j)*0.017453293F; CK(daa_nearest_dir(30*sinf(a),30*cosf(a),&s) == i); CK(s <= 30.001F && s >= 29.8F); }
  T("LLR-05 shortest turn");
  for (i = 0; i < 36; i++) for (j = 0; j < 36; j++) { int d = daa_dir_diff(i,j); CK(d >= -17 && d <= 18 && (i + d + 36) % 36 == j); }
  T("LLR-06 one turn step reaches the target the short way");
  for (i = 0; i < 36; i++) for (j = 0; j < 36; j++) { int d = daa_dir_diff(i,j), k = i, m; d = d < 0 ? -d : d; for (m = 0; m < d; m++) { CK(k != j); k = daa_turn_step(k,j); } CK(k == j); CK(daa_turn_step(j,j) == j); }
  T("LLR-07 height step");
  CK(near(daa_alt_step(50,100),52.54F,1e-4F)); CK(near(daa_alt_step(50,20),47.46F,1e-4F)); CK(daa_alt_step(99,100) == 100); CK(daa_alt_step(21,20) == 20); CK(daa_alt_step(20,20) == 20);
  T("LLR-08 separation measure is 1 on the buffered boundary");
  CK(near(daa_sep(762,0,0),1,1e-5F)); CK(near(daa_sep(0,-762,0),1,1e-5F)); CK(near(daa_sep(0,0,95.25F),1,1e-5F)); CK(near(daa_sep(0,0,-95.25F),1,1e-5F)); CK(daa_sep(761,0,95) < 1); CK(daa_sep(763,0,0) > 1); CK(daa_sep(0,0,96) > 1); CK(near(daa_sep(1524,0,95.25F),4,1e-4F)); CK(daa_sep(50000,0,0) == 100);
  T("LLR-10 LLR-09 head-on traffic: the command keeps clear with the least departure");
  { daa_input_t in = with((daa_state_t){0,2300,100,0,-50,0}); in.traffic[0].s.n = 1950; daa_output_t o = once(&in); CK(o.active);
    in = with((daa_state_t){0,1450,100,0,-20,0}); in.own.vn = 25.72F; o = once(&in); CK(o.active && !o.recovery && o.score >= 1 && o.dir > 0 && o.dir < 18);
    for (i = 0; i <= o.dir; i++) { if (i < o.dir) { CK(replay(&in,0,i,100) < 1.001); CK(replay(&in,0,(36 - i) % 36,100) < 1.001); } else CK(near((float)replay(&in,0,i,o.alt),o.score,0.003F)); } }
  T("LLR-10 overtaking traffic from each side is avoided to the other side");
  { daa_input_t a = with((daa_state_t){-300,-1500,100,0,90,0}), b = with((daa_state_t){300,-1500,100,0,90,0}); daa_output_t oa = once(&a), ob = once(&b);
    CK(oa.active && oa.dir > 0 && oa.dir <= 18); CK(ob.active && ob.dir >= 18); }
  T("LLR-10 traffic slightly above and hard to turn from: go down");
  { daa_input_t in = with((daa_state_t){0,2600,165,0,-90,0}); daa_output_t o = once(&in); CK(o.active); CK(o.alt == 18.3F); CK(!o.recovery); }
  T("LLR-10 traffic slightly below: go up");
  { daa_input_t in = with((daa_state_t){0,2300,30,0,-90,0}); in.alt_max = 150; daa_output_t o = once(&in); CK(o.active); CK(o.alt == 150); CK(!o.recovery); }
  T("LLR-10 no safe candidate: largest separation and recovery flag");
  { daa_input_t in = with((daa_state_t){0,400,100,0,-60,0}); daa_output_t o = once(&in); CK(o.active); CK(o.recovery); CK(o.score < 1 && o.score > 0); CK(o.alert[0] == DAA_WARNING); }
  T("LLR-10 two aircraft: the command clears both");
  { daa_input_t in = with((daa_state_t){0,1450,100,0,-20,0}); daa_output_t o, o1 = once(&in); in.n_traffic = 2; in.traffic[1].s = (daa_state_t){1300,300,100,0,0,0}; o = once(&in); CK(o1.active && o1.dir < 18 && !o1.recovery); CK(o.active && !o.recovery && (o.dir != o1.dir || o.alt != o1.alt)); CK(replay(&in,0,o.dir,o.alt) > 0.999 && replay(&in,0,o1.dir,o1.alt) < 1); }
  T("LLR-11 initial context is inactive");
  { daa_ctx_t c; memset(&c, 1, sizeof c); c.active = true; daa_init(&c); CK(c.blind == 0 && c.n_mem == 0U && c.bad_own == 0 && c.last_alt == 0); CK(!c.active && c.dir == 0 && c.alt_idx == 0 && c.clear_count == 0 && c.history == 0U); }
  T("LLR-12 advisory holds, ends only after five clear cycles");
  { daa_ctx_t c; daa_output_t o; daa_input_t in = with((daa_state_t){0,2000,100,0,-50,0}), cl = gone(); int d0; daa_init(&c); c.history = 1U; daa_step(&c,&in,&o); d0 = o.dir; CK(o.active);
    daa_step(&c,&in,&o); CK(o.active && o.dir == d0);
    for (i = 0; i < 4; i++) { daa_step(&c,&cl,&o); CK(o.active && o.dir == d0); }
    daa_step(&c,&in,&o); CK(o.active);                         /* count restarts */
    for (i = 0; i < 4; i++) { daa_step(&c,&cl,&o); CK(o.active); }
    daa_step(&c,&cl,&o); CK(!o.active); CK(o.score > 40); daa_step(&c,&cl,&o); CK(!o.active); }
  T("LLR-12 clear means 1.2, not just 1");
  { daa_ctx_t c; daa_output_t o; daa_input_t in = with((daa_state_t){0,2000,100,0,-50,0}); daa_init(&c); c.history = 1U; daa_step(&c,&in,&o); CK(o.active);
    in.traffic[0].s = (daa_state_t){800,0,100,0,25.72F,0};     /* 800 m abeam, same speed: measure 1.10 */
    for (i = 0; i < 8; i++) { daa_step(&c,&in,&o); CK(o.active); }
    in.traffic[0].s.e = 860; for (i = 0; i < 5; i++) daa_step(&c,&in,&o); CK(!o.active); /* 1.27 */
    in.traffic[0].s.e = 800; daa_step(&c,&in,&o); CK(!o.active); CK(near(o.score,1.102F,0.002F)); }
  T("LLR-12 an advisory that stops being safe is replaced");
  { daa_ctx_t c; daa_output_t o; daa_input_t in = with((daa_state_t){0,1450,100,0,-20,0}); int d0; daa_init(&c); c.history = 1U; daa_step(&c,&in,&o); d0 = o.dir; CK(!o.recovery);
    in.n_traffic = 2; in.traffic[1].s = (daa_state_t){1300,300,100,0,0,0}; daa_step(&c,&in,&o); CK(o.active && o.dir != d0 && !o.recovery); }
  T("LLR-12 in recovery the command changes only for a gain above 20 percent");
  { daa_ctx_t c; daa_output_t o, f; daa_input_t in = with((daa_state_t){0,400,100,0,-60,0}); daa_init(&c); f = once(&in);
    c.active = true; c.dir = f.dir == 0 ? 35 : f.dir - 1; c.alt_idx = f.alt == 100 ? 0 : f.alt == 18.3F ? 1 : 2; int d0 = c.dir; daa_step(&c,&in,&o); CK(o.recovery); CK(o.score*1.2F >= f.score ? o.dir == d0 : o.dir == f.dir);
    c.active = true; c.dir = 0; c.alt_idx = 0; c.clear_count = 0; daa_step(&c,&in,&o); CK(o.dir == f.dir && o.alt == f.alt); CK(o.score == f.score); }
  T("LLR-13 alert levels by time to loss of well clear");
  { const float t[6] = {24,26,59,61,-1,0}; const daa_alert_t e[4] = {DAA_WARNING,DAA_CAUTION,DAA_CAUTION,DAA_NONE};
    for (i = 0; i < 4; i++) { daa_input_t in = with((daa_state_t){0,609.6F + 75.72F*t[i],100,0,-50,0}); daa_output_t o = once(&in); CK(o.alert[0] == e[i]); CK(o.alert[1] == DAA_NONE); }
    daa_input_t in = with((daa_state_t){2000,0,100,-40,25.72F,0}); daa_output_t o = once(&in); CK(o.alert[0] == DAA_CAUTION);     /* uses relative east and north speed */
    in = with((daa_state_t){0,0,300,0,25.72F,-10}); in.own.vu = -5; o = once(&in); CK(o.alert[0] == DAA_WARNING); in.own.vu = -9; o = once(&in); CK(o.alert[0] == DAA_NONE); }
  T("LLR-14 no traffic: healthy, quiet, repeatable");
  { daa_input_t in = base(); daa_output_t o = once(&in), o2; CK(o.status == DAA_OK && !o.active && !o.recovery && o.dir == 0 && o.alt == 0 && o.score == 100); o2 = once(&in); CK(memcmp(&o,&o2,sizeof o) == 0); }
  T("LLR-14 position offset does not matter");
  { daa_input_t a = with((daa_state_t){0,2000,100,0,-50,0}), b = a; daa_output_t oa, ob; b.own.e += 5000; b.own.n -= 7000; b.traffic[0].s.e += 5000; b.traffic[0].s.n -= 7000; oa = once(&a); ob = once(&b); CK(oa.dir == ob.dir && oa.alt == ob.alt && near(oa.score,ob.score,0.01F)); }
  T("LLR-15 LLR-27 unusable ownship or mission data: fail at once, the advisory held for ten seconds, then all cleared");
  { for (i = 0; i < 17; i++) { daa_input_t in = with((daa_state_t){0,2000,100,0,-50,0}), ok; daa_ctx_t c; daa_output_t o; int d0, k; float a0; daa_init(&c); c.history = 1U; daa_step(&c,&in,&o); CK(o.active); d0 = o.dir; a0 = o.alt; ok = in;
      if (i == 0) in.own.e = NAN; if (i == 1) in.own.vn = 3; if (i == 2) in.own.vn = 70; if (i == 3) in.mission_vn = 3; if (i == 4) in.mission_vn = 70; if (i == 5) in.mission_alt = -501; if (i == 6) in.mission_alt = 20001; if (i == 7) in.own.ve = NAN; if (i == 8) in.mission_alt = NAN; if (i == 9) in.wind_e = 41; if (i == 10) { in.wind_n = 41; in.own.vn = 66.72F; } if (i == 11) in.wind_n = NAN; if (i == 12) in.alt_min = 122; if (i == 13) in.alt_max = 18; if (i == 14) in.alt_min = NAN; if (i == 15) in.alt_max = 20001; if (i == 16) in.alt_min = -501;
      for (k = 1; k <= 10; k++) { daa_step(&c,&in,&o); CK(o.status == DAA_FAIL && o.active && o.recovery && o.dir == d0 && o.alt == a0 && o.score == 0 && o.alert[0] == DAA_NONE); CK(c.n_mem == 1U && c.mem[0].age == (float)k && near(c.mem[0].s.n,2000 - 50.0F*(float)k,0.01F)); }
      daa_step(&c,&in,&o); CK(o.status == DAA_FAIL && !o.active && !o.recovery && o.dir == 0 && o.alt == 0); CK(!c.active && c.n_mem == 0U); daa_step(&c,&in,&o); CK(o.status == DAA_FAIL && !o.active); daa_step(&c,&ok,&o); CK(o.status == DAA_OK && !o.active && c.bad_own == 0); }
    daa_input_t in = gone(); daa_ctx_t c; daa_output_t o; in.traffic[0].s = (daa_state_t){3000,1000,150,-7,3,-2}; daa_init(&c); daa_step(&c,&in,&o); { daa_state_t s = c.mem[0].s; in.own.u = NAN; daa_step(&c,&in,&o); CK(o.status == DAA_FAIL && !o.active && !o.recovery); CK(near(c.mem[0].s.e,s.e - 7,1e-3F) && near(c.mem[0].s.n,s.n + 3,1e-3F) && near(c.mem[0].s.u,s.u + s.vu,1e-3F)); } }
  T("LLR-16 silent sensor: degraded, still guiding");
  { daa_input_t in = with((daa_state_t){0,2000,100,0,-50,0}); daa_output_t o; in.surv_age = 3; o = once(&in); CK(o.status == DAA_OK); in.surv_age = 3.1F; o = once(&in); CK(o.status == DAA_DEGRADED && o.active); in.surv_age = -1; o = once(&in); CK(o.status == DAA_DEGRADED); in.surv_age = NAN; o = once(&in); CK(o.status == DAA_DEGRADED); }
  T("LLR-17 more tracks than capacity: degraded, first eight used");
  { daa_input_t in = base(); daa_output_t o; for (i = 0; i < 8; i++) in.traffic[i].s = (daa_state_t){5000.0F + 900*(float)i,5000,3000,0,0,0}; in.traffic[7].s = (daa_state_t){0,2000,100,0,-50,0}; in.n_traffic = 8; o = once(&in); CK(o.status == DAA_OK && o.active && o.alert[7] == DAA_WARNING && o.alert[0] == DAA_NONE); in.n_traffic = 9; o = once(&in); CK(o.status == DAA_DEGRADED && o.active); in.n_traffic = 0xFFFFFFFFU; o = once(&in); CK(o.status == DAA_DEGRADED && o.active); in.n_traffic = 7; o = once(&in); CK(!o.active); }
  T("LLR-18 an old track is moved forward to now");
  { daa_input_t a = with((daa_state_t){-40,2200,108,10,-50,-2}), b = with((daa_state_t){0,2000,100,10,-50,-2}); daa_output_t oa, ob; a.traffic[0].age = 4; oa = once(&a); ob = once(&b); CK(oa.active); CK(oa.dir == ob.dir && oa.alt == ob.alt && near(oa.score,ob.score,0.001F)); }
  T("LLR-19 bad or stale track: left out and reported, others still used");
  { daa_input_t in = with((daa_state_t){0,2000,100,0,-50,0}); daa_output_t o, r = once(&in); in.n_traffic = 2; in.traffic[1] = in.traffic[0]; in.traffic[0].s.u = NAN; o = once(&in); CK(o.status == DAA_DEGRADED && o.active && o.dir == r.dir && o.alert[0] == DAA_NONE && o.alert[1] == DAA_WARNING);
    in.traffic[0].s.u = 100; in.traffic[0].age = 5; o = once(&in); CK(o.status == DAA_OK); in.traffic[0].age = 5.1F; o = once(&in); CK(o.status == DAA_DEGRADED && o.active); in.traffic[0].age = -0.1F; o = once(&in); CK(o.status == DAA_DEGRADED);
    in.n_traffic = 1; o = once(&in); CK(o.status == DAA_DEGRADED && !o.active); }
  T("LLR-09 vertical path stops at the target height and follows intruder climb");
  { daa_input_t in = with((daa_state_t){0,1800,-20,0,-75,3}); daa_output_t o = once(&in); CK(o.active);
    in = with((daa_state_t){0,2000,240,0,25.72F,-3}); o = once(&in); CK(!o.active); CK(o.score > 100*0.03F); }
  T("LLR-09 LLR-04 ownship heading matters: turns start from the present heading");
  { const float hd[4] = {90,-90,45,-120}; for (i = 0; i < 4; i++) { daa_input_t in = with((daa_state_t){200,1700,100,0,-50,0}); daa_output_t o; int from = ((int)hd[i]/10 + 36) % 36, to; if (i == 2) { from = 5; } { float a = (float)from*0.17453293F; in.own.ve = 25.72F*sinf(a); in.own.vn = 25.72F*cosf(a); } o = once(&in); CK(o.active); to = o.dir; CK(near(o.score,(float)replay(&in,from,to,o.alt),0.003F)); } }
  T("LLR-10 LLR-09 every choice agrees with an exhaustive independent search");
  { unsigned long long r = 7; int k, nsafe = 0, nrec = 0, ndown = 0, nup = 0; for (k = 0; k < 30000/LESS; k++) { daa_input_t in = base(); daa_output_t o; int a, d, m = 0, cost = 999, bd = -1, ba = 0; double al[3] = {100,18.3,121.9}, bs = -1, sc[3][36]; bool sf = false, tight = false;
#define R(lo,hi) (r = r*6364136223846793005ULL + 1442695040888963407ULL, (float)((lo) + ((hi)-(lo))*(double)(r >> 40)/16777216.0))
      in.n_traffic = 1 + (k % 2); for (d = 0; d < (int)in.n_traffic; d++) in.traffic[d].s = (daa_state_t){R(-2500,2500),R(-2500,2500),R(20,200),R(-70,70),R(-70,70),k % 3 ? 0 : R(-3,3)};
      if (k % 4 == 3) { in.wind_e = R(-12,12); in.wind_n = R(-12,12); in.own.ve = in.wind_e; in.own.vn = 25.72F + in.wind_n; in.alt_min = R(18,60); al[1] = in.alt_min; in.alt_max = R(122,190); al[2] = in.alt_max; }
      o = once(&in); { double st = replayh(&in,0,m,100,25); if (fabs(st - 0.8) > 2e-3) CK(o.active == (st < 0.8)); } if (!o.active) { CK(near(o.score,(float)replay1(&in,0,0,100),0.002F*o.score+0.002F)); continue; }
      for (a = 0; a < 3; a++) for (d = 0; d < 36; d++) { double s0 = sc[a][d] = replay(&in,0,d,al[a]); if (fabs(s0 - 1) < 2e-3) tight = true; if (s0 >= 1) sf = true; if (s0 > bs) bs = s0; }
      if (tight) continue;
      if (sf) { for (a = 0; a < 3; a++) for (d = 0; d < 36; d++) if (sc[a][d] >= 1) { int c = (d > 18 ? 2*(36 - d) + 12 : 2*d) + (a ? 6 : 0); if (c < cost) { cost = c; bd = d; ba = a; } } CK(!o.recovery); CK(o.dir == bd && near(o.alt,(float)al[ba],0.01F)); CK(near(o.score,(float)sc[ba][bd],0.002F*o.score)); nsafe++; ndown += ba == 1; nup += ba == 2; }
      else { CK(o.recovery); CK(near(o.score,(float)bs,0.002F)); nrec++; } }
    printf("  random scenes: safe %d (down %d, up %d), recovery %d\n", nsafe, ndown, nup, nrec); CK(nsafe > 500/LESS && nrec > 100/LESS && ndown > 20/LESS && nup > 20/LESS); }
  T("LLR-10 equal choices: turn right");
  { daa_input_t in = with((daa_state_t){0,1200,100,0,-60,0}); daa_output_t o = once(&in); CK(o.recovery && o.dir > 0 && o.dir <= 18); in = with((daa_state_t){0,1450,100,0,-20,0}); o = once(&in); CK(!o.recovery && o.dir <= 18); }
  T("LLR-10 LLR-12 a predicted separation of exactly 1 counts as clear");
  { const float ee[2] = {762.0F, 780.0F}; for (i = 0; i < 2; i++) { float n = 0; for (j = 0; j < 10; j++) n += 25.72F; daa_input_t in = with((daa_state_t){ee[i],n,100,0,0,0}); daa_ctx_t c; daa_output_t o = once(&in); const float w = ee[i]*ee[i]/762.0F/762.0F; CK(near(o.score, w, 1e-5F)); if (i == 0) CK(o.score == 1.0F); CK(!o.active);   /* a hovering aircraft passed at exactly 762 m */
      daa_init(&c); c.active = true; c.dir = 9; daa_step(&c,&in,&o); CK(o.active && !o.recovery && o.dir == 0);   /* replaced by the mission heading */
      in.mission_ve = 25.72F; in.mission_vn = 0; daa_init(&c); c.active = true; c.dir = 0; daa_step(&c,&in,&o); CK(o.active && !o.recovery && o.dir == 0 && near(o.score, w, 1e-5F)); } } /* held */
  T("LLR-13 closing speed uses ownship east speed with the right sign");
  { daa_input_t in = with((daa_state_t){1500,0,100,0,0,0}); daa_output_t o; in.own.ve = 25.72F; in.own.vn = 0; o = once(&in); CK(o.alert[0] == DAA_CAUTION); in.own.ve = -25.72F; o = once(&in); CK(o.alert[0] == DAA_NONE); }
  T("LLR-18 height is moved forward too");
  { daa_input_t in = with((daa_state_t){0,0,200,0,25.72F,-6}); daa_output_t o; in.traffic[0].age = 5; o = once(&in); CK(near(o.score,0,0.01F) || o.active); in = with((daa_state_t){0,0,250,0,25.72F,4}); in.traffic[0].age = 5; in.own.vu = 0; o = once(&in); CK(!o.active); CK(near(o.score,(174*174)/(95.25F*95.25F),0.01F)); }
  T("LLR-12 a held command stays while it is safe, even if a cheaper one exists");
  { unsigned long long r = 5; int held = 0; for (i = 0; i < 4000/LESS; i++) { daa_input_t in = with((daa_state_t){R(-2200,2200),R(-1500,2500),R(20,220),R(-40,40),R(-40,40),0}); daa_ctx_t c; daa_output_t o; int d0 = i % 36, a0 = i % 3; double al[3] = {100,18.3,121.9}, s0 = replay(&in,0,d0,al[a0]); if (s0 < 1.002 || s0 > 3) continue; daa_init(&c); c.active = true; c.dir = d0; c.alt_idx = a0; daa_step(&c,&in,&o); CK(o.active && !o.recovery && o.dir == d0 && near(o.alt,(float)al[a0],0.01F) && near(o.score,(float)s0,0.003F*(float)s0)); held++; } CK(held > 200/LESS); }
  T("LLR-20 avoidance starts on two threat cycles out of three, not on one");
  { const struct { int n; int thr[6]; int act; } q[6] = {{1,{1},0},{2,{1,1},1},{3,{1,0,1},1},{4,{1,0,0,1},0},{3,{0,1,1},1},{6,{1,0,0,1,0,0},0}};
    for (i = 0; i < 6; i++) { daa_ctx_t c; daa_output_t o; daa_input_t a = with((daa_state_t){0,2000,100,0,-50,0}), b = gone(); daa_init(&c); for (j = 0; j < q[i].n; j++) { daa_step(&c, q[i].thr[j] ? &a : &b, &o); if (j < q[i].n - 1) CK(!o.active); } CK(o.active == (q[i].act != 0)); } }
  T("LLR-20 a threat later than 25 s, or with a measure of 0.8 or more, does not start it");
  { daa_input_t in = with((daa_state_t){0,2700,100,0,-50,0}); daa_output_t o = once(&in); CK(!o.active && o.score < 0.8F); in.traffic[0].s = (daa_state_t){685,0,100,0,25.72F,0}; o = once(&in); CK(!o.active && o.score > 0.8F && o.score < 1); in.traffic[0].s.e = 678; o = once(&in); CK(o.active); }
  T("LLR-21 wind: heading is taken through the air, the path over the ground");
  { daa_input_t in = base(); daa_output_t o; in.own.ve = 15; in.wind_e = 15; in.n_traffic = 1; in.traffic[0].s = (daa_state_t){900,1028.8F,100,0,0,0};   /* drifts 600 m east in 40 s */
    { daa_ctx_t c; daa_init(&c); daa_step(&c,&in,&o); } CK(near(o.score,(float)replay1(&in,0,0,100),0.001F)); CK(o.score < 0.36F); in.wind_e = 0; in.own.ve = 0; o = once(&in); CK(o.score > 1);
    in = base(); in.own.ve = 25.72F; in.own.vn = 25.72F; in.wind_n = 25.72F; o = once(&in); CK(o.status == DAA_OK); in.own.ve = 0; o = once(&in); CK(o.status == DAA_FAIL); }   /* no airspeed left */
  T("LLR-22 height commands come from the allowed band given for this place");
  { daa_input_t in = with((daa_state_t){0,2300,560,0,-90,0}); daa_output_t o; in.own.u = 510; in.mission_alt = 510; in.alt_min = 430; in.alt_max = 540; o = once(&in); CK(o.active && !o.recovery && o.alt == 430); }
  T("LLR-23 traffic lost during a manoeuvre is flown on from memory and reported");
  { daa_input_t in = with((daa_state_t){300,2000,110,-5,-50,-1}), none = in; daa_ctx_t c; daa_output_t o; int d0; float a0, up = daa_shrink(-1, 0), u0; none.n_traffic = 0; daa_init(&c); o = runs(&c,&in,3); CK(o.active && o.status == DAA_OK); d0 = o.dir; a0 = o.alt; u0 = 110;
    for (i = 1; i <= 25; i++) { daa_input_t m = with((daa_state_t){300 - 5.0F*(float)(i + 2),2000 - 50.0F*(float)(i + 2),u0 + up*(float)i,-5,-50,up}); daa_step(&c,&none,&o); CK(o.active && o.dir == d0 && o.alt == a0); if (o.status == DAA_DEGRADED) CK(near(o.score,(float)replay(&m,0,d0,a0),0.003F*o.score)); if (i < 12) CK(o.status == DAA_DEGRADED); CK(c.n_mem == 1U && c.mem[0].age == (float)i && c.blind == i); }
    daa_step(&c,&none,&o); CK(c.n_mem == 0U && o.status == DAA_OK); }
  T("LLR-23 a track is remembered only after three sightings");
  { daa_input_t in = with((daa_state_t){300,2000,110,-5,-50,-1}), none = in; daa_ctx_t c; daa_output_t o; none.n_traffic = 0; for (i = 1; i <= 4; i++) { daa_init(&c); runs(&c,&in,i); daa_step(&c,&none,&o); CK(c.n_mem == (i < 3 ? 0U : 1U)); CK(o.status == (i < 3 ? DAA_OK : DAA_DEGRADED)); in = with((daa_state_t){300,2000,110,-5,-50,-1}); } }
  T("LLR-23 a lost aircraft that is not in the way is not reported");
  { daa_input_t a = gone(), n = a; daa_ctx_t c; daa_output_t o; n.n_traffic = 0; daa_init(&c); SEE(a); daa_step(&c,&n,&o); CK(o.status == DAA_OK && c.n_mem == 1U && o.score == 100);
    a.traffic[0].s = (daa_state_t){3000,0,100,0,25.72F,0}; daa_init(&c); SEE(a); daa_step(&c,&n,&o); CK(o.status == DAA_OK); n.own.ve = 25.72F; n.own.vn = 0; a.traffic[0].s.vn = 0; a.traffic[0].s.e = 1600; daa_init(&c); SEE(a); daa_step(&c,&n,&o); CK(o.status == DAA_DEGRADED); /* in the way of the present path only */
    n = base(); a.traffic[0].s = (daa_state_t){0,1600,100,0,0,0}; daa_init(&c); n.own.ve = 25.72F; n.own.vn = 0; SEE(a); daa_step(&c,&n,&o); CK(o.status == DAA_DEGRADED); /* of the mission only */
    /* the mission test reaches 1.2 times the enlarged volume: 914.4 m; the present path 762 m */
    n = base(); a.traffic[0].s = (daa_state_t){910,0,100,0,25.72F,0}; daa_init(&c); SEE(a); daa_step(&c,&n,&o); CK(o.status == DAA_DEGRADED); a.traffic[0].s.e = 920; daa_init(&c); SEE(a); daa_step(&c,&n,&o); CK(o.status == DAA_OK);
    a.traffic[0].s = (daa_state_t){0,0,213,0,25.72F,0}; daa_init(&c); SEE(a); daa_step(&c,&n,&o); CK(o.status == DAA_DEGRADED); a.traffic[0].s.u = 216; daa_init(&c); SEE(a); daa_step(&c,&n,&o); CK(o.status == DAA_OK);
    n.wind_e = 10; n.wind_n = -5; n.own.ve = 10; n.own.vn = 20.72F; a.traffic[0].s = (daa_state_t){0,0,100,10,20.72F,0}; daa_init(&c); SEE(a); daa_step(&c,&n,&o); CK(o.status == DAA_DEGRADED); a.traffic[0].s = (daa_state_t){1400,-750,100,-10,20.72F,0}; daa_init(&c); SEE(a); daa_step(&c,&n,&o); CK(o.status == DAA_OK); }
  T("LLR-23 the present path is judged with the enlarged volume, and the place of the scene does not matter");
  { daa_ctx_t c; daa_output_t o; for (i = 0; i < 6; i++) { daa_input_t n = base(); n.own.e = i & 2 ? 4000 : 0; n.own.n = i & 2 ? -3000 : 0; n.own.ve = 25.72F; n.own.vn = 0; n.n_traffic = 1; n.traffic[0].s = (daa_state_t){n.own.e + 900,n.own.n - (i > 3 ? 0 : i & 1 ? 740 : 780),i == 4 ? 197.0F : i == 5 ? 190.0F : 100.0F,0,0,0}; if (i > 3) n.traffic[0].s.e += 200;
      daa_init(&c); SEE(n); n.n_traffic = 0; daa_step(&c,&n,&o); CK(o.status == (i & 1 ? DAA_DEGRADED : DAA_OK)); } }
  T("LLR-23 the mission path of a lost aircraft includes the wind");
  { const struct { float we, wn, e, n; daa_status_t s; } q[4] = {{15,0,600,1029,DAA_DEGRADED},{15,0,-600,1029,DAA_OK},{0,15,0,2400,DAA_DEGRADED},{0,15,0,2700,DAA_OK}};
    for (i = 0; i < 4; i++) { daa_input_t a = base(); daa_ctx_t c; daa_output_t o; a.wind_e = q[i].we; a.wind_n = q[i].wn; a.own.ve = q[i].we + 25.72F; a.own.vn = q[i].wn; a.n_traffic = 1; a.traffic[0].s = (daa_state_t){q[i].e,q[i].n,100,0,0,0}; daa_init(&c); SEE(a); a.n_traffic = 0; daa_step(&c,&a,&o); CK(o.status == q[i].s); } }
  T("LLR-23 a number seen again replaces the memory, and there is room for eight live and eight lost aircraft");
  { daa_ctx_t c; daa_output_t o; daa_input_t a = base(), b = base(), x = base(); daa_init(&c); a.n_traffic = 8; b.n_traffic = 8; x.n_traffic = 8; for (i = 0; i < 8; i++) { a.traffic[i].s = (daa_state_t){4000,1000.0F*(float)i,900,0,25.72F,0}; b.traffic[i].s = (daa_state_t){-9000,1000.0F*(float)i,900,0,25.72F,0}; x.traffic[i].s = (daa_state_t){20000,1000.0F*(float)i,900,0,25.72F,0}; b.traffic[i].id = 101 + (uint32_t)i; x.traffic[i].id = 201 + (uint32_t)i; }
    SEE(a); CK(c.n_mem == 8U); SEE(b); CK(c.n_mem == 16U && c.mem[7].id == 108 && c.mem[8].id == 1 && c.mem[15].id == 8 && c.mem[15].age == 3 && c.mem[0].seen == 3); daa_step(&c,&x,&o); CK(c.n_mem == 16U && c.mem[0].id == 201 && c.mem[8].id == 101 && c.mem[15].id == 108);
    a.n_traffic = 0; b.n_traffic = 2; daa_step(&c,&b,&o); CK(c.n_mem == 8U && c.mem[0].id == 101 && c.mem[0].age == 0 && c.mem[0].seen == 4 && c.mem[2].id == 103 && c.mem[2].age == 2);
    /* a lost aircraft in the way is reported even when there is no room to keep it */
    daa_init(&c); a = with((daa_state_t){0,2000,100,0,-50,0}); a.traffic[0].id = 999; SEE(a); for (i = 0; i < 15; i++) { c.mem[1 + i] = c.mem[0]; c.mem[1 + i].id = 300 + (uint32_t)i; c.mem[1 + i].s = (daa_state_t){-30000 - 3000.0F*(float)i,0,3000,0,0,0}; } { daa_memory_t t0 = c.mem[0]; c.mem[0] = c.mem[15]; c.mem[15] = t0; c.n_mem = 16U; } daa_step(&c,&x,&o); CK(c.n_mem == 16U && o.status == DAA_DEGRADED); }
  T("LLR-23 two lost aircraft in the way are both flown on, and the count of sightings stops at 100");
  { daa_ctx_t c; daa_output_t o; daa_input_t a = with((daa_state_t){0,2000,100,0,-30,0}), n = base(); a.n_traffic = 2; a.traffic[1].s = (daa_state_t){900,2000,100,-10,-30,0}; daa_init(&c); SEE(a); daa_step(&c,&n,&o); CK(c.n_mem == 2U && o.status == DAA_DEGRADED); a = gone(); daa_init(&c); for (i = 1; i <= 120; i++) { daa_step(&c,&a,&o); CK(c.mem[0].seen == (i < 100 ? i : 100)); } }
  T("LLR-23 a live track in the place of a lost one takes over, whatever its number");
  { daa_input_t in = with((daa_state_t){0,2000,100,0,-50,0}); daa_ctx_t c; daa_output_t o; daa_init(&c); runs(&c,&in,3); in.traffic[0].id = 50; in.traffic[0].s.e += 700; daa_step(&c,&in,&o); CK(o.status == DAA_OK && c.n_mem == 1U); daa_init(&c); in = with((daa_state_t){0,2000,100,0,-50,0}); runs(&c,&in,3); in.traffic[0].id = 50; in.traffic[0].s.e += 800; daa_step(&c,&in,&o); CK(o.status == DAA_DEGRADED && c.n_mem == 2U);
    daa_init(&c); in = with((daa_state_t){0,2000,100,0,-50,0}); runs(&c,&in,3); in.traffic[0].id = 50; in.traffic[0].s.n += 700; daa_step(&c,&in,&o); CK(c.n_mem == 1U); daa_init(&c); in = with((daa_state_t){0,2000,100,0,-50,0}); runs(&c,&in,3); in.traffic[0].id = 50; in.traffic[0].s.u += 100; daa_step(&c,&in,&o); CK(c.n_mem == 2U); }
  T("LLR-24 a reversal needs half as much separation again, from lowest to highest three times when neither keeps clear");
  { unsigned long long r = 99; int nr = 0, ns = 0, hs = 0, cs = 0; for (i = 0; i < 12000/LESS; i++) { daa_input_t in = with((daa_state_t){R(-1500,1500),R(-300,1800),R(40,180),R(-60,60),R(-60,60),0}); daa_ctx_t c; daa_output_t o; double al[3] = {100,18.3,121.9}, now, bs = -1; int d0 = i / 3 % 36, a0 = (i / 7) % 3, d, a, bd = 0, ba = 0, bc = 999; bool sf = false, amb = false;
      for (a = 0; a < 3; a++) for (d = 0; d < 36; d++) { double q = replay(&in,0,d,al[a]); int co = (d > 18 ? 2*(36 - d) + 12 : 2*d) + (a ? 6 : 0); if (fabs(q - 1) < 2e-3) amb = true; if (q >= 1) { if (!sf || co < bc) { sf = true; bs = q; bc = co; bd = d; ba = a; } } else if (!sf) { if (fabs(q - bs) < 1e-4*q + 1e-6) amb = true; else if (q > bs) { bs = q; bd = d; ba = a; } } }
      if (amb) continue; if (i % 3) d0 = i % 3 == 1 ? 0 : i % 2 ? (bd + 9) % 36 : (bd + 27) % 36; now = replay(&in,0,d0,al[a0]); if (now >= 0.998) continue; { int df = ((bd - d0 + 53) % 36) - 17; bool rev = df >= 9 || df <= -9 || (a0 + ba == 3 && a0 != 0 && ba != 0); double need = now*(sf ? 1 : 1.2)*(!rev ? 1 : !sf && a0 + ba == 3 && a0 && ba ? 3 : 1.5); bool ch = bs > need; if (fabs(bs - need) < 4e-3*need) continue; daa_init(&c); c.active = true; c.dir = d0; c.alt_idx = a0; daa_step(&c,&in,&o); CK(o.active); CK(ch ? (o.dir == bd && near(o.alt,(float)al[ba],0.01F)) : (o.dir == d0 && near(o.alt,(float)al[a0],0.01F))); nr += rev; ns += !rev; hs += rev && !ch; cs += rev && ch; if (rev && !ch && sf) CK(now > 0.64); CK(o.recovery == (o.score < 1)); } }
    printf("  reversals %d (held %d, taken %d), other changes %d\n", nr, hs, cs, ns); CK(nr > 100/LESS && ns > 60/LESS && hs > 15/LESS && cs > 80/LESS); }
  T("LLR-25 an uncertain climb rate counts less");
  { CK(daa_shrink(3,0) == 3); CK(near(daa_shrink(3,1.5F),1.5F,1e-6F)); CK(near(daa_shrink(-4,3),-0.8F,1e-6F)); CK(near(daa_shrink(5,99),0.00115F,1e-4F));
    daa_input_t in = with((daa_state_t){0,1100,205,0,0,-4}); daa_output_t o = once(&in); CK(o.active); in.traffic[0].vu_sd = 6; o = once(&in); CK(!o.active); in.traffic[0].vu_sd = 100; o = once(&in); CK(o.status == DAA_OK); in.traffic[0].vu_sd = 101; o = once(&in); CK(o.status == DAA_DEGRADED); in.traffic[0].vu_sd = NAN; o = once(&in); CK(o.status == DAA_DEGRADED); in.traffic[0].vu_sd = -1; o = once(&in); CK(o.status == DAA_DEGRADED); }
  T("LLR-23 the place of a lost aircraft is compared in all three directions, up to the enlarged volume");
  { const struct { float e, n, u; unsigned left; } q[7] = {{700,0,0,1},{780,0,0,2},{-780,0,0,2},{0,-740,0,1},{0,780,0,2},{0,0,90,1},{0,0,-98,2}}; for (i = 0; i < 7; i++) { daa_input_t in = with((daa_state_t){1500,2500,150,0,-20,0}); daa_ctx_t c; daa_output_t o; daa_init(&c); runs(&c,&in,3); in.traffic[0].id = 50; in.traffic[0].s.e += q[i].e; in.traffic[0].s.n += q[i].n; in.traffic[0].s.u += q[i].u; daa_step(&c,&in,&o); CK(c.n_mem == q[i].left); } }
  T("LLR-26 a track that appears one second after the loss ends the hold once the lost one is out of the way; without an advisory nothing is counted");
  { daa_ctx_t c; daa_output_t o; daa_input_t in = with((daa_state_t){0,2000,100,0,-50,0}), n = base(); daa_init(&c); runs(&c,&in,3); daa_step(&c,&n,&o); CK(c.blind == 1); in = gone(); in.traffic[0].id = 60; { daa_ctx_t k = c; daa_step(&k,&in,&o); CK(k.blind == 2); } /* the lost one is still in the way */ c.n_mem = 0; daa_step(&c,&in,&o); CK(c.blind == 0);
    in = with((daa_state_t){0,2700,100,0,-20,0}); daa_init(&c); SEE(in); in.n_traffic = 0; for (i = 0; i < 5; i++) { daa_step(&c,&in,&o); CK(!o.active && o.status == DAA_DEGRADED && c.blind == 0); } }
  T("LLR-23 a lost aircraft is not taken for another one that was there before, unless both are in one place");
  { const struct { float e, n, u; int fresh; unsigned left; } q[11] = {{400,0,0,0,1},{400,0,0,1,0},{140,0,0,0,0},{160,0,0,0,1},{-160,0,0,0,1},{0,140,0,0,0},{0,-160,0,0,1},{110,110,0,0,1},{100,100,0,0,0},{0,0,29,0,0},{0,0,-32,0,1}}; for (i = 0; i < 11; i++) { daa_input_t in = with((daa_state_t){0,2000,100,0,-50,0}), n; daa_ctx_t c; daa_output_t o; in.n_traffic = 2; in.traffic[1].s = in.traffic[0].s; in.traffic[1].s.e += q[i].e; in.traffic[1].s.n += q[i].n; in.traffic[1].s.u += q[i].u; if (q[i].fresh) in.n_traffic = 1; daa_init(&c); SEE(in); n = in; n.n_traffic = 1; n.traffic[0] = in.traffic[1]; n.traffic[0].s.n -= 50; if (q[i].fresh) n.traffic[0].id = 9; daa_step(&c,&n,&o); CK(c.n_mem == 1U + q[i].left); CK((o.status == DAA_DEGRADED) == (q[i].left == 1U)); CK(o.cause == (q[i].left == 1U ? DAA_BY_LOST : 0U)); } }
  T("LLR-23 one live track stands in for one lost aircraft only, and a remembered number is not a live one");
  { daa_input_t in = with((daa_state_t){0,2000,100,0,-50,0}), n; daa_ctx_t c; daa_output_t o; in.n_traffic = 2; in.traffic[1].s = in.traffic[0].s; in.traffic[1].s.e += 300; daa_init(&c); SEE(in); n = in; n.n_traffic = 1; n.traffic[0].id = 9; n.traffic[0].s.n -= 50; daa_step(&c,&n,&o); CK(c.n_mem == 2U && c.mem[1].id == 2U && o.status == DAA_DEGRADED && o.cause == DAA_BY_LOST); n.traffic[0].s.n -= 50; n.traffic[0].id = 2; n.traffic[0].s.e = 0; daa_step(&c,&n,&o); CK(c.mem[0].id == 2U && c.n_mem == 1U && o.status == DAA_OK); } /* number 9 was seen once only */
  { daa_input_t in = with((daa_state_t){0,2000,100,0,-50,0}), n = base(); daa_ctx_t c; daa_output_t o; daa_init(&c); SEE(in); daa_step(&c,&n,&o); CK(c.n_mem == 1U && c.mem[0].age >= 1.0F); in.traffic[0].s.n -= 100; in.traffic[0].s.e = 400; in.traffic[0].id = 12; in.n_traffic = 2; in.traffic[1] = in.traffic[0]; in.traffic[1].id = 1; in.traffic[1].s.e = 0; daa_step(&c,&in,&o); CK(c.n_mem == 2U && o.status == DAA_OK && o.cause == 0U); }
  { daa_input_t in = with((daa_state_t){0,2000,100,0,-50,0}), n; daa_ctx_t c; daa_output_t o; in.n_traffic = 2; in.traffic[1].s = in.traffic[0].s; in.traffic[1].s.e = 400; daa_init(&c); SEE(in); in.n_traffic = 1; daa_step(&c,&in,&o); CK(c.n_mem == 2U); n = in; n.traffic[0].id = 2; n.traffic[0].s.e = 400; n.traffic[0].s.n = 1900; daa_step(&c,&n,&o); CK(c.n_mem == 2U && o.status == DAA_DEGRADED); } /* the second one comes back in the second the first one is lost */
  T("LLR-27 the held height follows the allowed band, or is the present height");
  { const struct { float lo, hi, u, want; } q[7] = {{18.3F,121.9F,80,18.3F},{60,121.9F,80,60},{0,10,80,10},{NAN,121.9F,80,80},{18.3F,10,80,80},{18.3F,NAN,NAN,18.3F},{NAN,NAN,30000,18.3F}}; for (i = 0; i < 7; i++) { daa_ctx_t c; daa_output_t o; daa_input_t in = base(); daa_init(&c); c.active = true; c.dir = 5; c.alt_idx = 1; c.last_alt = 18.3F; in.own.e = NAN; in.alt_min = q[i].lo; in.alt_max = q[i].hi; in.own.u = q[i].u; daa_step(&c,&in,&o); CK(o.active && o.dir == 5 && o.alt == q[i].want && o.cause == DAA_BY_OWN); } }
  T("LLR-23 a new number takes over the count of sightings, so a loss right after it is not missed; seen again under a new number ends the hold");
  { int late; for (late = 1; late <= 2; late++) { daa_input_t in = with((daa_state_t){0,2400,100,0,-50,0}), n = base(); daa_ctx_t c; daa_output_t o; int d0; daa_init(&c); for (i = 0; i < 6; i++) { daa_step(&c,&in,&o); in.traffic[0].s.n -= 50; } CK(o.active); in.traffic[0].id = 77; for (i = 0; i < late; i++) { daa_step(&c,&in,&o); in.traffic[0].s.n -= 50; CK(c.n_mem == 1U && c.mem[0].id == 77U && c.mem[0].seen == 7 + i && o.status == DAA_OK); } d0 = o.dir; for (i = 0; i < 10; i++) { daa_step(&c,&n,&o); CK(o.active && o.dir == d0 && o.status == DAA_DEGRADED && o.cause == DAA_BY_LOST && c.blind == i + 1); } } }
  { daa_input_t in = with((daa_state_t){0,1700,100,0,-20,0}), n = base(); daa_ctx_t c; daa_output_t o; daa_init(&c); for (i = 0; i < 9; i++) { daa_step(&c,&in,&o); in.traffic[0].s.n -= 20; } CK(o.active); for (i = 0; i < 3; i++) { daa_step(&c,&n,&o); in.traffic[0].s.n -= 20; } CK(c.blind == 3); in.traffic[0].id = 78; daa_step(&c,&in,&o); CK(c.blind == 0 && c.mem[0].seen == 10); c.mem[0].seen = 100; in.traffic[0].id = 79; in.traffic[0].s.n -= 20; daa_step(&c,&in,&o); CK(c.mem[0].seen == 100 && c.mem[0].id == 79U); }
  { daa_input_t in = with((daa_state_t){0,2000,100,0,-20,0}), n = base(); daa_ctx_t c; daa_output_t o; in.n_traffic = 2; in.traffic[1].s = in.traffic[0].s; in.traffic[1].s.e = 900; daa_init(&c); SEE(in); daa_step(&c,&n,&o); daa_step(&c,&n,&o); in.traffic[0].id = 81; in.traffic[1].id = 82; daa_step(&c,&in,&o); CK(c.n_mem == 2U && c.mem[0].seen == 4 && c.mem[1].seen == 4 && o.status == DAA_OK); } /* two at once */
  { daa_input_t in = with((daa_state_t){0,2000,100,0,-50,0}), n = base(); daa_ctx_t c; daa_output_t o; in.n_traffic = 2; in.traffic[1].s = in.traffic[0].s; in.traffic[1].s.e = 900; daa_init(&c); SEE(in); CK(o.active); n.n_traffic = 1; n.traffic[0] = in.traffic[1]; n.traffic[0].id = 2; for (i = 0; i < 3; i++) daa_step(&c,&n,&o); CK(c.blind == 3); n.traffic[0].id = 83; daa_step(&c,&n,&o); CK(c.blind == 4 && c.n_mem == 2U && o.status == DAA_DEGRADED); } /* another aircraft gets a new number: the hold for the lost one goes on */
  { daa_input_t in = with((daa_state_t){0,2000,100,0,-50,0}); daa_ctx_t c; daa_output_t o; daa_init(&c); SEE(in); c.mem[0].seen = 50; c.blind = 9; in.traffic[0].id = 84; daa_step(&c,&in,&o); CK(c.blind == 10 && c.mem[0].id == 84U && c.mem[0].seen == 51); } /* also when the lost one is not in the way any more */
  T("LLR-23 a known track in the same place keeps the larger count and does not end the hold");
  { daa_input_t in = with((daa_state_t){0,2000,100,0,-50,0}); daa_ctx_t c; daa_output_t o; daa_init(&c); SEE(in); c.n_mem = 2U; c.mem[1] = c.mem[0]; c.mem[1].id = 2; c.mem[0].seen = 50; c.mem[1].seen = 5; c.mem[1].age = 3; c.blind = 9; daa_step(&c,&in,&o); CK(c.n_mem == 1U && c.mem[0].seen == 51 && c.blind == 10); c.n_mem = 2U; c.mem[1] = c.mem[0]; c.mem[1].id = 2; c.mem[0].seen = 5; c.mem[1].seen = 50; daa_step(&c,&in,&o); CK(c.n_mem == 1U && c.mem[0].seen == 51); }
  T("LLR-23 a number that jumps to another aircraft does not hide the lost one; the reach grows with the time out of sight");
  { daa_input_t in = with((daa_state_t){0,2000,100,0,-50,0}), n; daa_ctx_t c; daa_output_t o; in.n_traffic = 2; in.traffic[1].s = in.traffic[0].s; in.traffic[1].s.e = 1000; daa_init(&c); SEE(in); CK(o.active); n = in; n.n_traffic = 1; n.traffic[0].s = in.traffic[1].s; n.traffic[0].id = 1; for (i = 0; i < 5; i++) { daa_step(&c,&n,&o); CK(o.active && o.status == DAA_DEGRADED && o.cause == DAA_BY_LOST && c.n_mem == 2U && c.mem[0].id == 1U && c.mem[1].id == 1U && c.mem[1].s.e == 0 && c.mem[0].seen == 4 + i); n.traffic[0].s.n -= 50; } }
  { const struct { int gone; float e, n, u; unsigned left; } q[16] = {{0,303,0,0,1},{0,0,0,304.75F,1},{0,300,0,0,1},{0,310,0,0,2},{0,-310,0,0,2},{0,0,300,0,1},{0,0,-310,0,2},{0,220,220,0,2},{0,210,210,0,1},{0,0,0,300,1},{0,0,0,-310,2},{4,460,0,0,1},{4,470,0,0,2},{4,0,0,324,1},{4,0,0,-326,2},{4,0,-470,0,2}}; for (i = 0; i < 16; i++) { daa_input_t in = with((daa_state_t){0,2600,500,0,-50,0}), n = base(); int j; daa_ctx_t c; daa_output_t o; in.alt_max = 900; in.mission_alt = 500; in.own.u = 500; n.own.u = 500; n.alt_max = 900; n.mission_alt = 500; daa_init(&c); SEE(in); for (j = 0; j < q[i].gone; j++) daa_step(&c,&n,&o); in.traffic[0].s.e += q[i].e; in.traffic[0].s.n += q[i].n - 50 * (1 + q[i].gone); in.traffic[0].s.u += q[i].u; daa_step(&c,&in,&o); CK(c.n_mem == q[i].left); } }
  T("LLR-30 each cause has its own flag, and they add up");
  { daa_ctx_t c; daa_output_t o; daa_input_t in = gone(); daa_init(&c); daa_step(&c,&in,&o); CK(o.cause == 0U); in.surv_age = 9; daa_step(&c,&in,&o); CK(o.cause == DAA_BY_SILENT); in = gone(); in.traffic[0].age = 9; daa_step(&c,&in,&o); CK(o.cause == DAA_BY_TRACK); in = gone(); in.mission_alt = 200; daa_step(&c,&in,&o); CK(o.cause == DAA_BY_HEIGHT); in = base(); in.n_traffic = 9; daa_step(&c,&in,&o); CK((o.cause & DAA_BY_MANY) != 0U && (o.cause & ~(DAA_BY_MANY | DAA_BY_LOST)) == 0U); in.surv_age = 9; in.mission_alt = 200; daa_init(&c); daa_step(&c,&in,&o); CK(o.cause == (DAA_BY_MANY | DAA_BY_SILENT | DAA_BY_HEIGHT)); }
  T("LLR-27 bad own data with a full memory");
  { daa_ctx_t c; daa_output_t o; daa_input_t in = base(); memset(&c,0,sizeof c); c.n_mem = 16; in.own.e = NAN; daa_step(&c,&in,&o); CK(o.status == DAA_FAIL && c.n_mem == 16U && c.mem[15].age == 1); }
  T("LLR-26 with the traffic lost the command is held for a minute, whatever the reason");
  { int why; for (why = 0; why < 2; why++) { daa_ctx_t c; daa_output_t o; daa_input_t in = with((daa_state_t){0,2000,100,0,-50,0}), n = base(); int d0; float a0; daa_init(&c); o = runs(&c,&in,3); d0 = o.dir; a0 = o.alt; if (why) n.surv_age = 9;
      for (i = 1; i <= 60; i++) { daa_step(&c,&n,&o); CK(o.active && o.dir == d0 && o.alt == a0); if (why) CK(o.status == DAA_DEGRADED); CK(c.blind == i); } for (i = 0; i < 4; i++) { daa_step(&c,&n,&o); CK(o.active); } daa_step(&c,&n,&o); CK(!o.active); CK(c.blind == 0); } }
  T("LLR-26 a live track ends the hold: the lost one again, or one that appeared after the loss");
  { daa_ctx_t c; daa_output_t o; daa_input_t in, n = base(); int k; for (k = 0; k < 4; k++) { in = with((daa_state_t){0,2000,100,0,-50,0}); daa_init(&c); runs(&c,&in,3); for (i = 0; i < 5; i++) daa_step(&c,&n,&o); CK(c.blind == 5); in = (k == 0 || k == 2) ? with((daa_state_t){0,1700,215,0,-50,20}) : gone(); if (k == 1) in.traffic[0].id = 60; if (k == 2) in.surv_age = 9; if (k == 3) { in.traffic[0].id = 60; in.surv_age = 9; } daa_step(&c,&in,&o); if (k == 0 || k == 2) CK(c.blind == 0); else CK(c.blind == 6); for (i = 0; i < 40; i++) daa_step(&c,&in,&o); CK(!o.active); } }
  T("LLR-26 a live track that was there before the loss does not end it, but the command may follow it");
  { daa_ctx_t c; daa_output_t o; daa_input_t in = with((daa_state_t){0,2000,100,0,-50,0}); int d0; in.n_traffic = 2; in.traffic[1].s = (daa_state_t){8000,0,100,0,25.72F,0}; daa_init(&c); o = runs(&c,&in,6); d0 = o.dir; CK(o.active); in.traffic[0] = in.traffic[1]; in.n_traffic = 1; for (i = 1; i <= 60; i++) { daa_step(&c,&in,&o); CK(o.active && c.blind == i); if (i == 1) CK(o.dir == d0); }
    in = with((daa_state_t){0,2000,100,0,-50,0}); daa_init(&c); runs(&c,&in,6); in = with((daa_state_t){0,2000,100,0,-50,0}); in.surv_age = 9; for (i = 0; i < 3; i++) { daa_step(&c,&in,&o); CK(o.status == DAA_DEGRADED && c.blind == 0); }                 /* another source still sees it */
    daa_input_t e; e = with((daa_state_t){0,1750,100,0,-20,0}); daa_step(&c,&e,&o); CK(o.score == (float)o.score && c.blind == 0); }
  T("LLR-26 with nothing live a command is held even when memory says it is not clear");
  { daa_ctx_t c; daa_output_t o; daa_input_t in = with((daa_state_t){0,900,100,0,-20,0}), n = base(); daa_init(&c); runs(&c,&in,3); CK(c.active); c.dir = 0; c.alt_idx = 0; daa_step(&c,&n,&o); CK(o.active && o.dir == 0 && o.alt == 100 && o.recovery && o.score < 0.5F); }
  T("LLR-26 a silent sensor does not stop a new advisory, and the clear count starts again after a loss");
  { daa_ctx_t c; daa_output_t o; daa_input_t in = with((daa_state_t){0,2000,100,0,-50,0}), n; in.surv_age = 9; daa_init(&c); daa_step(&c,&in,&o); daa_step(&c,&in,&o); CK(o.active && o.status == DAA_DEGRADED);
    in.surv_age = 0; n = gone(); daa_init(&c); daa_step(&c,&in,&o); daa_step(&c,&in,&o); for (i = 0; i < 4; i++) daa_step(&c,&n,&o); n.surv_age = 9; n.n_traffic = 0; daa_step(&c,&n,&o); CK(o.active); n = gone(); for (i = 0; i < 4; i++) { daa_step(&c,&n,&o); CK(o.active); } daa_step(&c,&n,&o); CK(!o.active); }
  T("LLR-28 a mission height outside the band is moved into it and reported");
  { const float al[4] = {10,130,18.3F,121.9F}; for (i = 0; i < 4; i++) { daa_input_t in = with((daa_state_t){0,1450,100,0,-20,0}); daa_output_t o; in.mission_alt = al[i]; o = once(&in); CK(o.active && o.status == (i < 2 ? DAA_DEGRADED : DAA_OK)); CK(o.alt == (i % 2 ? 121.9F : 18.3F) || o.alt == (i % 2 ? 18.3F : 121.9F)); } daa_input_t in = base(); daa_output_t o; in.mission_alt = 130; in.n_traffic = 1; in.traffic[0].s = (daa_state_t){0,0,221.9F,0,25.72F,0}; o = once(&in); CK(near(o.score,(100*100)/(95.25F*95.25F),0.01F)); }
  T("LLR-29 traffic that may turn: a command must also keep clear of a standard turn, the start of an advisory looks at the straight path only");
  { daa_input_t in = with((daa_state_t){900,-1200,100,0,75,0}); daa_output_t o = once(&in); CK(!o.active && near(o.score,(float)replay1(&in,0,0,100),0.003F)); CK(replay(&in,0,0,100) < 0.6); { daa_ctx_t c; daa_init(&c); c.active = true; daa_step(&c,&in,&o); CK(o.active && near(o.score,(float)replay(&in,0,o.dir,o.alt),0.003F)); CK(o.dir != 0 || o.recovery || o.alt != 100); } }
  printf("checks passed %d, failed %d\n", n_ok, n_bad); return n_bad != 0;
}
