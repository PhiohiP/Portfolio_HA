/* CBMC harnesses. Every nondet value is any bit pattern unless assumed. */
#include "../src/daa.c"
float nf(void); int32_t ni(void); uint32_t nu(void); bool nb(void); daa_state_t ns(void); daa_input_t nin(void); daa_ctx_t nctx(void);
#define IN(x, lo, hi) ((x) >= (lo) && (x) <= (hi))
#define A(c) __CPROVER_assume(c)
#define P(c, m) __CPROVER_assert(c, m)
static bool ctx_ok(const daa_ctx_t *c) { return c->dir >= 0 && c->dir < 36 && c->alt_idx >= 0 && c->alt_idx < 3 && c->clear_count >= 0 && c->clear_count < DAA_CLEAR_CYCLES && c->blind >= 0 && c->blind <= DAA_BLIND + 1 && c->bad_own >= 0 && c->bad_own <= DAA_FAIL_HOLD && c->n_mem <= 16U; }
/* P1: range check admits no NaN and no infinity */
void p_range(void) { float x = nf(), lo = nf(), hi = nf(); A(lo >= -1e30F && hi <= 1e30F); if (daa_in_range(x, lo, hi)) P(x == x && x >= -1e30F && x <= 1e30F, "accepted value is a finite number"); }
/* P2: turn arithmetic for every pair of headings */
void p_turn(void) { int32_t a = ni(), b = ni(), k; A(a >= 0 && a < 36 && b >= 0 && b < 36); int32_t d = daa_dir_diff(a, b); P(d >= -17 && d <= 18, "shortest turn"); int32_t c = a; for (k = 0; k < 18; k++) { c = daa_turn_step(c, b); P(c >= 0 && c < 36, "heading stays on the grid"); } P(c == b, "any heading is reached in 18 steps"); }
/* P3: height step never passes the target and never moves away */
void p_alt(void) { float a = nf(), t = nf(); A(a >= -10000 && a <= 30000 && t >= DAA_ALT_MIN && t <= DAA_ALT_MAX); float r = daa_alt_step(a, t); P(r == r, "a number"); if (a <= t) P(r >= a && r <= t, "climbs toward target"); else P(r <= a && r >= t, "descends toward target"); }
/* P4: separation measure is a number in 0..100 */
void p_sep(void) { float e = nf(), n = nf(), u = nf(); A(daa_in_range(e, -3e5F, 3e5F) && daa_in_range(n, -3e5F, 3e5F) && daa_in_range(u, -3e4F, 3e4F)); float s = daa_sep(e, n, u); P(s >= 0 && s <= 100, "0..100"); }
/* P5: conflict prediction has no undefined arithmetic for any relative state
 * two valid aircraft can have */
void p_conf(void) { daa_state_t r = ns(); A(daa_in_range(r.e, -3e5F, 3e5F) && daa_in_range(r.n, -3e5F, 3e5F) && daa_in_range(r.u, -3e4F, 3e4F) && daa_in_range(r.ve, -700, 700) && daa_in_range(r.vn, -700, 700) && daa_in_range(r.vu, -200, 200)); (void)daa_conflict(&r, DAA_WC_D, DAA_WC_H, nb() ? 25.0F : 60.0F); }
/* P5b: the nearest heading is on the grid for any input bits */
void p_near(void) { float v; int32_t d = daa_nearest_dir(nf(), nf(), &v); P(d >= 0 && d < 36, "on the grid"); }
/* P6a: flying lost aircraft on from memory stays inside its arrays, never
 * leaves more than sixteen aircraft, and reports a lost aircraft exactly when
 * one of those it looks at is in the way, for any memory bits. (It looks at
 * those not among the live ones, which P6b looks at, seen three times and lost for 25 s at most.) */
#ifdef PLACES
/* P6b: the look-up among the live ones, for any memory and any answer of
 * same_place: a number that is live and within reach is found, a track with another number is
 * used only when same_place allows it, and only once. */
void p_among(void) { daa_ctx_t c; daa_memory_t m, l[16]; uint32_t n = nu(), i, used = nu(), was; news_t w = { false, false }; bool one = false, may = false, back = false, kept = false; A(n <= 8U && m.seen >= 1 && m.seen <= 100 && m.id < 16U); for (i = 0U; i < 16U; i++) { l[i].s.e = (float)i; place_[i] = nb(); reach_[i] = nb(); old_[i] = nb(); A(l[i].id < 16U); } was = used; for (i = 0U; i < n; i++) { one = one || (l[i].id == m.id && reach_[i]); may = may || (((was >> i) & 1U) == 0U && place_[i]); }
  bool r = among_live(&c, &m, l, n, &used, &w); for (i = 0U; i < n; i++) { bool in = (((used & ~was) >> i) & 1U) != 0U; kept = kept || (in && l[i].seen >= (m.seen < 100 ? m.seen + 1 : m.seen)); back = back || (m.age > 1.0F && ((l[i].id == m.id && reach_[i]) || (in && !old_[l[i].id]))); }
  if (one) P(r, "a number within reach is found"); if (r && !one) P(may && used != was, "another number, or one out of reach, only where allowed, and each only once"); if (r && !one) P(kept, "the one that stands in has at least the count of the lost one"); if (!r) P(used == was, "nothing used up"); P(w.back == back, "seen again exactly when its number is within reach or a number not known before stands in"); }
#endif
#ifdef PLACE1
/* P6c: a number that was there before is taken for the lost aircraft
 * only inside the near collision volume. */
void p_place(void) { daa_ctx_t c = nctx(); daa_memory_t m, l; uint32_t k; bool old = false; A(c.n_mem <= 16U); for (k = 0U; k < c.n_mem; k++) old = old || c.mem[k].id == l.id; bool r = same_place(&c, &m, &l); P(asked_ == old, "the close test is used exactly for a number that was there before"); if (old) P(r == close_, "and decides alone"); }
#endif
#ifdef COASTP
void p_coast(void) { daa_ctx_t c = nctx(); daa_input_t in = nin(); daa_memory_t m[16]; picture_t p; uint32_t n = nu(); A(ctx_ok(&c) && n <= 8U); p.n = n; news_t r = coast_real(&c, &in, m, &n, &p); P(n <= 16U && p.n <= n, "at most sixteen"); P(r.lost == conf_, "reported exactly when in the way"); }
#endif
/* P9: an advisory starts exactly on two threat cycles of the last three */
void p_start(void) { daa_ctx_t c = nctx(); uint32_t h = c.history; bool t = nb(); int n = (t ? 1 : 0) + (int)(h & 1U) + (int)((h >> 1) & 1U); bool r = threat_confirmed(&c, t); P(r == (n >= 2), "two of the last three"); P((c.history & 7U) == (((h << 1) | (t ? 1U : 0U)) & 7U), "history kept"); }
#ifdef CYCLE
/* The failure conditions, written from requirements LLR-15 to LLR-19 and LLR-23
 * and not from the code. IN is
 * false for a value that is not a number. */
static bool good(const daa_state_t *s) { return IN(s->e, -1e5F, 1e5F) && IN(s->n, -1e5F, 1e5F) && IN(s->u, -500, 20000) && IN(s->ve, -350, 350) && IN(s->vn, -350, 350) && IN(s->vu, -100, 100); }
/* P6: one full cycle, for any input bits at all, any memory of lost aircraft
 * and any score values. The heading search is replaced by any heading on the
 * grid (P5b) with any speed; the speed is recorded because two failure
 * conditions are stated on it. The memory step and the search are replaced by any
 * result that P6a and P7 allow, and the store into the picture by a check that
 * there is room. */
void p_step(void) { daa_ctx_t c = nctx(), was; daa_input_t in = nin(); daa_output_t o; bool sensor, bad = false; uint32_t i; A(ctx_ok(&c)); was = c; 
  daa_step(&c, &in, &o); float s1 = spd[0], s2 = spd[1]; P(nspd == 2, "two speeds");
  bool own = good(&in.own) && IN(s1, 5, 60) && IN(s2, 5, 60) && IN(in.wind_e, -40, 40) && IN(in.wind_n, -40, 40) && IN(in.alt_min, -500, 20000) && IN(in.alt_max, in.alt_min, 20000) && IN(in.mission_alt, -500, 20000);
  bool band = IN(in.alt_min, -500, 20000) && IN(in.alt_max, in.alt_min, 20000);
  sensor = IN(in.surv_age, 0, 3); bool none = true;
  for (i = 0; i < 8; i++) if (i < in.n_traffic) { if (good(&in.traffic[i].s) && IN(in.traffic[i].vu_sd, 0, 100) && IN(in.traffic[i].age, 0, 5)) none = false; else bad = true; }
  bool cause = !sensor || in.n_traffic > 8U || bad || !IN(in.mission_alt, in.alt_min, in.alt_max);
  P((o.status == DAA_FAIL) == !own, "FAIL exactly when ownship or mission data are unusable");
  if (own && (cause || lost_)) P(o.status == DAA_DEGRADED, "every degraded cause and every lost aircraft in the way is reported");
  if (own && !cause && !lost_) P(o.status == DAA_OK, "no false degraded report");
  P(ctx_ok(&c), "context stays valid"); if (o.active) P(o.dir >= 0 && o.dir < 36, "heading on the grid");
  if (own && o.active) P(IN(o.alt, in.alt_min, in.alt_max) && c.last_alt == o.alt, "height command inside the allowed band, and remembered");
  if (o.active && band) P(IN(o.alt, in.alt_min, in.alt_max), "inside the band also with bad own data"); if (o.active && !band) P(IN(in.own.u, -500, 20000) ? o.alt == in.own.u : (o.alt == was.last_alt || was.last_alt != was.last_alt), "without a band the present height, or else the last one");
  uint32_t why = (!own) ? DAA_BY_OWN : ((!sensor ? DAA_BY_SILENT : 0U) + (lost_ ? DAA_BY_LOST : 0U) + (bad ? DAA_BY_TRACK : 0U) + (in.n_traffic > 8U ? DAA_BY_MANY : 0U) + (IN(in.mission_alt, in.alt_min, in.alt_max) ? 0U : DAA_BY_HEIGHT)); P(o.cause == why, "the flags say exactly why"); P((o.cause == 0U) == (o.status == DAA_OK), "a cause exactly when not OK");
  if (own) P(o.recovery == (o.active && o.score < 1.0F), "recovery exactly when the command does not keep clear");
  if (!own && was.active && was.bad_own < DAA_FAIL_HOLD) P(o.active && o.recovery && c.active && o.dir == was.dir, "the last command is held through short bad own data");
  if (!own && (!was.active || was.bad_own == DAA_FAIL_HOLD)) P(!o.active, "and no longer, and none is made up"); if (!own && was.bad_own == DAA_FAIL_HOLD) P(!c.active && c.n_mem == 0U, "then all is cleared");
  if (own && none && (!sensor || lost_) && was.active && was.blind < DAA_BLIND) P(o.active && o.dir == was.dir && c.alt_idx == was.alt_idx, "command held while nothing is live"); }
#endif
#ifdef TABLE
/* P7: the search is optimal for any table of scores (score_candidate is
 * replaced by a look-up, see run.py). The code only compares scores with each
 * other and with 1. There are 108 of them and the table has 128 levels below 1,
 * so every possible order, with ties, is in it. One run for each of the 36
 * mission headings. */
uint8_t nk(void);
static int32_t cost(int32_t m, int32_t i, int32_t j) { int32_t r = (i - m + 36) % 36; return (r <= 18 ? 2 * r : 2 * (36 - r) + DAA_LEFT) + (j ? 6 : 0); }
static void table(picture_t *p) { p->alts[0] = 1; p->alts[1] = 0; p->alts[2] = 2; int32_t i, j; for (j = 0; j < 3; j++) for (i = 0; i < 36; i++) { uint8_t k = nk(); tab[j][i] = (float)k / 128.0F; } }
void p_search(void) { picture_t p; int32_t m = ni(), i = ni(), j = ni(); A(m == MDIR && i >= 0 && i < 36 && j >= 0 && j < 3); table(&p); choice_t c = search(&p, m);
  P(c.score == tab[c.alt_idx][c.dir], "the score belongs to the choice"); P(c.safe == (c.score >= 1), "safe means a measure of 1 or more");
  if (tab[j][i] >= 1) P(c.safe && cost(m, c.dir, c.alt_idx) <= cost(m, i, j), "no safe candidate is cheaper"); if (!c.safe) P(tab[j][i] <= c.score, "no candidate has more separation"); }
/* P8: a command that still keeps clear is never changed */
void p_hold(void) { picture_t p; daa_ctx_t c = nctx(), was; daa_output_t o; int32_t m = ni(); A(m >= 0 && m < 36 && ctx_ok(&c) && c.active); was = c; table(&p); A(tab[c.alt_idx][c.dir] >= 1); advise(&c, &p, m, nu(), &o); P(!c.active || (c.dir == was.dir && c.alt_idx == was.alt_idx), "held"); }
/* P10: the end rule: five cycles in a row with 1.2 times the room, not before
 * and not later, unless the traffic is lost */
void p_end(void) { picture_t p; daa_ctx_t c = nctx(), was; daa_output_t o; int32_t m = ni(); A(m >= 0 && m < 36 && ctx_ok(&c)); c.active = true; was = c; table(&p); bool clear = tab[0][m] >= 1.2F, hold = was.blind > 0 && was.blind <= DAA_BLIND; advise(&c, &p, m, 1U, &o);
  P(c.active == !(!hold && clear && was.clear_count == DAA_CLEAR_CYCLES - 1), "ends exactly then"); if (c.active) P(c.clear_count == ((clear && !hold) ? was.clear_count + 1 : 0), "count"); }
#endif
