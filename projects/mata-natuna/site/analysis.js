// Each analysis: one question, one chart, one line on what it shows and why it is drawn that way.
import { LAND } from './data.js';
import { TABLE, TORN, BUY, INC, RADAR, FIX, MC, VALID, COST } from './results.js';
import { PASS } from './vessels.js';
import { COV, ERR } from './grid.js';
import * as sim from './sim.js';
const $ = i => document.getElementById(i),
  S = sim.S,
  pct = x => Math.round(x * 100) + '%',
  usd = v => '$' + Math.round(v) + 'M';
export const ORB = [
    ['10-1', '1'],
    ['10-2', '2'],
    ['10-3', '3'],
    ['10-4', '4'],
    ['polar', 'Polar'],
  ],
  RF = [0, 1, 2, 3, 4, 6],
  SAR = [0, 2, 4, 6, 8, 12];
export const look = (o, r, a) => (TABLE.find(t => t[0] == o && t[1] == r && t[2] == a) || [0, 0, 0, 0, 0, 0, 0])[3],
  row = (o, r, a) => TABLE.find(t => t[0] == o && t[1] == r && t[2] == a),
  P = { s: 30, r: 15, l: 30, i: 1150 };
// same as cost.py, million USD over five years
export const cost = (o, r, a) =>
  ((r * P.r + a * P.s) * 1.15 + (o == 'polar' ? (r * 90 + a * 100) * 0.007 : Math.min(+o.slice(-1), Math.max(r, a)) * P.l)) *
  1.25;
const nam = o => (o == 'polar' ? 'polar orbit' : o.slice(-1) + (o == '10-1' ? ' plane' : ' planes') + ' at 10°'),
  cfg = (o, r, a) => [r && `${r} radio`, a && `${a} radar`].filter(Boolean).join(' + ') + ', ' + nam(o);
let q = 0.5,
  oth = 120,
  lim = 65,
  wv = 1,
  hl = 0,
  set = null;
export const onset = f => (set = f);
const ro = t => ($('ro').textContent = t || '');
const key = (c, t) => `<span><i style="background:${c}"></i>${t}</span>`,
  rng = (id, l, v, a, b, s, f) =>
    `<div><label for="${id}"><span class="s">${l}</span> <span id="${id}-o" style="float:right">${f(v)}</span></label><input type="range" id="${id}" min="${a}" max="${b}" step="${s}" value="${v}"></div>`;
const T = (x, y, t, a = 'start', e = '') => `<text x="${x}" y="${y}" text-anchor="${a}" ${e}>${t}</text>`,
  svg = (w, h, s) => `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="${$('aq').textContent}">${s}</svg>`;
const scale = v => {
  const a = [
      [12, 20, 25],
      [18, 62, 74],
      [89, 208, 230],
    ],
    i = v < 0.5 ? 0 : 1,
    f = (v - i * 0.5) * 2;
  return `rgb(${a[i].map((c, k) => Math.round(c + (a[i + 1][k] - c) * f))})`;
};
export const VIEWS = [
  {
    n: 'Coverage',
    h: 0.88,
    q: 'Sentinel-1 misses most of the study area',
    w: 'How many times Sentinel-1 photographed each patch of sea in 2017–2021. Almost all of the north has no images, and the catalogue still shows none by December 2026.',
    y: 'A map, because the answer is a place. Colour is image count, so the empty zone draws itself.',
    k: key('#59d0e6', '200 or more images') + key('#123e4a', 'Some images') + key('#5a1f1b', 'None'),
    draw(f, w, h) {
      f.innerHTML = '<canvas></canvas>';
      const c = f.firstChild,
        d = Math.min(2, devicePixelRatio || 1);
      c.width = w * d;
      c.height = h * d;
      const x = c.getContext('2d');
      x.scale(d, d);
      const k = Math.min((w - 90) / 7, (h - 34) / 5.5),
        ox = 50 + (w - 90 - k * 7) / 2,
        oy = 6,
        X = l => ox + (l - 104) * k,
        Y = l => oy + (8 - l) * k;
      x.save();
      x.beginPath();
      x.rect(X(104), Y(8), 7 * k, 5.5 * k);
      x.clip();
      for (let i = 0; i < 55; i++)
        for (let j = 0; j < 70; j++) {
          const v = COV[i][j];
          x.fillStyle = v ? scale(Math.min(1, 0.18 + v / 244)) : '#2b1412';
          x.fillRect(X(104 + j / 10), Y(2.6 + i / 10), k / 10 + 0.6, k / 10 + 0.6);
        }
      x.fillStyle = '#07090b';
      x.strokeStyle = '#94a2ab';
      x.lineWidth = 1;
      for (const r of LAND) {
        if (r[0] < 100 || r[0] > 116 || r[1] < -4 || r[1] > 13) continue;
        x.beginPath();
        for (let i = 0; i < r.length; i += 2) i ? x.lineTo(X(r[i]), Y(r[i + 1])) : x.moveTo(X(r[i]), Y(r[i + 1]));
        x.closePath();
        x.fill();
        x.stroke();
      }
      x.restore();
      x.strokeStyle = '#ff4f3f';
      x.lineWidth = 2;
      x.strokeRect(X(106), Y(7), 4 * k, 3 * k);
      x.font = '13px Geist,Arial';
      x.fillStyle = '#ff8a7e';
      x.fillText('Study area', X(106) + 8, Y(7) + 19);
      x.fillStyle = '#e9eef1';
      x.fillText('No images', X(107.4), Y(5.9));
      x.fillStyle = '#94a2ab';
      x.textAlign = 'center';
      for (let l = 104; l <= 111; l += k < 58 ? 2 : 1) x.fillText(l + '°E', X(l), Y(2.5) + 19);
      x.textAlign = 'right';
      for (let l = 3; l <= 8; l++) x.fillText(l + '°N', X(104) - 7, Y(l) + (l == 8 ? 12 : 5));
      c.onpointermove = e => {
        const b = c.getBoundingClientRect(),
          lo = 104 + (e.clientX - b.left - ox) / k,
          la = 8 - (e.clientY - b.top - oy) / k,
          v = (COV[Math.floor((la - 2.5) * 10 + 1e-6)] || [])[Math.floor((lo - 104) * 10 + 1e-6)];
        ro(v === undefined ? '' : `${la.toFixed(1)}°N ${lo.toFixed(1)}°E: ${v} images in five years`);
      };
      ro(`At 108°E: ${PASS[2][1] + PASS[2][2]} images at 5°N, 0 at 5.5°N, 2017 to 21 December 2026`);
    },
  },
  {
    n: 'Time gaps',
    q: 'A second orbital plane closes the daily blind hours',
    w: 'Three days of passes over the study area for the same 4 radio clusters and 2 radar satellites. The red bar is the longest time with no radio contact.',
    y: 'A timeline, because averages hide the problem. What matters is how long nobody is watching.',
    k: key('#59d0e6', 'Radio cluster in range') + key('#ffb43a', 'Radar pass') + key('#5a1f1b', 'Longest gap'),
    draw(f, w, h) {
      const L = w < 560 ? 80 : 112,
        H = 72,
        X = t => L + ((w - L - 12) * t) / H,
        R = ORB.map(([o, l]) => [o, l]),
        rh = (h - 34) / R.length,
        D = R.map(([o]) => sim.windows(o, 4, 2, H));
      let s = '';
      for (let t = 0; t <= H; t += 12)
        s +=
          `<line x1="${X(t)}" x2="${X(t)}" y1="0" y2="${h - 30}" stroke="#1b2329"/>` +
          (t % 24 == 0 || w > 560 ? T(X(t), h - 10, t + ' h', t == H ? 'end' : 'middle') : '');
      R.forEach(([o, l], i) => {
        const y = i * rh + rh * 0.18,
          b = rh * 0.5,
          d = D[i];
        let g = [0, 0],
          e = 0;
        for (const [a, z] of [...d.rf, [H, H]]) {
          if (a - e > g[1] - g[0]) g = [e, a];
          e = Math.max(e, z);
        }
        s += T(0, y + b * 0.5, o == 'polar' ? 'Polar' : l + (l == '1' ? ' plane' : ' planes'), 'start', 'style="fill:#e9eef1"');
        s += `<rect x="${X(g[0])}" y="${y}" width="${X(g[1]) - X(g[0])}" height="${b}" fill="#5a1f1b"/>`;
        for (const [a, z] of d.rf)
          s += `<rect x="${X(a)}" y="${y}" width="${Math.max(2, X(z) - X(a))}" height="${b}" fill="#59d0e6"/>`;
        for (const a of d.sar) s += `<rect x="${X(a) - 1}" y="${y + b + 3}" width="2.5" height="${rh * 0.16}" fill="#ffb43a"/>`;
        s += T(0, y + b * 0.5 + 18, (g[1] - g[0]).toFixed(1) + (w < 560 ? ' h' : ' h gap'), 'start', 'style="fill:#ff8a7e"');
      });
      f.innerHTML = svg(w, h, s);
      ro('Contact measured at the centre of the area, before any missed detections');
    },
  },
  {
    n: 'Radar',
    q: 'Small boats need a sharper, shallower radar view',
    w: 'Chance that one pass detects a boat, from sea clutter, sensor noise and hull echo. Hull echo is fitted to published Sentinel-1 detection rates. The first design used the wide scan; it misses most boats this size.',
    y: 'Curves against length, because the fleet here is small: half of the real detections are under 19 m.',
    k:
      key('#59d0e6', 'Two-beam strip, 60 km, 6 m (used here)') +
      key('#ffffff', 'Single strip, 30 km, 3 m') +
      key('#ff4f3f', 'Wide scan, 84 km, 15 m'),
    c: () =>
      rng('p-w', 'Wind', RADAR.wind[wv], 3, 11, 2, v => v + ' m/s') +
      rng('p-h', 'Hull echo against the fit', hl, -12, 0, 6, v => v + ' dB'),
    bind() {
      $('p-w').oninput = e => {
        wv = RADAR.wind.indexOf(+e.target.value);
        $('p-w-o').textContent = e.target.value + ' m/s';
        show(1);
      };
      $('p-h').oninput = e => {
        hl = +e.target.value;
        $('p-h-o').textContent = hl + ' dB';
        show(1);
      };
    },
    draw(f, w, h) {
      const L = 50,
        B = 44,
        N = RADAR.len,
        X = v => L + ((w - L - 24) * (v - 10)) / 30,
        Y = v => h - B - (h - B - 12) * v,
        C = RADAR.c[hl];
      let s = '';
      for (const v of [0, 0.25, 0.5, 0.75, 1])
        s +=
          `<line x1="${L}" x2="${w - 14}" y1="${Y(v)}" y2="${Y(v)}" stroke="#262626"/>` +
          T(L - 8, Y(v) + 5, v * 100 + '%', 'end');
      for (const v of [10, 15, 20, 25, 30, 35, 40]) s += T(X(v), h - B + 20, v + ' m', 'middle');
      s +=
        T(w - 14, h - 4, 'Vessel length', 'end') +
        `<line x1="${X(18.4)}" x2="${X(18.4)}" y1="${Y(1)}" y2="${Y(0)}" stroke="#8a8a8a" stroke-dasharray="4 5"/>` +
        T(X(18.4) + 8, Y(1) + 16, 'Median boat, 18 m');
      for (const [k, c] of [
        ['strip', '#ffffff'],
        ['scan', '#ff4f3f'],
        ['two', '#59d0e6'],
      ])
        s += `<polyline fill="none" stroke="${c}" stroke-width="${k == 'two' ? 3 : 2}" points="${C[k][wv].map((v, i) => X(N[i]) + ',' + Y(v)).join(' ')}"/>`;
      f.innerHTML = svg(w, h, s);
      const a = N.indexOf(18);
      ro(`An 18 m boat at ${RADAR.wind[wv]} m/s: two-beam strip ${pct(C.two[wv][a])}, wide scan ${pct(C.scan[wv][a])}`);
    },
  },
  {
    n: 'Radio fix',
    q: 'Radio position error grows fast near the horizon',
    w: 'Size of the 95% error ellipse for a three-satellite cluster 150 km across, against how far to the side the vessel lies. Timing errors are assumed.',
    y: 'Error against angle, because it sets how far each cluster can usefully look. That limit is an input to every coverage result.',
    k: key('#59d0e6', '300 ns timing error (used here)') + key('#ffffff', '100 ns') + key('#ff4f3f', '1,000 ns'),
    draw(f, w, h) {
      const L = 54,
        B = 44,
        mx = 20,
        X = v => L + ((w - L - 24) * (v - 5)) / 65,
        Y = v => h - B - ((h - B - 12) * Math.min(v, mx)) / mx;
      let s = `<clipPath id="cf"><rect x="0" y="12" width="${w}" height="${h - B - 12}"/></clipPath>`;
      for (const v of [0, 5, 10, 15, 20])
        s +=
          `<line x1="${L}" x2="${w - 14}" y1="${Y(v)}" y2="${Y(v)}" stroke="${v == 10 ? '#ffb43a' : '#262626'}" ${v == 10 ? 'stroke-dasharray="6 5"' : ''}/>` +
          T(L - 8, Y(v) + 5, v + ' km', 'end');
      s += T(L + 10, Y(10) - 9, 'Largest error accepted here', 'start', 'style="fill:#ffb43a"');
      for (const v of [10, 20, 30, 40, 50, 60, 70]) s += T(X(v), h - B + 20, v + '°', 'middle');
      s += T(w - 14, h - 4, 'Incidence angle', 'end');
      for (const [k, c] of [
        ['1000', '#ff4f3f'],
        ['100', '#ffffff'],
        ['300', '#59d0e6'],
      ]) {
        const e = FIX.e[k],
          p = [];
        for (let i = 0; i < e.length; i++) p.push([FIX.angle[i], e[i]]);
        s += `<polyline clip-path="url(#cf)" fill="none" stroke="${c}" stroke-width="${k == '300' ? 3 : 2}" points="${p.map(d => X(d[0]) + ',' + (h - B - ((h - B - 12) * d[1]) / mx)).join(' ')}"/>`;
      }
      f.innerHTML = svg(w, h, s);
      ro(`Error stays under 10 km out to ${FIX.usable['300']}°. A fix that is 3 h old can also drift 17 km at 3 knots.`);
    },
  },
  {
    n: 'Designs',
    q: 'At 10°, one orbital plane is not enough',
    w: 'Share of target vessels located within the last 3 hours, for every design, under the base assumptions. Select a cell to load it in the console.',
    y: 'A grid per orbit, so rows, columns and planes can be compared at one glance.',
    k: key('#59d0e6', '100% located') + key('#123e4a', '50%') + key('#0c1419', '0%'),
    draw(f, w, h) {
      const nc = w > 600 ? 3 : 2,
        nr = Math.ceil(5 / nc),
        gw = w / nc,
        gh = h / nr,
        c = Math.min((gw - 66) / 6, (gh - 66) / 6);
      let s = '';
      ORB.forEach(([o, l], n) => {
        const x0 = (n % nc) * gw + 40,
          y0 = Math.floor(n / nc) * gh + 28;
        s += T(
          x0,
          y0 - 10,
          o == 'polar' ? 'Polar orbit' : l + (l == '1' ? ' plane' : ' planes') + ' at 10°',
          'start',
          'style="fill:#e9eef1"',
        );
        RF.forEach((r, i) => {
          s += T(x0 - 9, y0 + (5 - i + 0.5) * c + 5, r, 'end');
          SAR.forEach((a, j) => {
            if (!i) s += T(x0 + (j + 0.5) * c, y0 + 6 * c + 17, a, 'middle');
            if (!r && !a) return;
            const v = look(o, r, a),
              me = S.o == o && S.r == r && S.a == a;
            s += `<g data-c="${o},${r},${a}" tabindex="0" role="button" aria-label="${cfg(o, r, a)}: ${pct(v)}" style="cursor:pointer"><rect x="${x0 + j * c + 1}" y="${y0 + (5 - i) * c + 1}" width="${c - 2}" height="${c - 2}" fill="${scale(v)}" ${me ? 'stroke="#fff" stroke-width="2.5"' : ''}/>${c >= 24 ? T(x0 + (j + 0.5) * c, y0 + (5 - i + 0.5) * c + 5, Math.round(v * 100), 'middle', `style="fill:${v > 0.76 ? '#04161b' : '#e6f3f7'};pointer-events:none"`) : ''}</g>`;
          });
        });
        if (!n)
          s += T(x0 + 6 * c + 8, y0 + 6 * c + 17, w > 560 ? 'radar' : '', 'start') + T(x0 - 32, y0 + 6 * c + 17, '', 'start');
      });
      f.innerHTML = svg(w, h, s);
      const at = e => e.target.closest('[data-c]'),
        tell = g => {
          const [o, r, a] = g.dataset.c.split(',');
          ro(
            `${cfg(o, +r, +a)}: ${pct(look(o, +r, +a))} of all targets, ${pct(row(o, +r, +a)[4])} of silent ones, ${usd(cost(o, +r, +a))}`,
          );
        };
      f.firstChild.onpointerover = e => {
        const g = at(e);
        if (g) tell(g);
      };
      const go = e => {
        const g = at(e);
        if (!g) return;
        const [o, r, a] = g.dataset.c.split(',');
        set(o, +r, +a);
        show();
        tell(g);
      };
      f.firstChild.onclick = go;
      f.firstChild.onkeydown = e => {
        if (e.key == 'Enter' || e.key == ' ') {
          e.preventDefault();
          go(e);
        }
      };
      ro('Rows: radio clusters. Columns: radar satellites.');
    },
  },
  {
    n: 'Orbit',
    q: 'Two planes keep working from 3° to 12°',
    w: 'The same 4 radio clusters and 2 radar satellites, flown at different inclinations. A single plane only catches up near 3°, and only if radio works out to 70°. The base case is 65°, where position error reaches about 10 km.',
    y: 'Two lines and one slider, because the best orbit depends on a sensor limit that is still an assumption.',
    k: key('#59d0e6', '2 planes') + key('#ffb43a', '1 plane') + key('#ffffff', 'Orbit used here, 10°'),
    c: () => rng('p-m', 'Farthest angle radio can hear', lim, 55, 70, 5, v => v + '°'),
    bind() {
      $('p-m').oninput = e => {
        lim = +e.target.value;
        $('p-m-o').textContent = lim + '°';
        show(1);
      };
    },
    draw(f, w, h) {
      const L = 50,
        B = 44,
        X = v => L + ((w - L - 24) * (v - 3)) / 12,
        Y = v => h - B - (h - B - 12) * v;
      let s = '';
      for (const v of [0, 0.2, 0.4, 0.6, 0.8, 1])
        s +=
          `<line x1="${L}" x2="${w - 14}" y1="${Y(v)}" y2="${Y(v)}" stroke="#262626"/>` +
          T(L - 8, Y(v) + 5, Math.round(v * 100) + '%', 'end');
      for (const v of w < 560 ? [3, 5, 8, 10, 15] : INC.i) s += T(X(v), h - B + 20, v + '°', 'middle');
      s +=
        T(w - 14, h - 4, 'Orbit inclination', 'end') +
        `<line x1="${X(10)}" x2="${X(10)}" y1="${Y(1)}" y2="${Y(0)}" stroke="#fff" stroke-dasharray="4 5"/>`;
      for (const [p, c] of [
        [1, '#ffb43a'],
        [2, '#59d0e6'],
      ]) {
        const d = INC.p[p][lim];
        s +=
          `<polyline fill="none" stroke="${c}" stroke-width="2.5" points="${d.map((v, i) => X(INC.i[i]) + ',' + Y(v)).join(' ')}"/>` +
          d.map((v, i) => `<circle cx="${X(INC.i[i])}" cy="${Y(v)}" r="4.5" fill="${c}"/>`).join('');
      }
      f.innerHTML = svg(w, h, s);
      const a = INC.i.indexOf(4),
        b = INC.i.indexOf(10);
      ro(`At ${lim}°: one plane at 4° locates ${pct(INC.p[1][lim][a])}, two planes at 10° locate ${pct(INC.p[2][lim][b])}`);
    },
  },
  {
    n: 'Cost',
    q: 'At 10°, two planes are the cheapest way past 75%',
    w:
      'Every design by cost and share located, best ones joined. Prices are assumed; varying them all puts this design at ' +
      usd(COST[0]) +
      ' to ' +
      usd(COST[2]) +
      '.',
    y: 'Points below the line cost more for less.',
    k: key('#ff4f3f', 'Your design') + key('#59d0e6', 'Best for the price') + key('#5f707d', 'Other designs'),
    c: () =>
      rng('p-s', 'Per radar satellite', P.s, 5, 75, 5, usd) +
      rng('p-r', 'Per radio cluster', P.r, 5, 50, 5, usd) +
      rng('p-l', 'Launch per 10° plane', P.l, 15, 75, 5, usd),
    bind() {
      for (const k of ['s', 'r', 'l'])
        $('p-' + k).oninput = e => {
          P[k] = +e.target.value;
          $(`p-${k}-o`).textContent = usd(P[k]);
          show(1);
          set();
        };
    },
    draw(f, w, h) {
      const L = 50,
        B = 44,
        p = TABLE.map(t => ({ o: t[0], r: t[1], a: t[2], y: t[3], c: cost(t[0], t[1], t[2]) })),
        mx = Math.max(...p.map(d => d.c)) * 1.04,
        X = v => L + ((w - L - 14) * v) / mx,
        Y = v => h - B - (h - B - 12) * v;
      let s = '';
      for (const v of [0, 0.25, 0.5, 0.75, 1])
        s +=
          `<line x1="${L}" x2="${w - 14}" y1="${Y(v)}" y2="${Y(v)}" stroke="${v == 0.75 ? '#5a5a5a' : '#262626'}"/>` +
          T(L - 8, Y(v) + 5, v * 100 + '%', 'end');
      const st = mx > 900 ? 300 : mx > 400 ? 200 : mx > 200 ? 100 : 50;
      for (let v = 0; v <= mx; v += st) if (X(v) < w - 40) s += T(X(v), h - B + 20, '$' + v + 'M', 'middle');
      s += T(w - 14, h - 4, 'Five-year cost', 'end');
      for (const d of p)
        s += `<circle cx="${X(d.c)}" cy="${Y(d.y)}" r="4" fill="${d.o == 'polar' ? 'none' : '#5f707d'}" stroke="${d.o == 'polar' ? '#5f707d' : 'none'}"/>`;
      let m = 0;
      const fr = [...p].sort((a, b) => a.c - b.c || b.y - a.y).filter(d => d.y > m && (m = d.y));
      s +=
        `<polyline fill="none" stroke="#59d0e6" stroke-width="2" points="${fr.map(d => X(d.c) + ',' + Y(d.y)).join(' ')}"/>` +
        fr.map(d => `<circle cx="${X(d.c)}" cy="${Y(d.y)}" r="4" fill="#59d0e6"/>`).join('');
      const e = p.find(d => d.o == S.o && d.r == S.r && d.a == S.a);
      if (e) s += `<circle cx="${X(e.c)}" cy="${Y(e.y)}" r="8" fill="#ff4f3f" stroke="#07090b" stroke-width="2"/>`;
      f.innerHTML = svg(w, h, s);
      const b = p.filter(d => d.y >= 0.75).sort((a, b) => a.c - b.c)[0];
      const bs = p.filter(d => d.y >= 0.75 && d.a).sort((a, b) => a.c - b.c)[0];
      ro(
        `Cheapest above 75%: ${cfg(b.o, b.r, b.a)}, ${usd(b.c)}.` +
          (b.a ? '' : ` It cannot see a silent vessel. With radar: ${cfg(bs.o, bs.r, bs.a)}, ${usd(bs.c)}.`),
      );
      $('aq').textContent =
        b.o == '10-2'
          ? 'At 10°, two planes are the cheapest way past 75%'
          : `At these prices, the cheapest way past 75% is ${nam(b.o)}`;
    },
  },
  {
    n: 'Buy or own',
    q: 'To see small boats, owning radar beats buying images',
    w: 'Share of silent vessels located within 3 hours, against five-year radar cost. Buying uses 3 m strips from the 43 ICEYE satellites already in orbit. Own cost leaves out the launch, shared with radio.',
    y: 'Two lines on one cost axis, so the gap is the price of not owning. Radio is left out: no public price was found.',
    k: key('#ffb43a', 'Own radar at 10°') + key('#ffffff', 'Buy images from ICEYE'),
    c: () =>
      rng('p-i', 'Price per scene', P.i, 100, 1500, 50, v => '$' + v.toLocaleString('en-US')) +
      rng('p-s', 'Per radar satellite', P.s, 5, 75, 5, usd),
    bind() {
      $('p-i').oninput = e => {
        P.i = +e.target.value;
        $('p-i-o').textContent = '$' + P.i.toLocaleString('en-US');
        show(1);
      };
      $('p-s').oninput = e => {
        P.s = +e.target.value;
        $('p-s-o').textContent = usd(P.s);
        show(1);
        set();
      };
    },
    draw(f, w, h) {
      const L = 50,
        B = 44,
        own = [[0, 0], ...[2, 4, 6, 8, 12].map(a => [a * P.s * 1.15 * 1.25, row('10-2', 0, a)[4], a])],
        buy = [[0, 0], ...BUY.strip.map(([n, s, k]) => [(n * k * P.i * 1826) / 1e6, s, n])],
        mx = Math.max(300, Math.min(600, Math.max(own[5][0], buy[buy.length - 1][0]) * 1.05)),
        X = v => L + ((w - L - 26) * v) / mx,
        Y = v => h - B - ((h - B - 14) * v) / 0.5;
      let s = '<clipPath id="cb"><rect x="0" y="0" width="' + w + '" height="' + (h - B + 2) + '"/></clipPath>';
      for (const v of [0, 0.1, 0.2, 0.3, 0.4])
        s +=
          `<line x1="${L}" x2="${w - 14}" y1="${Y(v)}" y2="${Y(v)}" stroke="#262626"/>` +
          T(L - 8, Y(v) + 5, Math.round(v * 100) + '%', 'end');
      for (let v = 0; v <= mx; v += w < 560 ? 200 : 100) s += T(X(v), h - B + 20, '$' + v + 'M', 'middle');
      s += T(w - 14, h - 4, 'Five-year radar cost', 'end');
      for (const [D, c, u] of [
        [own, '#ffb43a', ' satellites'],
        [buy, '#ffffff', ' strips a day'],
      ]) {
        const V = D.filter(d => d[0] <= mx);
        s +=
          `<polyline clip-path="url(#cb)" fill="none" stroke="${c}" stroke-width="2" points="${V.map(d => X(d[0]) + ',' + Y(d[1])).join(' ')}"/>` +
          V.slice(1)
            .map(d => `<circle cx="${X(d[0])}" cy="${Y(d[1])}" r="4.5" fill="${c}"/>`)
            .join('');
        const pick = V.filter(d => (D == own ? d[2] == 8 || d[2] == 4 : d[2] == 8 || d[2] == 24));
        for (const d of pick)
          s +=
            D == own
              ? T(X(d[0]) - 10, Y(d[1]) - 10, d[2] + u, 'end', `style="fill:${c}"`)
              : T(X(d[0]) + 10, Y(d[1]) + 20, d[2] + u, 'start', `style="fill:${c}"`);
      }
      f.innerHTML = svg(w, h, s);
      const at = D => {
          for (let i = 1; i < D.length; i++)
            if (D[i][1] >= 0.1) return D[i - 1][0] + ((D[i][0] - D[i - 1][0]) * (0.1 - D[i - 1][1])) / (D[i][1] - D[i - 1][1]);
        },
        a = at(own),
        b = at(buy);
      $('aq').textContent =
        b / a < 0.85
          ? 'At these prices, buying images is cheaper than owning radar'
          : b / a > 1.18
            ? 'To see small boats, owning radar beats buying images'
            : 'At these prices, buying and owning cost about the same';
      ro(`To locate 10% of silent vessels: own ${usd(a)}, buy ${usd(b)}`);
    },
  },
  {
    n: 'What if',
    q: 'The result depends most on whether vessels transmit',
    w:
      'The proposed design with one assumption changed at a time. With every assumption drawn at random at once, nine in ten runs land between ' +
      pct(MC[0]) +
      ' and ' +
      pct(MC[4]) +
      '.',
    y: 'Bars from a shared baseline, sorted, so the assumption worth measuring first is at the top.',
    k: key('#ff4f3f', 'Weaker assumption') + key('#59d0e6', 'Stronger assumption'),
    draw(f, w, h) {
      const N = {
          emit: ['Vessels that transmit', '50%', '95%'],
          p_radio: ['Radio detection per pass', '50%', '90%'],
          delay_min: ['Data delay', '90 min', '15 min'],
          hull_shift: ['Radar echo of the hull', '−6 dB', '+4 dB'],
          reach: ['Farthest radio angle', '55°', '70°'],
          wind_scale: ['Wind', '× 1.3', '× 0.8'],
        },
        b = row('10-2', 4, 2)[3],
        D = [...TORN].sort((x, y) => y[2] - y[1] - (x[2] - x[1])),
        B = 40,
        L = 46,
        Q = 46,
        X = v => L + ((w - L - Q) * (v - 0.4)) / 0.6,
        rh = (h - B) / D.length;
      let s = '';
      for (const v of [0.4, 0.6, 0.8, 1])
        s +=
          `<line x1="${X(v)}" x2="${X(v)}" y1="0" y2="${h - B + 4}" stroke="#262626"/>` +
          T(X(v), h - B + 24, Math.round(v * 100) + '%', 'middle');
      D.forEach(([k, lo, hi], i) => {
        const y = i * rh + rh * 0.46,
          t = Math.min(30, rh * 0.36);
        s +=
          T(X(0.4) + 8, i * rh + rh * 0.3, N[k][0], 'start', 'style="fill:#fff;font-size:15px"') +
          `<rect x="${X(lo)}" y="${y}" width="${X(b) - X(lo)}" height="${t}" fill="#ff4f3f"/><rect x="${X(b)}" y="${y}" width="${X(hi) - X(b)}" height="${t}" fill="#59d0e6"/>` +
          T(X(lo) - 8, y + t / 2 + 5, N[k][1], 'end') +
          T(X(hi) + 8, y + t / 2 + 5, N[k][2], 'start');
      });
      s += `<line x1="${X(b)}" x2="${X(b)}" y1="0" y2="${h - B}" stroke="#fff"/>`;
      f.innerHTML = svg(w, h, s);
      ro(`White line: base case, ${pct(b)} of target vessels located within 3 h`);
    },
  },
  {
    n: 'Alerts',
    q: 'Fewer shared trackers, more boats to check',
    w: 'A what-if, not a result. Each dot is a vessel the satellites see: 48 targets and an assumed number of other boats. Matching boats to their AIS or VMS removes them from the list.',
    y: 'Dots, one per vessel, so a percentage turns into boats somebody has to check.',
    k: key('#ff4f3f', 'Target, alert') + key('#e9eef1', 'Other boat, alert') + key('#1f5a3a', 'Other boat, matched'),
    c: () =>
      rng('p-q', 'Other boats sharing a tracker', q * 100, 0, 100, 5, v => v + '%') +
      rng('p-o', 'Other boats in the area', oth, 20, 300, 10, v => v),
    bind() {
      $('p-q').oninput = e => {
        q = e.target.value / 100;
        $('p-q-o').textContent = pct(q);
        show(1);
      };
      $('p-o').oninput = e => {
        oth = +e.target.value;
        $('p-o-o').textContent = oth;
        show(1);
      };
    },
    draw(f, w, h) {
      const l = Math.round(oth * (1 - q)),
        n = 48 + oth;
      const nc = Math.max(1, Math.round(Math.sqrt((n * w) / h))),
        nr = Math.ceil(n / nc),
        g = Math.min(w / nc, h / nr);
      let s = '';
      for (let i = 0; i < n; i++)
        s += `<circle cx="${((i % nc) + 0.5) * g}" cy="${(Math.floor(i / nc) + 0.5) * g}" r="${g * 0.33}" fill="${i < 48 ? '#ff4f3f' : i < 48 + l ? '#e9eef1' : '#1f5a3a'}"/>`;
      f.innerHTML = svg(w, h, s);
      ro(`${l + 48} alerts, ${l} of them other boats (${pct(l / (l + 48))})`);
    },
  },
  {
    n: 'Model check',
    q: 'The orbit model drifts less than 60 km in ten days',
    w: 'Ground distance between this model and SGP4, the standard satellite propagator, for three inclinations.',
    y: 'Error against time, because a model is only useful while its error stays small. The coverage runs last 15 days, so expect about 85 km by their end.',
    k: key('#59d0e6', '10° orbit, used here') + key('#94a2ab', '53° orbit') + key('#5f707d', 'Polar orbit'),
    draw(f, w, h) {
      const L = 62,
        B = 44,
        X = v => L + ((w - L - 60) * v) / 10,
        Y = v => h - B - ((h - B - 14) * v) / 110;
      let s = '';
      for (const v of [0, 25, 50, 75, 100])
        s +=
          `<line x1="${L}" x2="${w - 14}" y1="${Y(v)}" y2="${Y(v)}" stroke="${v == 100 ? '#ffb43a' : '#1b2329'}" ${v == 100 ? 'stroke-dasharray="6 5"' : ''}/>` +
          T(L - 8, Y(v) + 5, v + ' km', 'end');
      s += T(L + 10, Y(100) + 20, '100 km, for scale', 'start', 'style="fill:#ffb43a"');
      for (let v = 0; v <= 10; v += w < 560 ? 5 : 2) s += T(X(v), h - B + 20, 'day ' + v, 'middle');
      for (const [k, c] of [
        ['97.5', '#5f707d'],
        ['53', '#94a2ab'],
        ['10', '#59d0e6'],
      ]) {
        const e = ERR[k];
        s +=
          `<polyline fill="none" stroke="${c}" stroke-width="2.5" points="${e.map((v, i) => X(i * 0.25) + ',' + Y(v)).join(' ')}"/>` +
          T(
            X(10) + 7,
            Y(e[e.length - 1]) + (k == '53' ? 14 : k == '97.5' ? -1 : 5),
            Math.round(e[e.length - 1]) + ' km',
            'start',
            `style="fill:${c}"`,
          );
      }
      f.innerHTML = svg(w, h, s);
      ro(
        `Against real scenes: Sentinel-1D passes up to ${Math.round(VALID[2][0])} days away were predicted within ${Math.ceil(Math.max(...VALID.slice(0, 3).map(v => Math.abs(v[1]))))} s of the scene centre`,
      );
    },
  },
];
const fillR = () =>
  document
    .querySelectorAll('input[type=range]')
    .forEach(e => e.style.setProperty('--p', ((e.value - e.min) / (e.max - e.min)) * 100 + '%'));
addEventListener('input', fillR, true);
let cur = 0;
export function show(keep) {
  const v = VIEWS[cur],
    f = $('fig');
  f.style.cssText = v.h && innerWidth <= 900 ? `min-height:0;height:${f.clientWidth * v.h}px` : '';
  if (!keep) {
    $('aq').textContent = v.q;
    $('aw').textContent = v.w;
    $('ay').textContent = v.y;
    $('ak').innerHTML = v.k;
    $('ctl').innerHTML = v.c ? v.c() : '';
    v.bind && v.bind();
    fillR();
    for (const b of $('arail').children) if (b.dataset) b.setAttribute('aria-pressed', b.dataset.i == cur);
  }
  const w = f.clientWidth,
    h = f.clientHeight;
  if (w && h) v.draw(f, w, h);
}
$('arail').innerHTML = VIEWS.map((v, i) => `<button data-i="${i}">${v.n}</button>`).join('');
$('arail').onclick = e => {
  const b = e.target.closest('button');
  if (b) {
    cur = +b.dataset.i;
    show();
    b.scrollIntoView({ block: 'nearest', inline: 'center' });
  }
};
let lw = 0,
  lh = 0;
const roA = new ResizeObserver(() => {
  const f = $('fig');
  if (f.clientWidth != lw || f.clientHeight != lh) {
    lw = f.clientWidth;
    lh = f.clientHeight;
    show(1);
  }
});
roA.observe($('fig'));
