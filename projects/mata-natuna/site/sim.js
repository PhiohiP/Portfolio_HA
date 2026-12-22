// Live version of natuna/orbit.py and natuna/fleet.py. tests/parity.mjs compares the two.
import { PQ } from './results.js';

export const S = { o: '10-2', r: 4, a: 2 },
  RE = 6378.137,
  A = RE + 550;
export let T = 0,
  sats = [],
  ships = [];

const rad = Math.PI / 180,
  MU = 398600.4418,
  J2 = 1.08262668e-3,
  WE = 7.292115e-5;
const dayCap = 86400,
  windowS = 10800,
  delayS = 1800;

// ---------- vectors ----------
export const vec = (la, lo) => [
  Math.cos(la * rad) * Math.cos(lo * rad),
  Math.cos(la * rad) * Math.sin(lo * rad),
  Math.sin(la * rad),
];
export const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const unit = a => {
  const m = Math.hypot(...a);
  return a.map(x => x / m);
};

// Earth-centre angle from the subsatellite point to a given incidence angle
export const range = deg => deg * rad - Math.asin((RE / A) * Math.sin(deg * rad));
export const REACH = range(65),
  NEAR = range(30),
  FAR = range(45),
  STRIP = 60 / RE;

// ---------- satellites ----------
export function build() {
  sats = [];
  const polar = S.o == 'polar',
    inc = (polar ? 97.5 : 10) * rad,
    n = Math.sqrt(MU / A ** 3);
  const k = 1.5 * J2 * (RE / A) ** 2 * n,
    s2 = Math.sin(inc) ** 2;
  const nodeRate = -k * Math.cos(inc),
    argRate = n + k * (2 - 2.5 * s2) + k * (1 - 1.5 * s2);
  for (const [kind, N] of [
    ['rf', S.r],
    ['sar', S.a],
  ]) {
    const planes = polar ? N : +S.o.slice(-1);
    for (let i = 0; i < N; i++) {
      const p = i % planes,
        per = Math.ceil((N - p) / planes);
      sats.push({
        kind,
        inc,
        Od: nodeRate,
        ud: argRate,
        O: polar ? (Math.PI * i) / N : (2 * Math.PI * p) / planes,
        u: polar ? 2 * Math.PI * i * 0.382 : (2 * Math.PI * Math.floor(i / planes)) / per,
        prev: [],
        slope: [],
        plan: null,
      });
    }
  }
}

export function pos(s, t) {
  const u = s.u + s.ud * t,
    l = s.O + (s.Od - WE) * t;
  const cu = Math.cos(u),
    su = Math.sin(u),
    ci = Math.cos(s.inc),
    cl = Math.cos(l),
    sl = Math.sin(l);
  return [cu * cl - su * ci * sl, cu * sl + su * ci * cl, su * Math.sin(s.inc)];
}

// ---------- vessels ----------
let seed = 7;
const rnd = () => {
  seed = (seed * 1664525 + 1013904223) >>> 0;
  return seed / 4294967296;
};
const quantile = (q, u) => {
  const x = u * (q.length - 1),
    i = Math.min(q.length - 2, Math.floor(x));
  return q[i] + (x - i) * (q[i + 1] - q[i]);
};

// n evenly spaced draws in random order, so 48 targets still represent the whole distribution
const spread = n => {
  const u = Array.from({ length: n }, (_, i) => (i + 0.5) / n);
  for (let i = n - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    [u[i], u[j]] = [u[j], u[i]];
  }
  return u;
};
const isLoud = i => i % 5 != 2;

function fleet() {
  ships = [];
  const loud = Array.from({ length: 48 }, (_, i) => i).filter(isLoud).length;
  const draws = { true: [spread(loud), spread(loud)], false: [spread(48 - loud), spread(48 - loud)] };
  for (let i = 0; i < 168; i++) {
    const own = i < 48 ? draws[isLoud(i)] : null;
    ships.push({
      la: 4 + 3 * rnd(),
      lo: 106 + 4 * rnd(),
      h: 6.28 * rnd(),
      f: i < 48,
      loud: isLoud(i),
      pd: quantile(PQ.radar, own ? own[0].pop() : rnd()),
      pr: quantile(PQ.radio, own ? own[1].pop() : rnd()),
      hits: [],
      last: -1e9,
    });
  }
}

function move(dt) {
  const d = (((3 * 1.852) / 111) * dt) / 3600;
  for (const s of ships) {
    s.h += (rnd() - 0.5) * 2 * Math.sqrt(dt / 3600);
    s.la += d * Math.sin(s.h);
    s.lo += d * Math.cos(s.h);
    if (s.la < 4 || s.la > 7 || s.lo < 106 || s.lo > 110) {
      s.h += Math.PI;
      s.la = Math.min(7, Math.max(4, s.la));
      s.lo = Math.min(110, Math.max(106, s.lo));
    }
    if (s.la < 4.35 && s.lo > 107.8 && s.lo < 108.45) s.la = 4.35; // keep off Natuna Besar
    s.v = vec(s.la, s.lo);
  }
}

const hitAt = s => {
  s.last = T;
  s.hits = s.hits.filter(x => T - x <= windowS);
  s.hits.push(T);
};
// located: a fix at most 3 h old that has already reached the operator
export const seen = s => s.hits.some(x => T - x >= delayS && T - x <= windowS);
export const known = () => ships.filter(s => s.f && seen(s)).length;

// One radar strip per pass, on the side and at the distance that was unseen the longest
function planStrip(right) {
  const at = ships.map(s => [Math.asin(dot(s.v, right)), Math.min(T - s.last, dayCap)]);
  let best = -1,
    plan = null;
  for (const side of [1, -1]) {
    for (let a = NEAR; a <= FAR - STRIP + 1e-6; a += 10 / RE) {
      const value = at.reduce((t, [x, w]) => t + (x * side >= a && x * side <= a + STRIP ? w : 0), 0);
      if (value > best) {
        best = value;
        plan = { side, a, b: a + STRIP };
      }
    }
  }
  return plan;
}

// Each satellite gets one chance per pass and vessel, at closest approach
export function step(dt) {
  T += dt;
  move(dt);
  const centre = vec(5.5, 108);
  for (const q of sats) {
    const p = pos(q, T),
      old = q.p;
    q.p = p;
    if (!old) continue;
    if (dot(p, centre) < Math.cos(REACH + 0.06)) {
      q.prev = [];
      q.slope = [];
      q.plan = null;
      continue;
    }
    const right = unit(cross(p, old)); // right of the direction of travel
    if (q.kind == 'sar' && !q.plan && dot(p, centre) > Math.cos(FAR + 0.05)) q.plan = planStrip(right);
    for (let i = 0; i < ships.length; i++) {
      const s = ships[i],
        c = dot(p, s.v),
        up = c > q.prev[i];
      if (q.slope[i] && !up) {
        const g = Math.acos(Math.min(1, c));
        if (q.kind == 'rf') {
          if (g <= REACH && s.loud && rnd() < s.pr) hitAt(s);
        } else if (q.plan && g >= q.plan.a && g <= q.plan.b && Math.sign(dot(s.v, right)) == q.plan.side && rnd() < s.pd)
          hitAt(s);
      }
      q.slope[i] = q.prev[i] !== undefined && up;
      q.prev[i] = c;
    }
  }
}

export function reset() {
  build();
  fleet();
  T = 0;
  for (let i = 0; i < 1440; i++) step(30);
  for (let i = 0; i < 2880 && !sats.some(q => dot(pos(q, T), vec(5.5, 108)) > 0.985); i++) step(30);
}

export function check(o, r, a, days = 15, start = 7) {
  seed = start;
  Object.assign(S, { o, r, a });
  build();
  fleet();
  T = 0;
  let sum = 0,
    n = 0;
  for (let i = 0; i < days * 2880; i++) {
    step(30);
    if (T > 172800 && i % 60 == 0) {
      sum += known() / 48;
      n++;
    }
  }
  return sum / n;
}

// contact windows over the centre of the study area: radio [start, end] and radar times, in hours
export function windows(o, r, a, hours) {
  const keep = [S.o, S.r, S.a, sats];
  Object.assign(S, { o, r, a });
  build();
  const list = sats,
    centre = vec(5.5, 108),
    rf = [],
    sar = [];
  [S.o, S.r, S.a] = keep;
  sats = keep[3];
  for (const q of list) {
    let p = -1,
      pp = -2,
      on = null;
    for (let t = 0; t <= hours * 3600; t += 30) {
      const d = dot(pos(q, t), centre);
      if (q.kind == 'rf') {
        const inside = d >= Math.cos(REACH);
        if (inside && on === null) on = t;
        if (!inside && on !== null) {
          rf.push([on / 3600, t / 3600]);
          on = null;
        }
      } else if (p > pp && p >= d && p >= Math.cos(FAR + 0.02) && p <= Math.cos(NEAR - 0.02)) sar.push(t / 3600);
      pp = p;
      p = d;
    }
  }
  return { rf: rf.sort((x, y) => x[0] - y[0]), sar: sar.sort((x, y) => x - y) };
}
