/* Other ways to choose the manoeuvre, for comparison in the same simulation.
 * The flight code still decides when avoidance starts and ends, and hands over
 * its tracks, lost ones and corrected climb rates included. Volumes, look-ahead,
 * turn rate and climb rate are the same. Only the choice of manoeuvre differs.
 * 1  descend to the lowest height, keep course
 * 2  turn directly away from the nearest aircraft
 * 3  velocity obstacle: the smallest heading change whose straight path is
 *    clear, held while it stays clear; if there is none, the heading with the
 *    latest conflict
 * 4  NASA DAIDALUS 2.0.4 heading bands on a 10 degree grid: the free heading on
 *    the side DAIDALUS prefers, held while it is free; height bands when no
 *    heading is free; recovery bands after that. A new command must persist for
 *    two cycles before it replaces one.
 * 5  DAIDALUS again, but the nearest free heading on either side, at once */
#include "Daidalus.h"
#include "CDCylinder.h"
#include <cmath>
extern "C" {
#include "daa.h"
void baseline_reset(void); void baseline_step(int policy, const daa_input_t *in, daa_output_t *o);
}
using namespace larcfm;
static int act; static double dir, alt; static Daidalus *D; static int want_n; static double want_d, want_a;
void baseline_reset(void) { act = 0; if (!D) { D = new Daidalus(); D->clearAlerters(); D->addAlerter(Alerter::SingleBands(CDCylinder::mk(DAA_WC_D * DAA_BUF_D, DAA_WC_H * DAA_BUF_H), DAA_HORIZON, DAA_HORIZON)); D->setLookaheadTime(DAA_HORIZON); D->setTurnRate(10, "deg/s"); D->setHorizontalDirectionStep(1, "deg"); D->setMinHorizontalSpeed(5, "m/s"); D->setMaxHorizontalSpeed(200, "m/s"); D->setMinAltitude(18.3, "m"); D->setMaxAltitude(121.9, "m"); D->setAltitudeStep(5, "m"); D->setVerticalRate(2.54, "m/s"); D->setMinVerticalSpeed(-2.54, "m/s"); D->setMaxVerticalSpeed(2.54, "m/s"); D->setMinHorizontalRecovery(609.6, "m"); D->setMinVerticalRecovery(76.2, "m"); D->setHorizontalNMAC(152.4, "m"); D->setVerticalNMAC(30.48, "m"); D->setRecoveryHorizontalDirectionBands(true); D->setRecoveryAltitudeBands(true); D->setCollisionAvoidanceBands(true); } }
void baseline_step(int policy, const daa_input_t *in, daa_output_t *o) {
  if (!o->active) { act = 0; return; }
  if (!act) { act = 1; dir = 0; alt = 100; want_n = 0; if (policy == 1) alt = in->alt_min; else dir = NAN; }
  const double G = 0.17453292519943295;
  if (policy == 2 && in->n_traffic) { double b = 1e18; for (uint32_t i = 0; i < in->n_traffic; i++) { double e = in->traffic[i].s.e - in->own.e, n = in->traffic[i].s.n - in->own.n; if (e * e + n * n < b) { b = e * e + n * n; dir = std::atan2(-e, -n); } } }
  if (policy == 3 && in->n_traffic) {
    auto lim = [&](double psi) { double l = 0; for (int t = 5; t <= DAA_HORIZON; t += 5) { for (uint32_t i = 0; i < in->n_traffic; i++) { const daa_track_t *q = &in->traffic[i]; daa_state_t r = {(float)(q->s.e + q->s.ve * q->age - in->own.e), (float)(q->s.n + q->s.vn * q->age - in->own.n), q->s.u - in->own.u, (float)(q->s.ve - in->wind_e - 25.72 * std::sin(psi)), (float)(q->s.vn - in->wind_n - 25.72 * std::cos(psi)), q->s.vu};
          if (daa_conflict(&r, DAA_WC_D * DAA_BUF_D, DAA_WC_H * DAA_BUF_H, (float)t)) return l; } l = t; } return l; };
    double now = std::isnan(dir) ? -1 : lim(dir); if (now < DAA_HORIZON) { double best = now, bd = dir; for (int k = 0; k < 36; k++) { int d = (k + 1) / 2 * (k % 2 ? 1 : -1); double l = lim(d * G); if (l > best) { best = l; bd = d * G; } if (l >= DAA_HORIZON) break; } dir = bd; } }
  const double cd = o->dir * G, ca = o->alt; bool none = false; if (policy == 4 || policy == 5 || policy == 6) {
    D->setOwnshipState("o", Position::makeXYZ(in->own.e, "m", in->own.n, "m", in->own.u, "m"), Velocity::makeVxyz(in->own.ve, in->own.vn, "m/s", in->own.vu, "m/s"), 0);
    D->setWindVelocityTo(Velocity::makeVxyz(in->wind_e, in->wind_n, "m/s", 0, "m/s"));
    for (uint32_t i = 0; i < in->n_traffic; i++) { const daa_track_t *q = &in->traffic[i]; D->addTrafficState(i ? "b" : "a", Position::makeXYZ(q->s.e + q->s.ve * q->age, "m", q->s.n + q->s.vn * q->age, "m", q->s.u + q->s.vu * q->age, "m"), Velocity::makeVxyz(q->s.ve, q->s.vn, "m/s", q->s.vu, "m/s"), 0); }
    auto up = [&](double r, bool right) { return right ? std::ceil(r / G - 1e-6) * G : std::floor(r / G + 1e-6) * G; };
    bool have = !std::isnan(dir), keep = have && D->regionOfHorizontalDirection(Util::to_2pi(dir)) == BandsRegion::NONE; double nd = NAN, na = 100;
    if (!keep) { bool pr = D->preferredHorizontalDirectionRightOrLeft(); if (policy >= 5) { double a = D->horizontalDirectionResolution(true), b = D->horizontalDirectionResolution(false), h0 = std::atan2(in->own.ve - in->wind_e, in->own.vn - in->wind_n); auto off = [&](double x) { return std::isfinite(x) ? std::fabs(std::remainder(x - h0, 2 * M_PI)) : 9.; }; pr = off(a) <= off(b); } double r = D->horizontalDirectionResolution(pr); bool side = pr; if (!std::isfinite(r)) { side = !pr; r = D->horizontalDirectionResolution(side); }
      if (std::isfinite(r)) nd = up(r, side); else if (policy == 6) { none = true; } else { double a = D->altitudeResolution(D->preferredAltitudeUpOrDown()); nd = have ? dir : 0; na = std::isfinite(a) ? a : in->alt_min; }
      if (!have) { dir = nd; alt = na; } else { if (want_n && std::fabs(std::remainder(nd - want_d, 2 * M_PI)) < 0.2 && std::fabs(na - want_a) < 15) want_n++; else want_n = 1; want_d = nd; want_a = na; if (want_n >= 2 || policy >= 5) { dir = nd; alt = na; want_n = 0; } } }
    else want_n = 0;
    if (none) { dir = cd; alt = ca; } }
  if (std::isnan(dir)) dir = 0;
  o->active = true; o->dir = (int32_t)lround(dir / 0.17453292519943295 + 360) % 36; o->alt = (float)alt; }
