/* Simpang Mentawai - detect-and-avoid core. See docs/DESIGN.md.
 * Tags such as [LLR-03] trace to docs/REQUIREMENTS.md and are checked by
 * tools/trace.py. */
#include "daa.h"

#define W_EPS 0.001F     /* m/s: slower than this counts as level */
#define A_EPS 0.0001F    /* m2/s2: slower than this counts as not closing */

/* Heading i is 10*i degrees clockwise from north. */
static const float DIR_E[DAA_N_DIR] = {
    0.0F, 0.173648178F, 0.342020143F, 0.5F, 0.64278761F, 0.766044443F,
    0.866025404F, 0.939692621F, 0.984807753F, 1.0F, 0.984807753F, 0.939692621F,
    0.866025404F, 0.766044443F, 0.64278761F, 0.5F, 0.342020143F, 0.173648178F,
    0.0F, -0.173648178F, -0.342020143F, -0.5F, -0.64278761F, -0.766044443F,
    -0.866025404F, -0.939692621F, -0.984807753F, -1.0F, -0.984807753F, -0.939692621F,
    -0.866025404F, -0.766044443F, -0.64278761F, -0.5F, -0.342020143F, -0.173648178F
};
static const float DIR_N[DAA_N_DIR] = {
    1.0F, 0.984807753F, 0.939692621F, 0.866025404F, 0.766044443F, 0.64278761F,
    0.5F, 0.342020143F, 0.173648178F, 0.0F, -0.173648178F, -0.342020143F,
    -0.5F, -0.64278761F, -0.766044443F, -0.866025404F, -0.939692621F, -0.984807753F,
    -1.0F, -0.984807753F, -0.939692621F, -0.866025404F, -0.766044443F, -0.64278761F,
    -0.5F, -0.342020143F, -0.173648178F, 0.0F, 0.173648178F, 0.342020143F,
    0.5F, 0.64278761F, 0.766044443F, 0.866025404F, 0.939692621F, 0.984807753F
};

/* [LLR-01] A not-a-number fails both comparisons, so it is rejected. */
bool daa_in_range(float x, float lo, float hi)
{
    return (x >= lo) && (x <= hi);
}

/* [LLR-02] */
bool daa_state_ok(const daa_state_t *s)
{
    return daa_in_range(s->e, -DAA_POS_MAX, DAA_POS_MAX)
        && daa_in_range(s->n, -DAA_POS_MAX, DAA_POS_MAX)
        && daa_in_range(s->u, DAA_ALT_MIN, DAA_ALT_MAX)
        && daa_in_range(s->ve, -DAA_VEL_MAX, DAA_VEL_MAX)
        && daa_in_range(s->vn, -DAA_VEL_MAX, DAA_VEL_MAX)
        && daa_in_range(s->vu, -DAA_VZ_MAX, DAA_VZ_MAX);
}

static float f_abs(float x) { return (x < 0.0F) ? -x : x; }
static float f_min(float a, float b) { return (a < b) ? a : b; }
static float f_max(float a, float b) { return (a > b) ? a : b; }

/* [LLR-03] Is there a time in [0, t_max] at which the relative position is
 * inside the cylinder (radius d, half height h)? No square root is needed:
 * clip the time window to the vertical overlap, then test the closest
 * horizontal point inside that window. */
bool daa_conflict(const daa_state_t *rel, float d, float h, float t_max)
{
    float lo = 0.0F;
    float hi = t_max;
    bool  overlap;
    bool  hit = false;

    if (f_abs(rel->vu) < W_EPS) {
        overlap = f_abs(rel->u) < h;
    } else {
        const float ta = (-h - rel->u) / rel->vu;
        const float tb = (h - rel->u) / rel->vu;
        lo = f_max(lo, f_min(ta, tb));
        hi = f_min(hi, f_max(ta, tb));
        overlap = lo < hi;
    }
    if (overlap) {
        const float a = (rel->ve * rel->ve) + (rel->vn * rel->vn);
        float t = lo;
        float de;
        float dn;
        if (a > A_EPS) {
            t = -((rel->e * rel->ve) + (rel->n * rel->vn)) / a;
            t = f_min(f_max(t, lo), hi);
        }
        de = rel->e + (rel->ve * t);
        dn = rel->n + (rel->vn * t);
        hit = ((de * de) + (dn * dn)) < (d * d);
    }
    return hit;
}

/* [LLR-04] Grid heading closest to a velocity, and the speed along it. The
 * speed is low by at most 1 - cos(5 deg) = 0.4 %. */
int32_t daa_nearest_dir(float ve, float vn, float *speed)
{
    int32_t best = 0;
    float   best_dot = (ve * DIR_E[0]) + (vn * DIR_N[0]);
    int32_t i;
    for (i = 1; i < DAA_N_DIR; i++) {
        const float dot = (ve * DIR_E[i]) + (vn * DIR_N[i]);
        if (dot > best_dot) {
            best_dot = dot;
            best = i;
        }
    }
    *speed = best_dot;
    return best;
}

/* [LLR-05] Signed shortest turn from a to b in grid steps, -17..18. */
int32_t daa_dir_diff(int32_t a, int32_t b)
{
    int32_t d = b - a;
    if (d > (DAA_N_DIR / 2)) {
        d -= DAA_N_DIR;
    } else if (d <= -(DAA_N_DIR / 2)) {
        d += DAA_N_DIR;
    } else {
        /* already the shortest way */
    }
    return d;
}

/* [LLR-06] One grid step of turn toward the target. */
int32_t daa_turn_step(int32_t dir, int32_t target)
{
    const int32_t d = daa_dir_diff(dir, target);
    int32_t r = dir;
    if (d > 0) {
        r = (dir == (DAA_N_DIR - 1)) ? 0 : (dir + 1);
    } else if (d < 0) {
        r = (dir == 0) ? (DAA_N_DIR - 1) : (dir - 1);
    } else {
        /* on target */
    }
    return r;
}

/* [LLR-07] One second of climb or descent toward the target. */
float daa_alt_step(float alt, float target)
{
    float r;
    if (alt < target) {
        r = f_min(alt + DAA_VS, target);
    } else {
        r = f_max(alt - DAA_VS, target);
    }
    return r;
}

/* [LLR-08] Separation measure: below 1 exactly when the offset is inside the
 * buffered well-clear cylinder. Squared, so no square root. */
float daa_sep(float de, float dn, float du)
{
    const float d = DAA_WC_D * DAA_BUF_D;
    const float h = DAA_WC_H * DAA_BUF_H;
    const float sh = ((de * de) + (dn * dn)) / (d * d);
    const float sv = (du * du) / (h * h);
    return f_min(f_max(sh, sv), DAA_SCORE_MAX);
}

typedef struct {
    int32_t     dir;
    float       speed;                /* through the air */
    float       wind_e;
    float       wind_n;
    float       alt;
    float       alts[DAA_N_ALT];      /* candidate heights: mission, low, high */
    uint32_t    n;
    daa_state_t t[DAA_MAX_MEM];       /* position relative to ownship now;
                                         height is absolute */
} picture_t;

typedef enum { STRAIGHT = 0, MAY_TURN = 1 } traffic_t;

/* [LLR-09] Fly one candidate (heading, height) for `horizon` seconds with the
 * wind and return the smallest separation measure against any traffic.
 * [LLR-29] With MAY_TURN every aircraft flies three paths and the worst counts.
 * After k seconds a turning aircraft has moved by its velocity rotated and
 * scaled: along * v to the front and side * v to the side. The two sums are the
 * same for every aircraft. */
static float score_candidate(const picture_t *p, int32_t dir, float alt,
                             int32_t horizon, traffic_t traffic)
{
    float   worst = DAA_SCORE_MAX;
    float   e = 0.0F;
    float   n = 0.0F;
    float   u = p->alt;
    float   c = 1.0F;                 /* direction of the turning aircraft */
    float   s = 0.0F;
    float   along = 0.0F;
    float   side = 0.0F;
    int32_t cur = p->dir;
    int32_t k;
    for (k = 1; k <= horizon; k++) {
        const float t = (float)k;
        uint32_t i;
        cur = daa_turn_step(cur, dir);
        u = daa_alt_step(u, alt);
        e += (p->speed * DIR_E[cur]) + p->wind_e;
        n += (p->speed * DIR_N[cur]) + p->wind_n;
        if (k <= DAA_TURN_T) {
            const float c1 = (c * DAA_TURN_C) - (s * DAA_TURN_S);
            s = (s * DAA_TURN_C) + (c * DAA_TURN_S);
            c = c1;
        }
        along += c;
        side += s;
        for (i = 0U; i < p->n; i++) {
            const daa_state_t *q = &p->t[i];
            const float du = (q->u + (q->vu * t)) - u;
            worst = f_min(worst, daa_sep((q->e + (q->ve * t)) - e,
                                         (q->n + (q->vn * t)) - n, du));
            if (traffic == MAY_TURN) {
                const float ae = (q->e + (q->ve * along)) - e;
                const float an = (q->n + (q->vn * along)) - n;
                const float be = q->vn * side;
                const float bn = q->ve * side;
                worst = f_min(worst, daa_sep(ae + be, an - bn, du));
                worst = f_min(worst, daa_sep(ae - be, an + bn, du));
            }
        }
    }
    return worst;
}

typedef struct {
    int32_t dir;
    int32_t alt_idx;
    float   score;
    bool    safe;
} choice_t;

/* [LLR-10] Among candidates that keep the buffered volume clear, take the
 * smallest departure from the mission. If there is none, take the one with
 * the largest predicted separation. Ties go to the first one searched. */
static choice_t search(const picture_t *p, int32_t mdir)
{
    choice_t best = { 0, 0, -1.0F, false };
    int32_t  best_cost = 0;
    int32_t  i;
    int32_t  j;
    for (j = 0; j < DAA_N_ALT; j++) {
        for (i = 0; i < DAA_N_DIR; i++) {
            const float   s = score_candidate(p, i, p->alts[j],
                                                    DAA_HORIZON, MAY_TURN);
            const bool    safe = s >= 1.0F;
            const int32_t diff = daa_dir_diff(mdir, i);
            const int32_t cost = ((diff < 0) ? (DAA_LEFT - (2 * diff))
                                             : (2 * diff))
                               + ((j == 0) ? 0 : 6);
            bool take;
            if (safe) {
                take = (!best.safe) || (cost < best_cost);
            } else {
                take = (!best.safe) && (s > best.score);
            }
            if (take) {
                best.dir = i;
                best.alt_idx = j;
                best.score = s;
                best.safe = safe;
                best_cost = cost;
            }
        }
    }
    return best;
}

static void stand_down(daa_ctx_t *ctx)
{
    ctx->active = false;
    ctx->dir = 0;
    ctx->alt_idx = 0;
    ctx->clear_count = 0;
    ctx->history = 0U;
    ctx->blind = 0;
}

/* [LLR-11] */
void daa_init(daa_ctx_t *ctx)
{
    stand_down(ctx);
    ctx->bad_own = 0;
    ctx->last_alt = 0.0F;
    ctx->n_mem = 0U;
}

/* A change between the lowest and the highest height. */
static bool swings(int32_t alt_idx, const choice_t *c)
{
    return (alt_idx + c->alt_idx) == 3;
}

/* [LLR-24] A reversal is a turn command moved by 90 degrees or more, or such a
 * change of height. */
static bool reverses(int32_t dir, int32_t alt_idx, const choice_t *c)
{
    const int32_t d = daa_dir_diff(dir, c->dir);
    return (d >= (DAA_N_DIR / 4)) || (d <= -(DAA_N_DIR / 4))
        || swings(alt_idx, c);
}

/* [LLR-20] Has the mission path been a threat in enough recent cycles? */
static bool threat_confirmed(daa_ctx_t *ctx, bool threat)
{
    uint32_t count = 0U;
    uint32_t i;
    ctx->history = (ctx->history << 1U) | (threat ? 1U : 0U);
    for (i = 0U; i < (uint32_t)DAA_START_N; i++) {
        count += (ctx->history >> i) & 1U;
    }
    return count >= (uint32_t)DAA_START_M;
}

/* [LLR-12] Decide whether an advisory starts, continues, changes or ends. */
static void advise(daa_ctx_t *ctx, const picture_t *p, int32_t mdir,
                   uint32_t live, daa_output_t *out)
{
    const float mission = score_candidate(p, mdir, p->alts[0], DAA_HORIZON,
                                          STRAIGHT);

    /* [LLR-26] Traffic lost: do not end the advisory, and with nothing live to
     * go by do not change it either. */
    const bool hold = ctx->active && (ctx->blind > 0)
                   && (ctx->blind <= DAA_BLIND);
    const bool frozen = hold && (live == 0U);

    if (hold) {
        ctx->clear_count = 0;
    } else if (ctx->active) {
        if (mission >= DAA_CLEAR_GAIN) {
            ctx->clear_count++;
        } else {
            ctx->clear_count = 0;
        }
        if (ctx->clear_count >= DAA_CLEAR_CYCLES) {
            stand_down(ctx);
        }
    } else if (threat_confirmed(ctx, score_candidate(p, mdir, p->alts[0],
                                     DAA_START_T, STRAIGHT) < DAA_START_LEVEL)) {
        ctx->active = true;             /* clear_count is already zero */
        ctx->dir = -1;
    } else {
        /* nothing to avoid */
    }

    if (ctx->active) {
        float now = -1.0F;
        float need = -2.0F;             /* a first command always wins */
        if (ctx->dir >= 0) {
            now = score_candidate(p, ctx->dir, p->alts[ctx->alt_idx],
                                  DAA_HORIZON, MAY_TURN);
        }
        if ((now < 1.0F) && (!frozen)) {
            const choice_t c = search(p, mdir);
            if (ctx->dir >= 0) {
                /* A reversal to a safe command waits only while the present
                 * one still keeps the true well-clear volume: 1 / 1.5 = 0.67
                 * against 1 / (1.25 * 1.25) = 0.64. */
                need = c.safe ? now : (now * DAA_KEEP_GAIN);
                if (reverses(ctx->dir, ctx->alt_idx, &c)) {
                    need = need * (((!c.safe) && swings(ctx->alt_idx, &c))
                                       ? DAA_SWING_GAIN : DAA_FLIP_GAIN);
                }
            }
            if (c.score > need) {
                ctx->dir = c.dir;
                ctx->alt_idx = c.alt_idx;
                now = c.score;
            }
        }
        out->active = true;
        out->recovery = now < 1.0F;
        out->dir = ctx->dir;
        out->alt = p->alts[ctx->alt_idx];
        ctx->last_alt = out->alt;
        out->score = now;
    } else {
        out->score = mission;
    }
}

/* [LLR-13] */
static daa_alert_t classify(const daa_state_t *rel)
{
    daa_alert_t a = DAA_NONE;
    if (daa_conflict(rel, DAA_WC_D, DAA_WC_H, DAA_T_WARNING)) {
        a = DAA_WARNING;
    } else if (daa_conflict(rel, DAA_WC_D, DAA_WC_H, DAA_T_CAUTION)) {
        a = DAA_CAUTION;
    } else {
        /* no alert */
    }
    return a;
}

/* [LLR-25] Shrink an uncertain climb rate toward level flight: the best linear
 * estimate when climb rates of low traffic have deviation DAA_VU_PRIOR. */
float daa_shrink(float vu, float sd)
{
    const float p = DAA_VU_PRIOR * DAA_VU_PRIOR;
    return vu * (p / (p + (sd * sd)));
}

static void to_picture(picture_t *p, const daa_state_t *s, const daa_state_t *own)
{
    daa_state_t *q = &p->t[p->n];
    *q = *s;
    q->e -= own->e;
    q->n -= own->n;
    p->n++;
}

/* Relative state for an ownship moving at (ve, vn) without climbing. */
static daa_state_t relative(const daa_state_t *s, const daa_state_t *own,
                            float ve, float vn, float vu)
{
    daa_state_t r = *s;
    r.e -= own->e;
    r.n -= own->n;
    r.u -= own->u;
    r.ve -= ve;
    r.vn -= vn;
    r.vu -= vu;
    return r;
}

/* One second further, straight on. */
static void predict(daa_memory_t *m)
{
    m->s.e += m->s.ve;
    m->s.n += m->s.vn;
    m->s.u += m->s.vu;
    m->age += 1.0F;
}

typedef struct {
    bool lost;                        /* an aircraft in the way is gone */
    bool back;                        /* a lost aircraft was seen again */
} news_t;

/* Was this number there before, live or remembered? */
static bool is_known(const daa_ctx_t *ctx, uint32_t id)
{
    bool     found = false;
    uint32_t k;
    for (k = 0U; k < ctx->n_mem; k++) {
        found = found || (ctx->mem[k].id == id);
    }
    return found;
}

/* Inside the near collision volume of each other. */
static bool one_place(float de, float dn, float du)
{
    return (((de * de) + (dn * dn)) < (DAA_SAME_D * DAA_SAME_D))
        && ((du * du) < (DAA_SAME_H * DAA_SAME_H));
}

/* Can a live track with another number be the remembered aircraft? A track that
 * is new this cycle: when it is anywhere near the expected place (the tracker
 * gave a new number). A track that was there before is another aircraft, unless
 * the two are practically in one place (two sensors saw the same one). */
static bool same_place(const daa_ctx_t *ctx, const daa_memory_t *m,
                       const daa_memory_t *l)
{
    const float de = l->s.e - m->s.e;
    const float dn = l->s.n - m->s.n;
    const float du = l->s.u - m->s.u;
    bool near;
    if (is_known(ctx, l->id)) {
        near = one_place(de, dn, du);
    } else {
        near = daa_sep(de, dn, du) < 1.0F;
    }
    return near;
}

/* Can the remembered aircraft be where this live track is? A tracker can move a
 * number to another aircraft. The reach grows with the time out of sight. */
static bool in_reach(const daa_memory_t *m, const daa_memory_t *l)
{
    const float de = l->s.e - m->s.e;
    const float dn = l->s.n - m->s.n;
    const float du = l->s.u - m->s.u;
    const float d = DAA_REACH_D + (DAA_REACH_V * (m->age - 1.0F));
    const float h = DAA_REACH_H + (DAA_REACH_W * (m->age - 1.0F));
    return (((de * de) + (dn * dn)) < (d * d)) && ((du * du) < (h * h));
}

/* Is a remembered aircraft among the live ones? Either by its number, if it can
 * have got there, or because a live track stands in for it. One track stands in for one aircraft
 * only. A live track with its number takes over its count. */
static bool among_live(const daa_ctx_t *ctx, const daa_memory_t *m,
                       daa_memory_t *mem, uint32_t live, uint32_t *taken,
                       news_t *news)
{
    bool     known = false;
    uint32_t k;
    for (k = 0U; k < live; k++) {
        if ((mem[k].id == m->id) && in_reach(m, &mem[k])) {
            known = true;
            news->back = news->back || (m->age > 1.0F);
            mem[k].seen = (m->seen < 100) ? (m->seen + 1) : m->seen;
        } else if ((!known) && (((*taken >> k) & 1U) == 0U)
                   && same_place(ctx, m, &mem[k])) {
            /* It takes over the count of sightings, so that it is remembered
             * even when it is lost again at once. A number not known before is
             * the lost aircraft itself, seen again. */
            const int32_t seen = (m->seen < 100) ? (m->seen + 1) : m->seen;
            known = true;
            *taken |= (uint32_t)1U << k;
            if (mem[k].seen < seen) {
                mem[k].seen = seen;
            }
            news->back = news->back
                || ((m->age > 1.0F) && (!is_known(ctx, mem[k].id)));
        } else {
            /* another aircraft */
        }
    }
    return known;
}

/* [LLR-23] Fly lost aircraft on from memory. One that was seen for long enough
 * and is still in the way, of the mission or of the present path, stays in the
 * picture and is reported. */
static news_t coast(const daa_ctx_t *ctx, const daa_input_t *in,
                    daa_memory_t *mem, uint32_t *n_mem, picture_t *p)
{
    const uint32_t live = *n_mem;
    news_t   news = { false, false };
    uint32_t taken = 0U;
    uint32_t i;
    for (i = 0U; i < ctx->n_mem; i++) {
        daa_memory_t m = ctx->mem[i];
        predict(&m);
        if ((!among_live(ctx, &m, mem, live, &taken, &news)) && (m.age <= DAA_COAST)
            && (m.seen >= DAA_SEEN)) {
            const daa_state_t a = relative(&m.s, &in->own,
                                           in->mission_ve + in->wind_e,
                                           in->mission_vn + in->wind_n, 0.0F);
            const daa_state_t b = relative(&m.s, &in->own, in->own.ve,
                                           in->own.vn, in->own.vu);
            const bool in_way =
                daa_conflict(&a, DAA_WC_D * DAA_BUF_D * DAA_CLEAR_GAIN,
                             DAA_WC_H * DAA_BUF_H * DAA_CLEAR_GAIN,
                             (float)DAA_HORIZON)
                || daa_conflict(&b, DAA_WC_D * DAA_BUF_D, DAA_WC_H * DAA_BUF_H,
                                (float)DAA_HORIZON);
            news.lost = news.lost || in_way; /* reported even without room */
            if (*n_mem < (uint32_t)DAA_MAX_MEM) {
                mem[*n_mem] = m;
                (*n_mem)++;
                if (in_way) {
                    to_picture(p, &m.s, &in->own);
                }
            }
        }
    }
    return news;
}

/* [LLR-26] Count the cycles since the traffic behind an advisory was lost.
 * The count ends when a lost aircraft is seen again, or a live track is there
 * that appeared after the loss. */
static void count_blind(daa_ctx_t *ctx, uint32_t live, bool gone, bool back)
{
    bool     again = back;
    uint32_t i;
    for (i = 0U; i < live; i++) {
        again = again || (ctx->mem[i].seen <= ctx->blind);
    }
    if (gone || ((ctx->blind > 0) && (!again))) {
        if (ctx->active && (ctx->blind <= DAA_BLIND)) {
            ctx->blind++;
        }
    } else {
        ctx->blind = 0;
    }
}

/* The allowed heights are usable. */
static bool band_ok(const daa_input_t *in)
{
    return daa_in_range(in->alt_min, DAA_ALT_MIN, DAA_ALT_MAX)
        && daa_in_range(in->alt_max, in->alt_min, DAA_ALT_MAX);
}

/* [LLR-15] [LLR-27] Own data unusable: say so. An advisory in force is held for
 * a short time, because the data often come back. After that all is cleared.
 * The held height follows the allowed band. Without a band the drone stays at
 * its present height, if that is known. */
static void own_data_bad(daa_ctx_t *ctx, const daa_input_t *in,
                         daa_output_t *out)
{
    uint32_t i;
    out->status = DAA_FAIL;
    out->cause = DAA_BY_OWN;
    ctx->bad_own++;
    if (ctx->bad_own > DAA_FAIL_HOLD) {
        daa_init(ctx);
        ctx->bad_own = DAA_FAIL_HOLD;
    } else {
        for (i = 0U; i < ctx->n_mem; i++) {
            predict(&ctx->mem[i]);
        }
        if (ctx->active) {
            out->active = true;
            out->recovery = true;            /* nothing can be promised */
            out->dir = ctx->dir;
            out->alt = ctx->last_alt;
            if (band_ok(in)) {
                out->alt = f_min(f_max(ctx->last_alt, in->alt_min),
                                 in->alt_max);
            } else if (daa_in_range(in->own.u, DAA_ALT_MIN, DAA_ALT_MAX)) {
                out->alt = in->own.u;
            } else {
                /* the last command is the best that is left */
            }
        }
    }
}

/* [LLR-14] One cycle, called once per second. */
void daa_step(daa_ctx_t *ctx, const daa_input_t *in, daa_output_t *out)
{
    picture_t    p;
    daa_memory_t mem[DAA_MAX_MEM];
    uint32_t     n_mem = 0U;
    uint32_t     live;
    bool         silent;
    news_t       news;
    float        mspeed;
    int32_t      mdir;
    uint32_t     n = in->n_traffic;
    uint32_t     i;

    out->status = DAA_OK;
    out->active = false;
    out->recovery = false;
    out->dir = 0;
    out->alt = 0.0F;
    out->score = 0.0F;
    out->cause = 0U;
    for (i = 0U; i < (uint32_t)DAA_MAX_TRAFFIC; i++) {
        out->alert[i] = DAA_NONE;
    }

    /* Heading and speed through the air: ground velocity less wind. [LLR-21] */
    p.wind_e = in->wind_e;
    p.wind_n = in->wind_n;
    p.dir = daa_nearest_dir(in->own.ve - in->wind_e, in->own.vn - in->wind_n,
                            &p.speed);
    mdir = daa_nearest_dir(in->mission_ve, in->mission_vn, &mspeed);

    if ((!daa_state_ok(&in->own))
        || (!daa_in_range(p.speed, DAA_OWN_VMIN, DAA_OWN_VMAX))
        || (!daa_in_range(mspeed, DAA_OWN_VMIN, DAA_OWN_VMAX))
        || (!daa_in_range(in->wind_e, -DAA_WIND_MAX, DAA_WIND_MAX))
        || (!daa_in_range(in->wind_n, -DAA_WIND_MAX, DAA_WIND_MAX))
        || (!band_ok(in))
        || (!daa_in_range(in->mission_alt, DAA_ALT_MIN, DAA_ALT_MAX))) {
        own_data_bad(ctx, in, out);
    } else {
        ctx->bad_own = 0;
        silent = !daa_in_range(in->surv_age, 0.0F, DAA_SURV_MAX);
        if (silent) {
            out->status = DAA_DEGRADED;                      /* [LLR-16] */
            out->cause |= DAA_BY_SILENT;                     /* [LLR-30] */
        }
        if (n > (uint32_t)DAA_MAX_TRAFFIC) {
            out->status = DAA_DEGRADED;                      /* [LLR-17] */
            out->cause |= DAA_BY_MANY;
            n = (uint32_t)DAA_MAX_TRAFFIC;
        }
        p.alt = in->own.u;
        p.alts[0] = f_min(f_max(in->mission_alt, in->alt_min), in->alt_max);
                                                             /* [LLR-22] */
        if (!daa_in_range(in->mission_alt, in->alt_min, in->alt_max)) {
            out->status = DAA_DEGRADED;                      /* [LLR-28] */
            out->cause |= DAA_BY_HEIGHT;
        }
        p.alts[1] = in->alt_min;
        p.alts[2] = in->alt_max;
        p.n = 0U;
        for (i = 0U; i < n; i++) {
            const daa_track_t *t = &in->traffic[i];
            if (daa_state_ok(&t->s)
                && daa_in_range(t->vu_sd, 0.0F, DAA_VZ_MAX)
                && daa_in_range(t->age, 0.0F, DAA_AGE_MAX)) {
                daa_memory_t *m = &mem[n_mem];
                daa_state_t   rel;
                /* Move the track forward to now. [LLR-18] */
                m->id = t->id;
                m->age = 0.0F;
                m->seen = 1;
                m->s = t->s;
                m->s.vu = daa_shrink(t->s.vu, t->vu_sd);
                m->s.e += t->s.ve * t->age;
                m->s.n += t->s.vn * t->age;
                m->s.u += m->s.vu * t->age;
                n_mem++;
                to_picture(&p, &m->s, &in->own);
                rel = relative(&m->s, &in->own, in->own.ve, in->own.vn,
                               in->own.vu);
                out->alert[i] = classify(&rel);
            } else {
                out->status = DAA_DEGRADED;                  /* [LLR-19] */
                out->cause |= DAA_BY_TRACK;
            }
        }
        live = n_mem;
        news = coast(ctx, in, mem, &n_mem, &p);
        if (news.lost) {
            out->status = DAA_DEGRADED;
            out->cause |= DAA_BY_LOST;
        }
        for (i = 0U; i < n_mem; i++) {
            ctx->mem[i] = mem[i];
        }
        ctx->n_mem = n_mem;
        count_blind(ctx, live, news.lost || (silent && (live == 0U)),
                    news.back);
        advise(ctx, &p, mdir, live, out);
    }
}
