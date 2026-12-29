/* Rigid aircraft, 6 degrees of freedom, blade-element style: every wing, tail and fin strip sees its own local flow, so roll damping, stall and the loss of a wing come out by themselves.
   Local axes: x aft, y up, z left. World axes: x east, y up, z south. SI units. No DOM, so node can test it. */
export const G0 = 9.80665, KT = .514444, CGX = 6.24, CGZ = .1;
const cl = (x, a, b) => x < a ? a : x > b ? b : x;
export const rho = h => 1.225 * Math.max(.2, 1 - 2.2558e-5 * h) ** 4.2559;
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const rot = (q, v) => { const [x, y, z, w] = q, tx = 2 * (y * v[2] - z * v[1]), ty = 2 * (z * v[0] - x * v[2]), tz = 2 * (x * v[1] - y * v[0]); return [v[0] + w * tx + y * tz - z * ty, v[1] + w * ty + z * tx - x * tz, v[2] + w * tz + x * ty - y * tx]; };
export const inv = q => [-q[0], -q[1], -q[2], q[3]];
export function attitude(hdg, pitch, bank) {                                    // radians: compass heading, nose up, right wing down
  const mul = (a, b) => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]], ax = (i, a) => { const q = [0, 0, 0, Math.cos(a / 2)]; q[i] = Math.sin(a / 2); return q; };
  return mul(mul(ax(1, -hdg - Math.PI / 2), ax(2, -pitch)), ax(0, -bank));            // nose is local -x; heading 0 = north = world -z
}
export function euler(q) { const n = rot(q, [-1, 0, 0]), r = rot(q, [0, 0, -1]), u = rot(q, [0, 1, 0]); return { hdg: (Math.atan2(n[0], -n[2]) + 2 * Math.PI) % (2 * Math.PI), pitch: Math.asin(cl(n[1], -1, 1)), bank: Math.atan2(-r[1], u[1]), nose: n }; }

const S = 41.5, B = 19.5, CR = 2.8, CT = 1.456, AR = B * B / S;
function strips() {
  const s = [], N = 9; for (const side of [1, -1]) for (let i = 0; i < N; i++) { const y = (i + .5) / N * B / 2, c = CR + (CT - CR) * y / (B / 2), d = 3 * Math.PI / 180; s.push({ k: 'w', side, y, a: c * B / 2 / N, r: [6.3 - CGX, .95 - CGZ + y * Math.tan(d), -side * y], n: [0, Math.cos(d), side * Math.sin(d)], c, slope: 5.15, a0: -3.7, inc: 2 - 2 * (y / 9.75) * 0, stall: 13.5, ail: y > 6.05 && y < 9.3 ? 1 : 0, flap: y > 1.1 && y < 6.05 ? 1 : 0, ind: 1 / (Math.PI * .8 * AR), on: 1 }); }
  for (const side of [1, -1]) for (let i = 0; i < 3; i++) { const y = (i + .5) / 3 * 3.75; s.push({ k: 'h', side, y, a: 10.88 / 6, r: [14.95 - CGX, 1.75 - CGZ, -side * y], n: [0, 1, 0], slope: 4.1, a0: 0, inc: -.4, stall: 15, ele: .62, ind: .07, dw: .33, on: 1 }); }
  for (let i = 0; i < 3; i++) s.push({ k: 'v', side: 0, y: 0, a: 8.34 / 3, r: [13.4 + (i + .5) * .72 - CGX, .85 + (i + .5) * 1.23 - CGZ, 0], n: [0, 0, 1], slope: 3.0, a0: 0, inc: 0, stall: 18, rud: .55, ind: .12, on: 1 });
  s.push({ k: 'f', side: 0, y: 0, a: 9, r: [-1.9, -.3, 0], n: [0, 0, 1], slope: .55, a0: 0, inc: 0, stall: 40, ind: .3, on: 1 }, { k: 'f', side: 0, y: 0, a: 6, r: [-.4, -2.1, 0], n: [0, 0, 1], slope: .8, a0: 0, inc: 0, stall: 40, ind: .3, on: 1 }); return s;
}
const FL = []; for (const side of [1, -1]) for (let i = 0; i < 10; i++) { const x = -4.6 + i * .94; FL.push({ r: [6.59 + x - CGX, -2.65 - CGZ + (x > 0 ? .06 + .105 * x : x < -1.6 ? .62 * ((-x - 1.6) / 3.5) ** 2.2 : 0), -side * 2.105], v: 6.8 / 10, h: 1.0, side, step: Math.abs(x + .3) < .6, fore: x < 0 }); }

export class Plane {
  constructor(o = {}) { this.reset(o); }
  reset({ p = [0, 1000, 0], hdg = 0, kt = 190, mass = 6397, pitch = 0 } = {}) {
    this.m = mass; this.I = [36130, 96940, 76010]; this.p = [...p]; this.q = attitude(hdg, pitch, 0); const v = kt * KT / Math.sqrt(rho(p[1]) / 1.225), e = euler(this.q); this.v = [Math.sin(hdg) * v, 0, -Math.cos(hdg) * v]; this.w = [0, 0, 0];
    this.c = { pitch: 0, roll: 0, yaw: 0, thr: .6, trim: 0, flap: 0 }; this.st = strips(); this.t = 0; this.n = 1; this.nf = 1; this.alpha = 0; this.stalled = 0; this.wet = 0; this.hit = 0; this.lost = 0; this.pw = [.6, .6]; this.cut = 99; this.rpm = 1700;
  }
  eas() { const a = this.air || [0, 0, 0]; return Math.hypot(...a) * Math.sqrt(rho(this.p[1]) / 1.225); }
  loseWing(side, y) { for (const s of this.st) if (s.k === 'w' && s.side === side && s.y > y) s.on = 0; this.lost = side; this.m *= .985; }
  /* gust(point in world, time) -> wind vector; ground(x, z) -> terrain height, sea is 0 */
  step(dt, gust, ground) {
    const { q, c } = this, qi = inv(q), F = [0, 0, 0], M = [0, 0, 0], rh = rho(this.p[1]), add = (r, f) => { F[0] += f[0]; F[1] += f[1]; F[2] += f[2]; const m = cross(r, f); M[0] += m[0]; M[1] += m[1]; M[2] += m[2]; };
    const w0 = gust(this.p, this.t), vb = rot(qi, [this.v[0] - w0[0], this.v[1] - w0[1], this.v[2] - w0[2]]); this.air = vb; const V = Math.hypot(...vb), fwd = Math.max(0, -vb[0]);
    this.alpha = Math.atan2(-vb[1], Math.max(1, -vb[0])); let stall = 0, lift = 0;
    for (const s of this.st) { if (!s.on) continue; const rw = rot(q, s.r), g = gust([this.p[0] + rw[0], this.p[1] + rw[1], this.p[2] + rw[2]], this.t), u = rot(qi, [this.v[0] - g[0], this.v[1] - g[1], this.v[2] - g[2]]), o = cross(this.w, s.r); const ux = -(u[0] + o[0]), uy = -(u[1] + o[1]), uz = -(u[2] + o[2]);      // flow over the strip
      const un = ux * 0 + uy * s.n[1] + uz * s.n[2], ax = ux; let a = Math.atan2(un, Math.max(.5, ax)) * 57.2958; if (ax < 0) a = un > 0 ? 90 : -90;
      a += s.inc - s.a0; if (s.dw) a -= s.dw * (this.alpha * 57.2958 + 3.7); if (s.ail) a += -c.roll * s.side * 7.5; if (s.flap) a += c.flap * 21; if (s.ele) a += -(c.pitch + c.trim) * 22 * s.ele; if (s.rud) a += c.yaw * 22 * s.rud;
      s.lag = (s.lag ?? a) + (a - (s.lag ?? a)) * Math.min(1, dt / .3); const as = s.stall + (s.k === 'w' ? 3.7 + (s.ail ? 1 : 0) + (s.flap ? c.flap * 18 : 0) : 0) + cl(Math.abs(a) - Math.abs(s.lag), 0, 9), k = 1 / (1 + Math.exp((Math.abs(a) - as) / 1.1)), r = a / 57.2958, CL = k * s.slope * r + (1 - k) * 1.05 * Math.sin(2 * r); let CD = (s.k === 'w' ? .009 : .008) + s.ind * k * (s.slope * r) ** 2 + (1 - k) * 1.7 * Math.sin(r) ** 2 + (s.flap ? c.flap * .045 : 0); if (s.k === 'w') stall += (1 - k) / 18;
      const U2 = ax * ax + un * un, Q = .5 * rh * U2 * s.a, U = Math.sqrt(U2) + 1e-6, L = Q * CL, Dg = Q * CD, fx = (ax * Dg - un * L) / U, fn = (un * Dg + ax * L) / U; if (s.k === 'w') lift += fn; add(s.r, [fx, fn * s.n[1], fn * s.n[2]]); if (s.k === 'w') M[2] += (.084 + (s.flap ? .20 * c.flap : 0)) * Q * s.c * k; }
    this.stalled = stall; { const D = .5 * rh * V * S * (.0165 + c.flap * .012 + (Math.abs(vb[2]) + Math.abs(vb[1])) / (V + 1) * .25); add([0, -.35, 0], [-vb[0] * D, -vb[1] * D * .6, -vb[2] * D * .8]); }   // floats, struts and body
    for (const [i, z] of [[0, -2.55], [1, 2.55]]) { this.pw[i] += (c.thr - this.pw[i]) * dt / .9; const P = 634e3 * .84 * this.pw[i] * Math.min(1, (rh / 1.225) ** .7 + .12), T = P / (fwd + P / 13400 + 1) * .98; add([3.76 - CGX, .82 - CGZ, z], [-T, 0, 0]); } this.rpm = 1150 + 850 * Math.min(1, this.pw[0] * 1.5);
    const acc = [F[0] / this.m, F[1] / this.m, F[2] / this.m]; this.wet = 0; this.slam = 0;
    for (const f of FL) { const rw = rot(q, f.r), d = -(this.p[1] + rw[1]); if (d <= 0) continue; const o = rot(q, cross(this.w, f.r)), vv = [this.v[0] + o[0], this.v[1] + o[1], this.v[2] + o[2]], b = 1025 * G0 * f.v * cl(d / f.h, 0, 1), sp = Math.hypot(vv[0], vv[2]), wetA = cl(d / .35, 0, 1), plan = f.fore ? 420 * wetA * sp * sp * .055 : 90 * wetA * sp * sp * .03; this.wet++; const up = b + plan - vv[1] * 4300 * wetA * (1 + sp * .02), dr = (30 * wetA * sp + 2.6 * wetA * sp * sp + 17 * cl(d, 0, 1) ** 2 * sp * sp) / (sp + .1), side = rot(q, [0, 0, 1]), vs = vv[0] * side[0] + vv[2] * side[2]; const fw = [-vv[0] * dr - side[0] * vs * 900 * wetA, Math.max(up, -4000), -vv[2] * dr - side[2] * vs * 900 * wetA]; this.slam = Math.max(this.slam, -vv[1]); add(f.r, rot(qi, fw)); }
    const a = [F[0] / this.m, F[1] / this.m, F[2] / this.m]; this.n = a[1] / G0; this.nf += (this.n - this.nf) * (1 - Math.exp(-dt * 60)); this.lift = lift;
    const aw = rot(q, a); this.v[0] += aw[0] * dt; this.v[1] += (aw[1] - G0) * dt; this.v[2] += aw[2] * dt; for (let i = 0; i < 3; i++) this.p[i] += this.v[i] * dt;
    const Iw = [this.I[0] * this.w[0], this.I[1] * this.w[1], this.I[2] * this.w[2]], gy = cross(this.w, Iw); for (let i = 0; i < 3; i++) this.w[i] = cl(this.w[i] + (M[i] - gy[i]) / this.I[i] * dt, -6, 6);
    const [x, y, z, w] = q, [ox, oy, oz] = this.w, h = dt / 2, nq = [x + h * (w * ox + y * oz - z * oy), y + h * (w * oy + z * ox - x * oz), z + h * (w * oz + x * oy - y * ox), w - h * (x * ox + y * oy + z * oz)], L = Math.hypot(...nq); this.q = nq.map(k => k / L); this.t += dt;
    const g = ground(this.p[0], this.p[2]); if (g > 0 && this.p[1] - 2 < g) this.hit = 1; if (this.p[1] < -.2 || (this.wet && (this.slam > 7 || Math.abs(euler(this.q).bank) > .5))) this.hit = 1; return acc;
  }
}
/* Autopilot: height, heading and speed, cascaded to attitude and rate. Local rates: w[0] = roll left positive about aft axis, w[2] = nose-down positive about left axis. */
export class Pilot {
  constructor() { this.i = 0; this.it = 0; }
  fly(a, { alt, hdg, kt }, dt, soft = 1) {
    const e = euler(a.q), V = Math.max(40, a.eas()), vs = a.v[1], want = cl((alt - a.p[1]) * .10, -7, 7), pc = cl((want - vs) * .012 + this.i, -.24, .26); this.i = cl(this.i + (want - vs) * .0016 * dt * soft, -.15, .2); let dh = hdg - e.hdg; dh = Math.atan2(Math.sin(dh), Math.cos(dh)); const bc = cl(dh * 1.3, -.45, .45), qf = (98 / V) ** 2;
    a.c.pitch = cl(((pc - e.pitch) * 1.5 + a.w[2] * .55) * qf, -1, 1); a.c.roll = cl(((bc - e.bank) * 1.6 + a.w[0] * .7) * qf, -1, 1); a.c.yaw = cl(a.w[1] * .5, -.4, .4); const ev = kt - a.eas() / KT; this.it = cl(this.it + ev * .004 * dt, 0, 1); a.c.thr = cl(this.it + ev * .05, 0, 1); a.c.trim = 0;
  }
}
/* Rule gust, one minus cosine, half length 12.5 mean chords. x is distance along the track from the gust centre. */
export const HG = 12.5 * S / B, bump = x => Math.abs(x) < HG ? .5 * (1 + Math.cos(Math.PI * x / HG)) : 0;
/* Approach and flare on the water: sink rate by pitch, speed by power. */
export function land(a, m, hdg, off, dt) {
  const e = euler(a.q), V = a.eas(), kt = V / KT, h = a.p[1] - 2.75, wet = a.wet > 0; m.down = m.down || wet; let dh = hdg - cl(off / 700, -.3, .3) - e.hdg; dh = Math.atan2(Math.sin(dh), Math.cos(dh)); const qf = cl((60 / Math.max(25, V)) ** 2, .5, 3) * .55;
  const want = h > 16 ? -2.15 : -.45 - 1.7 * Math.max(0, h) / 16; let p; if (m.down) p = kt > 45 ? .065 : .05; else { m.i = cl((m.i ?? .0) + (want - a.v[1]) * .014 * dt * (h > 16 ? 1 : 2), -.1, .16); p = cl((want - a.v[1]) * .024 + m.i, -.12, .15); }
  m.ie = cl((m.ie ?? .1) + (p - e.pitch) * 1.6 * dt, -.6, .8); a.c.pitch = cl(((p - e.pitch) * 3.2 + a.w[2] * 1.4) * qf + m.ie, -1, 1); a.c.roll = cl(((cl(dh * 1.1, -.3, .3) * (m.down ? 0 : 1) - e.bank) * 1.9 + a.w[0] * 1.1) * qf, -1, 1); a.c.yaw = cl(a.w[1] * .8 + (m.down ? dh * 1.5 : 0), -.6, .6); a.c.trim = 0; m.it = cl((m.it ?? .3) + (76 - kt) * .006 * dt, 0, .8); a.c.thr = m.down ? 0 : cl(m.it + (76 - kt) * .035, 0, 1) * (h < 7 ? h / 7 * .8 + .2 : 1);
}
/* Dive to a target speed, then a gentle pull-up. */
export function dive(a, m, hdg, vt, dt) {
  const e = euler(a.q), V = a.eas(); if (V > vt) m.top = (m.top || 0) + dt; m.up = m.up || m.top > 3; const p = m.up ? .10 : V < vt * .93 ? -.62 : -.62 + .08 * cl((V / vt - .93) / .08, 0, 1.2), qf = (98 / Math.max(60, V)) ** 2; let dh = hdg - e.hdg; dh = Math.atan2(Math.sin(dh), Math.cos(dh));
  m.p = cl(m.p ?? e.pitch, -1, 1); m.p += cl(p - m.p, -.10 * dt, (m.up ? .085 : .06) * dt); m.ie = cl((m.ie ?? 0) + (m.p - e.pitch) * 1.1 * dt * qf, -.5, .5); a.c.pitch = cl(((m.p - e.pitch) * 2.6 + a.w[2] * .7) * qf + m.ie, -1, 1); a.c.roll = cl(((cl(dh, -.2, .2) - e.bank) * 1.5 + a.w[0] * .6) * qf, -1, 1); a.c.yaw = 0; a.c.trim = 0; a.c.thr = m.up ? .15 : 1;
}
