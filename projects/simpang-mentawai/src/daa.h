/* Simpang Mentawai - detect-and-avoid core for a small unmanned aircraft.
 * C99, no heap, no recursion, no library calls, every loop has a fixed bound.
 * Units: metres, seconds, metres per second. Axes: east, north, up. */
#ifndef DAA_H
#define DAA_H
#include <stdbool.h>
#include <stdint.h>

#define DAA_MAX_TRAFFIC 8               /* live tracks, most urgent first */
#define DAA_MAX_MEM     16              /* live tracks and lost aircraft */
#define DAA_N_DIR       36            /* heading grid, 10 degrees */
#define DAA_N_ALT       3

/* Separation volumes: 2000 ft x 250 ft well clear (docs/REQUIREMENTS.md) */
#define DAA_WC_D        609.6F
#define DAA_WC_H        76.2F

/* Design parameters, fixed at build time. The #ifndef guards exist so that
 * the tuning study in sim/ can compile variants of the same source. */
#ifndef DAA_BUF_D
#define DAA_BUF_D       1.25F         /* horizontal buffer on well clear */
#endif
#ifndef DAA_BUF_H
#define DAA_BUF_H       1.25F         /* vertical buffer on well clear */
#endif
#ifndef DAA_HORIZON
#define DAA_HORIZON     40            /* look-ahead, s */
#endif
#ifndef DAA_VS
#define DAA_VS          2.54F         /* climb and descent rate, 500 ft/min */
#endif
/* When to start avoiding: the mission path must come below DAA_START_LEVEL
 * within DAA_START_T seconds, in DAA_START_M of the last DAA_START_N cycles. */
#ifndef DAA_START_T
#define DAA_START_T     25
#endif
#ifndef DAA_START_LEVEL
#define DAA_START_LEVEL 0.8F          /* 12 % outside well clear */
#endif
#ifndef DAA_START_M
#define DAA_START_M     2
#endif
#ifndef DAA_START_N
#define DAA_START_N     3
#endif
#define DAA_T_WARNING   25.0F
#define DAA_T_CAUTION   60.0F
#define DAA_CLEAR_CYCLES 5
#define DAA_AGE_MAX     5.0F
#define DAA_SURV_MAX    3.0F
#define DAA_SCORE_MAX   100.0F
/* Gains act on the squared separation: 1.2 is 10 % more distance. */
#define DAA_KEEP_GAIN   1.2F
/* Traffic may turn: a command is judged against each aircraft flying straight
 * on, and turning left or right at 3 deg/s, a standard turn, for
 * DAA_TURN_T seconds. */
#ifndef DAA_TURN_C
#define DAA_TURN_C      0.99862953F   /* cosine and sine of one second of turn */
#define DAA_TURN_S      0.05233596F
#endif
#ifndef DAA_TURN_T
#define DAA_TURN_T      10
#endif
#ifndef DAA_FLIP_GAIN
#define DAA_FLIP_GAIN   1.5F          /* extra factor to reverse a command */
#endif
#ifndef DAA_SWING_GAIN
#define DAA_SWING_GAIN  3.0F          /* the same between lowest and highest */
#endif
#ifndef DAA_LEFT
#define DAA_LEFT        12            /* cost of going left; 10 deg costs 2.
                                         Right is the rule when head-on */
#endif
#ifndef DAA_VU_PRIOR
#define DAA_VU_PRIOR    1.5F          /* usual climb rate of low traffic, m/s */
#endif
#ifndef DAA_COAST
#define DAA_COAST       25.0F         /* keep a lost track this long, s */
#endif
#ifndef DAA_BLIND
#define DAA_BLIND       60            /* hold a command this long, s, when the
                                         traffic behind it is lost */
#endif
#ifndef DAA_REACH_D
#define DAA_REACH_D     305.0F        /* a number is believed when the track is */
#define DAA_REACH_H     305.0F        /* this close to the expected place, */
#define DAA_REACH_V     40.0F         /* and this much more for each second */
#define DAA_REACH_W     5.0F          /* without a measurement, m/s */
#endif
#ifndef DAA_SAME_D
#define DAA_SAME_D      152.4F        /* two live numbers this close are one */
#define DAA_SAME_H      30.5F         /* aircraft: the near collision volume */
#endif
#ifndef DAA_SEEN
#define DAA_SEEN        3             /* cycles a track must have been seen */
#endif                                /* before it is flown on from memory */
#define DAA_FAIL_HOLD   10            /* hold a command through bad own data */
#define DAA_CLEAR_GAIN  1.2F

#define DAA_POS_MAX     100000.0F
#define DAA_ALT_MIN     (-500.0F)
#define DAA_ALT_MAX     20000.0F
#define DAA_VEL_MAX     350.0F
#define DAA_VZ_MAX      100.0F
#define DAA_OWN_VMIN    5.0F
#define DAA_OWN_VMAX    60.0F
#define DAA_WIND_MAX    40.0F

typedef enum { DAA_OK = 0, DAA_DEGRADED = 1, DAA_FAIL = 2 } daa_status_t;
/* Causes of DEGRADED and FAIL. [LLR-30] */
#define DAA_BY_SILENT  1U             /* a sensor has not reported */
#define DAA_BY_LOST    2U             /* an aircraft in the way is gone */
#define DAA_BY_TRACK   4U             /* a track was unusable */
#define DAA_BY_MANY    8U             /* more tracks than room */
#define DAA_BY_HEIGHT 16U             /* mission height outside the band */
#define DAA_BY_OWN    32U             /* own or mission data unusable */

typedef enum { DAA_NONE = 0, DAA_CAUTION = 1, DAA_WARNING = 2 } daa_alert_t;

typedef struct {
    float e;                          /* position east, m */
    float n;                          /* north */
    float u;                          /* pressure height, m: same reference
                                         for ownship, traffic and band */
    float ve;                         /* velocity, m/s */
    float vn;
    float vu;
} daa_state_t;

typedef struct {
    uint32_t    id;                   /* same aircraft, same number */
    daa_state_t s;
    float       vu_sd;                /* standard deviation of s.vu, m/s */
    float       age;                  /* time since last measurement, s */
} daa_track_t;

typedef struct {
    daa_state_t own;                     /* over the ground */
    float       wind_e;                  /* where the air mass is going */
    float       wind_n;
    float       mission_ve;              /* wanted velocity through the air */
    float       mission_vn;
    float       mission_alt;             /* height the mission wants */
    float       alt_min;                 /* allowed heights here: terrain, */
    float       alt_max;                 /* obstacles, 400 ft limit */
    float       surv_age;                /* time since the sensor last reported */
    uint32_t    n_traffic;
    daa_track_t traffic[DAA_MAX_TRAFFIC];
} daa_input_t;

typedef struct {
    daa_status_t status;
    daa_alert_t  alert[DAA_MAX_TRAFFIC];
    bool         active;              /* an avoidance advisory is in force */
    bool         recovery;            /* no candidate keeps well clear */
    int32_t      dir;                 /* commanded heading, 0..35, x 10 deg */
    float        alt;                 /* commanded height, m */
    float        score;               /* predicted separation of the command */
    uint32_t     cause;               /* why status is not OK: sum of DAA_BY_ */
} daa_output_t;

typedef struct {                      /* one aircraft as last known */
    uint32_t    id;
    daa_state_t s;
    float       age;                  /* time without a measurement, s */
    int32_t     seen;                 /* cycles with a measurement, up to 100 */
} daa_memory_t;

typedef struct {
    bool    active;
    int32_t dir;
    int32_t alt_idx;
    int32_t clear_count;
    uint32_t history;                 /* recent threat cycles, newest in bit 0 */
    int32_t blind;                    /* cycles since the traffic was lost */
    int32_t bad_own;                  /* cycles with unusable own data */
    float   last_alt;                 /* height last commanded, m */
    uint32_t n_mem;
    daa_memory_t mem[DAA_MAX_MEM];
} daa_ctx_t;

void daa_init(daa_ctx_t *ctx);
void daa_step(daa_ctx_t *ctx, const daa_input_t *in, daa_output_t *out);

/* Units below are visible for unit test and proof. */
bool    daa_in_range(float x, float lo, float hi);
bool    daa_state_ok(const daa_state_t *s);
bool    daa_conflict(const daa_state_t *rel, float d, float h, float t_max);
int32_t daa_nearest_dir(float ve, float vn, float *speed);
int32_t daa_turn_step(int32_t dir, int32_t target);
int32_t daa_dir_diff(int32_t a, int32_t b);
float   daa_alt_step(float alt, float target);
float   daa_sep(float de, float dn, float du);
float   daa_shrink(float vu, float sd);
#endif
