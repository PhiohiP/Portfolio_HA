// How a check-in outage turns into late departures. The analysis (node) and the page run this same file.
// Every flight has its own desks, sized for a normal day. When the shared system is down, work that depends on it takes `slow` times as long.
// A flight leaves once its last desk passenger is through, plus the time to reach the gate and board. Desks still busy with a late flight are not free for the next one.
export const NORMAL = { full: .75, close: 40, spare: 1.1, off: 0, end: 1e9 };
const PEAK = { i: [210, 150, 60], d: [150, 95, 45] }, OPEN = { i: 180, d: 130 }; // passengers reach the hall: first, most, last (minutes before departure)
const shape = k => { const [a, p, b] = PEAK[k], w = []; for (let m = a; m > b; m--) w.push(m > p ? (a - m + .5) / (a - p) : (m - b - .5) / (p - b)); const s = w.reduce((x, y) => x + y, 0); let c = 0; return w.map(v => c += v / s); };
export const CUM = { i: shape('i'), d: shape('d') };
/* flights: { t planned minute, n desk passengers, n0 desk passengers the roster was made for, k 'i'|'d', h share of desk work that needs the shared system (0..1), x cancelled }
   slow(minute) how many times longer that work takes; desks(minute) extra desks as a share of the hall; early, or f.early: minutes the desks open sooner
   returns for each flight: dep, late, and out[] = passengers served by each minute from `from` */
export function run(flights, opt = {}) {
  const o = { ...NORMAL, slow: () => 1, desks: () => 0, early: 0, ...opt }, F = flights.map((f, i) => ({ ...f, i })).sort((a, b) => a.t - b.t), A = F.filter(f => !f.x);
  for (const f of F) { f.c = (f.n0 ?? f.n) / ((OPEN[f.k] - o.close) * o.full); const e = f.early ?? o.early; f.open = f.t - OPEN[f.k] - e; f.from = Math.floor(f.t - PEAK[f.k][0] - e); f.in = f.done0 = 0; f.out = []; f.done = null; }
  const t0 = Math.min(...F.map(f => f.from)), t1 = F[F.length - 1].t + 1500, use = new Float64Array(t1 - t0 + 1); for (const f of F) for (let m = Math.floor(f.t - OPEN[f.k]); m < f.t - o.close; m++) use[m - t0] += f.c;
  const hall = Math.max(...use) * o.spare, line = new Float32Array(t1 - t0 + 1); let left = A.length, lo = 0, hi = 0;
  for (let m = t0; m < t1 && left; m++) {
    const s = o.slow(m); let free = hall * (1 + o.desks(m)), wait = 0; while (hi < A.length && A[hi].t - 400 <= m) hi++; while (lo < hi && A[lo].done != null) lo++; const now = A.slice(lo, hi), act = []; for (const f of now) { if (f.done != null) continue; if (f.from > m) continue; const j = m - f.from, C = CUM[f.k]; f.in = f.n * C[Math.min(j, C.length - 1)]; if (m >= f.open) act.push(f); }
    for (const f of act) { f.use = Math.min(f.c * (1 + o.desks(m)), free); free -= f.use; }
    for (const f of act) if (free > 0 && (m > f.t - 70 || o.desks(m) > 0)) { const e = Math.min(f.c * .5, free); f.use += e; free -= e; } // spare desks go to the flight that leaves next
    for (const f of now) { if (f.done != null || f.from > m) continue; const r = m >= f.open ? f.use / (1 - f.h + f.h * s) : 0; f.done0 = Math.min(f.in, f.done0 + r); f.out.push(f.done0); wait += f.in - f.done0; if (f.done0 >= f.n * .985 && m - f.from >= CUM[f.k].length * .97) { f.done = m; left--; } }
    line[m - t0] = wait;
  }
  for (const f of F) { f.dep = f.x ? null : Math.max(f.t, (f.done ?? t1) + o.close); f.late = f.x ? null : f.dep - f.t; }
  return { F, line, t0, hall };
}
export const median = a => { const s = [...a].sort((x, y) => x - y), n = s.length; return n ? (s[(n - 1) >> 1] + s[n >> 1]) / 2 : NaN; };
export const quant = (a, q) => { const s = [...a].sort((x, y) => x - y); return s[Math.min(s.length - 1, Math.floor(q * s.length))]; };
