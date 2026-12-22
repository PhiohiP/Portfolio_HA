// The Bali day and the backups you can switch on. Used by the page and by the analysis.
import { run, median } from './model.js';
const rnd = i => { const x = Math.sin(i * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
export const FIX = { full: .85, spare: 1.2 }, SHARE = { i: .8, d: .6 }, NEEDS = { i: [0, 1], d: [0, 1] }; // share of passengers who use a desk, and how much of that work needs the system: the spread that fitted Brussels
export const flightsOf = (day, NEED = NEEDS) => day.flights.map(([t, k, pax, w], i) => ({ t, k, pax, w, n: pax * SHARE[k], h: NEED[k][0] + (NEED[k][1] - NEED[k][0]) * rnd(i), id: i }));
export const START = 300; // 05:00, before the first desks open
/* plan: slow, back (minute the system returns), and backups with the minute they start */
export const BACKUPS = [
  { id: 'lists', name: 'Offline passenger lists', note: 'Laptops halve the extra time, from 06:30.' },
  { id: 'early', name: 'Open desks an hour early', note: 'Passengers are told to come sooner.' },
  { id: 'crew', name: 'A quarter more desks', note: 'Off-duty staff called in, from 08:00.' },
  { id: 'phone', name: 'Hand luggage skips desks', note: 'One in five walks past, from 08:00.' },
  { id: 'cut', name: 'Cancel one flight in ten', note: 'On purpose, so the rest can leave.' }];
export function simulate(F0, p) {
  const on = p.on || {}, at = k => on[k] === true ? { lists: START + 90, crew: 480, phone: 480, early: START, cut: START }[k] : on[k] || 1e9, back = p.back ?? 1e9, L = at('lists'), C = at('crew'), H = at('phone'), E = at('early'), X = at('cut');
  const G = F0.map((f, i) => ({ ...f, n0: f.n, n: f.t - 150 > H ? f.n * .8 : f.n, early: f.t - 240 >= E - 60 && f.t < back + 180 ? (E < 1e9 ? 60 : 0) : 0, x: X < 1e9 && f.t > X + 120 && f.t < back + 60 && i % 10 == 4 })), o = { ...FIX, slow: m => p.down === false || m >= back ? 1 : m >= L ? 1 + (p.slow - 1) / 2 : p.slow, desks: m => m >= C && m < back + 180 ? .25 : 0 };
  const r = { i: run(G.filter(f => f.k == 'i'), o), d: run(G.filter(f => f.k == 'd'), o) }, A = [...r.i.F, ...r.d.F], live = A.filter(f => !f.x), pax = live.reduce((s, f) => s + f.pax, 0);
  let hrs = 0, two = 0, one = 0; for (const f of live) { hrs += f.late * f.pax / 60; if (f.late > 120) two += f.pax; if (f.late <= 60) one++; } return { r, F: A, typical: median(live.map(f => f.late)), hours: hrs, two, ontime: one, cancelled: A.length - live.length, lost: A.filter(f => f.x).reduce((s, f) => s + f.pax, 0), peak: Math.max(...r.i.line) + Math.max(...r.d.line), pax };
}
