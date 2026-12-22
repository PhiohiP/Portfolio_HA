import * as sim from './sim.js';
import { ORB, RF, SAR, look, row, cost, onset, show as chart } from './analysis.js';
const $ = i => document.getElementById(i),
  S = sim.S,
  all = (q, r = document) => [...r.querySelectorAll(q)],
  press = (els, f) => els.forEach(b => b.setAttribute('aria-pressed', !!f(b)));
const clock = () => ($('utc').textContent = new Date().toISOString().slice(0, 19).replace('T', ' ') + ' UTC');
clock();
setInterval(clock, 1000);
let G = null,
  cur = 'live',
  sub = 'sea';
sim.reset();
// ---------- tabs ----------
const TAB = ['console', 'analysis', 'sources'];
function tab(t) {
  for (const k of TAB) {
    $(k).hidden = k != t;
    $('tb-' + k).setAttribute('aria-selected', k == t);
    $('tb-' + k).tabIndex = k == t ? 0 : -1;
  }
  if (t == 'analysis') chart();
}
TAB.forEach((k, i) => {
  $('tb-' + k).onclick = () => {
    location.hash = k;
  };
  $('tb-' + k).onkeydown = e => {
    const d = e.key == 'ArrowRight' ? 1 : e.key == 'ArrowLeft' ? -1 : 0;
    if (d) {
      const n = TAB[(i + d + 3) % 3];
      location.hash = n;
      $('tb-' + n).focus();
    }
  };
});
const route = () => {
  const h = location.hash.slice(1);
  tab(TAB.includes(h) ? h : 'console');
};
addEventListener('hashchange', route);
// ---------- constellation controls ----------
function figures() {
  press(all('#o button'), b => b.dataset.v == S.o);
  press(all('#r button'), b => b.dataset.v == S.r);
  press(all('#a button'), b => b.dataset.v == S.a);
  $('v1').textContent = Math.round(look(S.o, S.r, S.a) * 100) + '%';
  $('v2').textContent = '$' + Math.round(cost(S.o, S.r, S.a)) + 'M';
  $('v3').textContent = S.r * 3 + S.a;
  const q = row(S.o, S.r, S.a);
  $('v4').textContent = Math.round(q[5] * 100) + '–' + Math.round(q[6] * 100) + '%';
  $('v5').textContent = Math.round(q[4] * 100) + '%';
}
function apply(o, r, a) {
  if (o !== undefined) {
    Object.assign(S, { o, r, a });
    sim.reset();
    G && G.fill();
    if (G && (cur == 'cons' || cur == 'natuna')) G.mode(cur);
  }
  figures();
  title();
}
onset(apply);
for (const [id, L] of [
  ['o', ORB],
  ['r', RF.map(v => [v, v])],
  ['a', SAR.map(v => [v, v])],
]) {
  $(id).innerHTML = L.map(([v, l]) => `<button data-v="${v}">${l}</button>`).join('');
  $(id).onclick = e => {
    const b = e.target.closest('button');
    if (!b) return;
    const n = { o: S.o, r: S.r, a: S.a };
    n[id] = id == 'o' ? b.dataset.v : +b.dataset.v;
    if (!n.r && !n.a) n[id == 'r' ? 'a' : 'r'] = 2;
    apply(n.o, n.r, n.a);
  };
}
figures();
// ---------- modes ----------
const key = (c, t) => `<span><i style="background:${c}"></i>${t}</span>`;
const HEAD = {
  live: ['141 satellites, right now', 'Real radar and radio satellites, placed where they are this second.'],
  ships: ['Five years of real detections', 'Red has no AIS match. Sentinel-1 never imaged the blue area.'],
  natuna: ['168 simulated vessels', 'Select one to see it up close.'],
  sar: ['Radar satellite', 'Images the sea at night and through cloud.'],
  rf: ['Radio satellite', 'Finds vessels by the signals they send.'],
};
let hold = 'sar';
const head = (a, b) => {
  if ($('ht').textContent != a) {
    $('ht').textContent = a;
    $('hp').textContent = b;
  }
};
function title() {
  if (cur == 'cons') {
    const p =
      S.o == 'polar'
        ? 'Polar orbit'
        : S.o.slice(-1) == 1
          ? 'One plane'
          : ['', '', 'Two', 'Three', 'Four'][S.o.slice(-1)] + ' planes';
    head(`${p}, ${S.r * 3 + S.a} spacecraft`, 'Blue circles hear radio. Amber strips are radar images. Models enlarged.');
  } else if (cur != 'sea') head(...HEAD[cur == 'bay' ? hold : cur]);
}
function mode(m) {
  cur = m;
  if (m == 'sea') head('First, listen for radio', 'Three satellites locate every vessel that transmits.');
  title();
  const side = m == 'sea' || m == 'natuna';
  press(all('#rail button'), b => b.dataset.m == m || (b.dataset.m == 'sea' && side));
  for (const p of all('.insp [data-p]')) p.hidden = !p.dataset.p.split(' ').includes(m);
  $('sub').hidden = !side;
  $('sub').style.display = side ? 'flex' : 'none';
  press(all('#sub button'), b => b.dataset.v == m);
  $('crf').style.display = m == 'bay' ? 'flex' : 'none';
  $('tl').hidden = m != 'sea';
  $('play').hidden = !(side || m == 'cons');
  $('zz').style.display = m == 'sea' || m == 'bay' ? 'none' : 'flex';
  $('k-cons').innerHTML =
    m == 'cons'
      ? key('#59d0e6', 'Radio range') + key('#ffb43a', 'Radar image strip')
      : key('#ff4f3f', 'Target, located within 3 h') +
        key('#7a3a34', 'Target, position unknown') +
        key('#6f8797', 'Other boat') +
        key('#ffffff', 'Real event: two vessels seized');
  G && G.mode(m);
}
$('rail').onclick = e => {
  const b = e.target.closest('button');
  if (b) b.scrollIntoView({ block: 'nearest', inline: 'center' });
  if (b) mode(b.dataset.m == 'sea' ? sub : b.dataset.m);
};
$('sub').onclick = e => {
  const v = e.target.dataset.v;
  if (v) mode((sub = v));
};
const SPEC = {
  sar: [
    'Radar satellite',
    [
      ['Job', 'Images the sea at night and through cloud'],
      ['Antenna', '5 flat panels, 3.4 × 0.74 m'],
      ['Image', '60 km wide, 6 m detail, two beams at 30–45°'],
      ['Power', '4 solar panels, 5.0 m span'],
      ['Mass', 'About 100 kg'],
    ],
  ],
  rf: [
    'Radio satellite',
    [
      ['Job', 'Finds vessels by their radio and radar'],
      ['Antennas', '4 rods and 4 flat patches'],
      ['Formation', '3 satellites per cluster to fix a position'],
      ['Range', 'About 940 km around the ground point'],
      ['Accuracy', 'About 2–9 km, worse near the edge'],
      ['Mass', 'About 30 kg each'],
    ],
  ],
};
function craft(n) {
  hold = n;
  title();
  press(all('#crf button'), b => b.dataset.h == n);
  $('bt').textContent = SPEC[n][0];
  $('spec').innerHTML = SPEC[n][1].map(([a, b]) => `<dt>${a}</dt><dd>${b}</dd>`).join('');
  G && G.craft(n);
}
craft('sar');
$('crf').onclick = e => {
  const h = e.target.dataset.h;
  if (h) craft(h);
};
mode('live');
route();
try {
  G = await import('./scene.js');
  $('pick').innerHTML = G.names.map(n => `<option>${n}</option>`).join('');
  $('pick').onchange = e => G.select(e.target.value);
  const nr = G.count('sar') + G.count('opt'),
    nf = G.count('rf'),
    na = G.count('ais');
  HEAD.live[0] = nr + nf + na + ' satellites, right now';
  title();
  $('k-live').innerHTML =
    key('#e8eef3', `${nr} radar and optical`) +
    key('#59d0e6', `${nf} radio listeners`) +
    key('#ff4f3f', `${na} Indonesian (LAPAN)`);
  $('zm').onclick = () => G.zoom(1.12);
  $('zi').onclick = () => G.zoom(0.89);
  const lab = () => ($('play').textContent = G.st.run ? 'Pause' : 'Play');
  $('play').onclick = () => {
    G.st.run = !G.st.run;
    lab();
  };
  lab();
  const M = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
    mon = () => {
      const m = +$('mo').value,
        [a, f, d] = G.month(m),
        n = x => x.toLocaleString('en-US');
      $('mt').textContent = m == 60 ? '2017–2021' : M[m % 12] + ' ' + (2017 + Math.floor(m / 12));
      $('n-a').textContent = n(a);
      $('n-f').textContent = n(f);
      $('b-d').style.width = f ? (d / f) * 100 + '%' : 0;
      $('b-m').style.width = f ? ((f - d) / f) * 100 + '%' : 0;
      $('n-d').textContent = f ? `${n(d)} (${Math.round((d / f) * 100)}%) have no AIS match` : 'None this month';
    };
  $('mo').oninput = mon;
  const F = G.scan.FLEET;
  $('ct').tBodies[0].innerHTML = F.map(
    (s, i) => `<tr><td><button data-i="${i}">${s.n}</button></td><td><i></i></td><td><i></i></td><td><i></i></td></tr>`,
  ).join('');
  $('ct').onclick = e => {
    const b = e.target.closest('button');
    if (b) {
      const s = F[b.dataset.i];
      G.scan.focus(G.scan.api.focused == s ? null : s);
    }
  };
  let last = '';
  const cells = [...$('ct').tBodies[0].rows].map(r => all('i', r));
  $('tt').oninput = e => {
    G.st.run = false;
    lab();
    G.scan.set(+e.target.value);
  };
  G.st.tick = A => {
    const T = Math.min(A.T, G.scan.DUR);
    if (document.activeElement != $('tt') || G.st.run) $('tt').value = T;
    $('tt').style.setProperty('--p', (T / 30) * 100 + '%');
    A.image($('sar'));
    const q = F.map(A.state),
      k = T.toFixed(0) + q.map(s => +s.rf + '' + +s.sar + +s.id).join('') + (A.focused ? A.focused.n : '');
    if (k == last) return;
    last = k;
    head(
      ...(A.focused
        ? [A.focused.n, A.focused.ais ? 'Matched to AIS or VMS.' : 'No AIS or VMS. It may be exempt, faulty or non-compliant.']
        : T < 10
          ? ['First, listen for radio', 'Three satellites locate every vessel that transmits.']
          : T < 20
            ? ['Then, sweep with radar', 'It can find silent vessels too, but misses some small ones.']
            : ['Last, check the trackers', 'Green matches an AIS or VMS record. Red needs a human to check.']),
    );
    q.forEach((s, i) => {
      const c = (e, v) => {
        e.style.background = v || 'none';
        e.style.borderColor = v || '#46545e';
      };
      c(cells[i][0], s.rf && '#59d0e6');
      c(cells[i][1], s.sar && '#ffb43a');
      c(cells[i][2], s.id && (F[i].ais ? '#5fd38a' : '#ff4f3f'));
    });
    const n = x => q.filter(s => s[x]).length,
      al = F.filter((s, i) => q[i].id && !s.ais);
    const t =
      T < 10
        ? `Radio hears ${n('rf')} of 7. Trawler C stays silent.`
        : T < 20
          ? `Radar finds ${n('sar')} of 7. In reality it misses some boats this small.`
          : al.length < 4
            ? `${al.length} without a match so far.`
            : '4 alerts. An alert is a question, not proof of an offence.';
    if ($('sm').textContent != t) $('sm').textContent = t;
  };
  G.st.pick = s => {
    sub = 'sea';
    mode('sea');
    G.scan.set(G.scan.DUR);
    G.st.run = false;
    lab();
    G.scan.focus(F[s.f ? (s.loud ? 0 : 2) : 3]);
  };
  G.start();
  mon();
  mode(cur);
  G.ready.then(() => mode(cur));
  window.__m = (m, t, f) => {
    mode(m);
    if (t !== undefined) G.scan.set(t);
    G.scan.focus(f === undefined ? null : F[f]);
  };
} catch (e) {
  console.error(e);
  $('load').hidden = false;
  $('load').textContent = '3D view is not available on this device. The Analysis tab still works.';
}
