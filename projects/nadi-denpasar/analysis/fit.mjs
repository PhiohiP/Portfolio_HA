// One number per airport and day: how many times longer paper check-in took. Fitted to the spread of delays only; the hour by hour curve is then a check.
import { run, median, quant } from '../site/model.js'; import fs from 'fs';
const M = JSON.parse(fs.readFileSync('matched.json')), rnd = i => { const x = Math.sin(i * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
export const FIX = { full: .85, spare: 1.05 };
export const day = (n, k) => M[n][k].map(([u, a, s, w], i) => ({ t: u, n: s * .8 * .6, k: w ? 'i' : 'd', x: a == null, h: rnd(i), obs: a == null ? null : a - u }));
const by = (F, g) => { const o = []; for (let h = 5; h < 23; h += 2) { const v = F.filter(f => f.t >= h * 60 && f.t < h * 60 + 120 && !f.x).map(g); o.push(v.length > 4 ? Math.round(median(v)) : null); } return o; };
const Q = [.1, .2, .3, .4, .5, .6, .7, .8, .9], corr = (a, b) => { const I = a.map((v, i) => i).filter(i => a[i] != null && b[i] != null), m = x => I.reduce((s, i) => s + x[i], 0) / I.length, A = m(a), B = m(b); let p = 0, q = 0, r = 0; for (const i of I) { p += (a[i] - A) * (b[i] - B); q += (a[i] - A) ** 2; r += (b[i] - B) ** 2; } return p / Math.sqrt(q * r); };
const out = {}; for (const n of ['Sat', 'Sun', 'Mon']) for (const k of ['BRU', 'BER', 'LHR', 'AMS', 'FRA']) { if (!M[n]) continue; const ob = M[n][k].filter(x => x[1] != null).map(x => Math.max(0, x[1] - x[0])); let b = null;
  for (let p = 1; p <= 7; p += .1) { const F = day(n, k), r = run(F, { slow: () => p, ...FIX }), l = r.F.filter(f => !f.x).map(f => f.late), e = Q.reduce((s, q) => s + Math.abs(quant(ob, q) - quant(l, q)), 0) / 9; if (!b || e < b.e) b = { e, p, r, F, l }; }
  const o = by(b.F, f => f.obs), m = by(b.r.F, f => f.late); out[n + k] = { slow: +b.p.toFixed(1), err: +b.e.toFixed(0), obs: o, mod: m, r: +corr(o, m).toFixed(2), med: [Math.round(quant(ob, .5)), Math.round(quant(b.l, .5))] }; console.log(n, k, JSON.stringify(out[n + k])); }
fs.writeFileSync('fit.json', JSON.stringify(out));
