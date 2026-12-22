import { THREE, VE, terrain, furniture, sky, Rings, Rig, geo } from './view.js';
import { Traffic, load, pos, GOOD, POOR, SILENT } from './traffic.js';
import { Game, rank } from './atc.js';
import { Story } from './story.js';
import { findings } from './findings.js';
import * as sound from './sound.js';

const $ = i => document.getElementById(i), body = document.body, W = () => innerWidth, H = () => innerHeight, tall = () => W() < H();
const small = Math.min(W(), H()) < 700, calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const nice = d => `${+d.slice(8)} ${MON[d.slice(5, 7) - 1].slice(0, 3)}`, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), smooth = (a, b, v) => { v = clamp((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v); };
const clock = s => { s = ((s % 86400) + 86400) % 86400; return `${String(s / 3600 | 0).padStart(2, '0')}:${String(s / 60 % 60 | 0).padStart(2, '0')}`; };
const idx = await (await fetch('flights/index.json')).json(), DAYS = idx.days, OPEN = DAYS.findIndex(d => d.day == '2026-04-08');

let r; try { r = new THREE.WebGLRenderer({ canvas: $('c'), antialias: !small, powerPreference: 'high-performance' }); } catch { body.classList.add('flat'); $('load').textContent = 'This browser has 3D graphics switched off. The findings still work.'; }
let mode = 'replay', D, A, B, T = 0, play = true, speed = 60, cmp = false, ride = null, busy = false, story = null, foot = 0, cap = Math.min(devicePixelRatio, small ? 1.75 : 2);
const HOME = () => ({ c: tall() ? [6, 2, 0] : [6, 3, 2], a: .35, e: tall() ? .5 : .38, d: tall() ? 128 : 105 });

/* ---- the stage ---- */
const cam = new THREE.PerspectiveCamera(38, 1, .05, 700), scene = new THREE.Scene();
let circles, ter, rig, dome, lights, rings, drop, way, shade, game;
if (r) {
  r.outputColorSpace = THREE.LinearSRGBColorSpace; r.setClearColor(0x020407); r.autoClear = false;
  ter = await terrain(small); rig = new Rig(cam, $('c')); dome = sky(); const f = furniture(); lights = f.lights; circles = f.circles; rings = new Rings(scene); scene.add(dome.o, ter.mesh, f.g); rig.go(HOME()); rig.snap();
  const line = o => { const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3()]), new THREE.LineBasicMaterial({ color: 0xdcecf7, transparent: true, opacity: o, depthWrite: false })); l.visible = false; l.frustumCulled = false; scene.add(l); return l; };
  drop = line(.45); way = line(.28); shade = line(.22); // aircraft to ground, the route ahead, the route on the ground
  game = new Game(scene, { say: t => { $('say').textContent = t; }, labels: atcLabels, done: gameOver, sound: (n, p) => { sound.play(n); if (n == 'land') rings.add(p[0], 3, p[1], false, 26); }, hud: h => { $('score').textContent = h.hard ? `${h.landed} landed` : `${h.landed} of ${h.total} landed`; $('lives').className = h.lives < 3 ? 'r' : ''; $('lives').textContent = h.hard ? `${h.lives} ${h.lives == 1 ? 'mistake' : 'mistakes'} left${h.streak > 1 ? `, ${h.streak} clean in a row` : ''}` : ''; } });
}
const LAB = [['Soekarno-Hatta', ...geo(-6.1256, 106.6559), .3, 1], ['Jakarta', ...geo(-6.21, 106.845), .4], ['Bandung', ...geo(-6.914, 107.61), 4], ['Mount Salak', ...geo(-6.717, 106.733), 9.5], ['Mount Gede', ...geo(-6.79, 106.98), 13], ['Krakatau', ...geo(-6.102, 105.423), 1.5], ['Java Sea', 30, -70, 0], ['Sunda Strait', -108, 6, 0], ...[20, 40, 60].map(n => [n + ' nm', -n * 1.852 * .94, -n * 1.852 * .34, 0, 0, 1])].map(([n, x, z, y, far, nm]) => { const e = document.createElement('span'); e.textContent = n; if (far) e.className = 'lead'; $('labels').append(e); return { e, far, nm, city: n == 'Jakarta', p: new THREE.Vector3(x, y, z) }; });
const v3 = new THREE.Vector3(), tmp = new THREE.Vector3(), cp = new THREE.Vector3(), look = new THREE.Vector3();
const proj = v => { v.project(cam); return { x: (v.x + 1) / 2 * W(), y: (1 - v.y) / 2 * H(), z: v.z }; };
const ray = new THREE.Raycaster(), ground = new THREE.Plane(new THREE.Vector3(0, 1, 0), -3), nd = new THREE.Vector2(), under = (x, y) => { nd.set(x / W() * 2 - 1, 1 - y / H() * 2); ray.setFromCamera(nd, cam); return ray.ray.intersectPlane(ground, new THREE.Vector3()); };

function resize() {
  if (!r) return; r.setPixelRatio(cap); r.setSize(W(), H(), false); foot = cmp && tall() ? document.querySelector('footer').offsetHeight - 24 : 0; body.style.setProperty('--mid', (H() - foot) / 2 + 'px');
  const w = cmp && !tall() ? W() / 2 : W(), h = cmp && tall() ? (H() - foot) / 2 : H(); cam.aspect = w / h; cam.fov = mode == 'atc' ? 38 : ride || w < h ? 52 : 38;
  if (foot) cam.setViewOffset(w, h, 0, -h * .16, w, h); else if (mode == 'replay' && !cmp && !tall()) cam.setViewOffset(w, h, -w * .1, h * .03, w, h); else cam.clearViewOffset();
  cam.updateProjectionMatrix(); for (const X of [A, B]) if (X) { X.u.res.value.set(w, h); X.w.value = small ? .85 : 1; X.wide.value = small ? 5 : 6.5; X.glow.mat.uniforms.px.value = cap * (small ? .85 : 1); } lights.material.uniforms.px.value = cap;
  if (mode == 'atc') fitGame();
}
addEventListener('resize', resize);

/* ---- tabs ---- */
const veil = () => { const e = $('veil'); e.classList.remove('go'); void e.offsetWidth; e.classList.add('go'); };
function tab(m, sub) {
  if (story && m != 'replay') story.end(true); if (m == mode && m != 'ride') return;
  const was = mode; mode = m; veil(); body.dataset.mode = m; document.querySelectorAll('nav button').forEach(b => b.setAttribute('aria-selected', b.dataset.m == m)); $('find').hidden = m != 'findings'; $('end').hidden = true; $('what').hidden = true; if (!r) return;
  if (was == 'atc') { delete rig.lim; game.stop(); chart(0); rig.go(HOME()); rig.a %= 2 * Math.PI; } if (was == 'ride') leave();
  if (m == 'atc') { setCmp(false); chart(1); rig.drift = false; rig.go({ c: [4, 0, 2], a: Math.PI, e: 1.5, d: tall() ? 290 : 196 }); rig.a = Math.PI; rig.lim = () => rig.to.d; if (sub != null) { startGame(sub); } else intro(); }
  else if (m == 'ride') { setCmp(false); board(); } else if (m == 'findings') setCmp(false);
  resize();
}
document.querySelectorAll('nav button').forEach(b => b.onclick = () => tab(b.dataset.m));

const chart = k => { ter.mat.uniforms.dim.value = k ? .62 : 1; ter.mat.uniforms.chart.value = k; circles.forEach(l => { l.material.opacity = k ? .42 : .14; }); };

/* ---- days ---- */
$('days').innerHTML = DAYS.map((d, i) => { const m = Math.max(...d.bins.map(([a, b]) => a >= 6 ? b / a : 0)); return `<button data-i="${i}" aria-label="${nice(d.day)}, worst ten minutes ${Math.round(m * 100)} percent"><b>${+d.day.slice(8)}</b> ${MON[d.day.slice(5, 7) - 1].slice(0, 3)}<i><s style="width:${Math.round(m * 100)}%"></s></i></button>`; }).join('');
$('days').onclick = e => { const b = e.target.closest('button'); if (b) day(+b.dataset.i); };
async function day(i, at, riding) {
  if (busy) return; busy = true; body.classList.add('busy'); if (ride && !riding) tab('replay'); const n = DAYS[i], [fa, fb] = await Promise.all([load(n.day), load(n.day + '-n')]);
  A?.dispose(); B?.dispose(); D = n; D.i = i; A = new Traffic(fa, n.len, n.heard); B = new Traffic(fb, n.len, n.nheard); scene.add(A.g, B.g); B.g.visible = false;
  const s = n.bins.findIndex(([a, b]) => a >= 6 && b / a > .1); T = at != null ? clamp(at - n.start, 0, n.len) : i == OPEN ? 18000 : Math.max(0, s * 600 + 1800);
  document.querySelectorAll('#days button').forEach(b => b.setAttribute('aria-pressed', b.dataset.i == i)); $('date').textContent = `${+n.day.slice(8)} ${MON[n.day.slice(5, 7) - 1]} 2026`; $('na').textContent = nice(n.day); $('nb').textContent = `A normal day, ${nice(n.normal)}`; strip(); resize(); busy = false; body.classList.remove('busy');
}
function strip() {
  const N = D.bins.length, w = 1000 / N, svg = `<svg viewBox="0 0 1000 100" preserveAspectRatio="none" aria-hidden="true">${D.bins.map(([a, b], i) => { const h = Math.max(a >= 5 ? 100 * b / a : 0, 3); return `<rect x="${(i * w + .8).toFixed(1)}" width="${(w - 1.6).toFixed(1)}" y="${100 - h}" height="${h}" class="${h >= 10 ? 'b' : ''}"/>`; }).join('')}</svg>`;
  $('strip').innerHTML = `${svg}<div id="done">${svg}</div><i id="head"></i>`; $('ta').textContent = clock(D.start); $('tb').textContent = clock(D.start + D.len); $('scrub').max = D.len; $('scrub').value = T;
}
$('scrub').oninput = e => { T = +e.target.value; if (ride) tab('replay'); };
const setPlay = v => { play = v; $('play').textContent = v ? 'Pause' : 'Play'; }, setSpeed = v => { speed = v; $('speed').textContent = v + '×'; }, SP = [20, 60, 180];
$('play').onclick = () => setPlay(!play); $('speed').onclick = () => setSpeed(SP[(SP.indexOf(speed) + 1) % 3]);
const setCmp = v => { if (v != cmp) veil(); cmp = v; body.classList.toggle('cmp', v); $('cmp').setAttribute('aria-pressed', v); $('cmp').innerHTML = v ? 'Back to one day' : 'Compare<span> with a normal day</span>'; if (B) B.g.visible = false; resize(); }; $('cmp').onclick = () => setCmp(!cmp);
$('ask').onclick = () => { $('what').hidden = !$('what').hidden; }; $('what').onclick = e => { if (e.target.id == 'again') tell(); if (e.target.tagName == 'BUTTON') $('what').hidden = true; };
$('snd').onclick = () => { const on = sound.toggle(); $('snd').setAttribute('aria-pressed', on); $('snd').textContent = on ? 'Sound on' : 'Sound off'; };

/* ---- the opening ---- */
const stage = { $, clock, clamp, smooth, HOME, get rig() { return rig; }, get A() { return A; }, get B() { return B; }, get D() { return D; }, get T() { return T; }, set T(v) { T = v; }, setCmp, setPlay, setSpeed, rings: () => rings, over() { story = null; resize(); }, veil, ride: () => tab('ride') };
async function tell() { if (!r) return; if (D?.i != OPEN) await day(OPEN); if (mode != 'replay') tab('replay'); setCmp(false); story = new Story(stage); }
$('cap').onclick = e => { const b = e.target.closest('button'); if (!b || !story) return; story.end(); if (b.id == 'follow') tab('ride'); };

/* ---- ride along ---- */
// Flights that end low over the airport, best heard first: long silences make a dull and mostly guessed ride
function rides() {
  return A.L ??= A.F.map(f => {
    const n = f.n - 1, end = f.t[n]; if (Math.hypot(f.x[n], f.z[n]) > 8 || f.y[n] / VE > .5 || end - f.t[0] < 500) return null;
    const from = end - 900; let bad = 0, hole = 0, on = 0; for (let k = 0; k < n; k++) { const d = f.t[k + 1] - Math.max(f.t[k], from); if (d <= 0) continue; if (f.s[k] == POOR) { bad += d; on ||= Math.max(f.t[k], from); } if (f.s[k] == SILENT) hole = Math.max(hole, d); }
    return { f, bad, hole, end, go: Math.max(f.t[0], Math.min((on || from) - 70, end - 480)), ok: bad > 60 && hole <= 55 };
  }).filter(Boolean);
}
const CLEAR = DAYS.findIndex(d => d.day == '2026-08-17');
async function board(f) {
  let note = ''; if (!f) {
    let L = rides().filter(q => q.ok); if (!L.length && D.i != CLEAR) { note = `Another disturbed day. ${nice(D.day)} had too many gaps near the runway.`; await day(CLEAR, null, true); if (mode != 'ride') return; L = rides().filter(q => q.ok); }
    const p = L.sort((a, b) => b.bad - b.hole * 4 - a.bad + a.hole * 4)[0] || rides()[0]; if (!p) { tab('replay'); return; } f = p.f;
  }
  $('why').textContent = note; f.cue = null;
  const p = rides().find(q => q.f == f); ride = f; f.goal = p; f.heard = f.poor = 0; f.h = null; f.near = f.done = f.near5 = false; f.gone = 0; f.said = f.turn = null; if (p) T = p.go; else if (T > f.t[f.n - 1] - 60) T = f.t[0]; f.from = T; $('end').hidden = true;
  const P = [], Q = []; for (let i = 0; i < f.n; i++) { P.push(new THREE.Vector3(f.x[i], f.y[i], f.z[i])); if (i) for (let k = 0; k < 4; k++) { const x = f.x[i - 1] + (f.x[i] - f.x[i - 1]) * k / 4, z = f.z[i - 1] + (f.z[i] - f.z[i - 1]) * k / 4; Q.push(new THREE.Vector3(x, ter.at(x, z) * VE + .05, z)); } }
  for (const [l, pts] of [[way, P], [shade, Q]]) { l.geometry.dispose(); l.geometry = new THREE.BufferGeometry().setFromPoints(pts); l.visible = true; } drop.visible = true; rig.on = false; setPlay(true); setSpeed(20);
}
function leave() { ride = null; $('why').textContent = ''; rig.on = true; rig.drift = false; drop.visible = way.visible = shade.visible = false; setSpeed(60); body.classList.remove('poor'); }
$('next').onclick = () => { const L = rides().filter(q => q.ok).sort((a, b) => a.end - b.end); if (L.length) board(L[(L.findIndex(q => q.f == ride) + 1) % L.length].f); };
const heard = (f, T) => { let h = 0, p = 0; for (let k = 0; k < f.n - 1 && f.t[k] < T; k++) { const d = Math.min(T, f.t[k + 1]) - Math.max(f.from, f.t[k]); if (d > 0 && f.s[k] < 2) { h += d; if (f.s[k] == POOR) p += d; } } return [h, p]; }; // seconds with a GPS quality value since the ride began, and how many were poor
function rideTick(t, dt) {
  const f = ride, end = f.t[f.n - 1] - 1; if (T >= end) { T = end; if (!f.done) { f.done = true; landed(f); } }
  const p = pos(f, T, tmp); if (!p) return; const s = p.s, { x, y, z } = p, o = f.o ??= { hdg: 0, pit: 0, kmh: 0, ph: 0 }; A.pose(f, T, o); if (f.h == null) f.h = o.hdg;
  const dh = Math.atan2(Math.sin(o.hdg - f.h), Math.cos(o.hdg - f.h)); f.h += dh * (1 - Math.exp(-dt * 1.6)); o.bank = clamp(dh * .9, -.5, .5); [f.heard, f.poor] = heard(f, T);
  const q = f.q = (f.q ?? 0) + ((1 - smooth(1.6, 4.5, y)) - (f.q ?? 0)) * (1 - Math.exp(-dt)), home = Math.atan2(x, z); let to = f.done ? home - f.h + .3 + Math.sin(t / 7000) * .25 : 0; to = Math.atan2(Math.sin(to), Math.cos(to)); f.turn = (f.turn || 0) + (to - (f.turn || 0)) * (1 - Math.exp(-dt * .8)); // near the ground the camera sinks and looks ahead; at the end it swings round to face the runway lights
  const sw = (Math.sin(t / 9000) * .4 + .22) * (f.done ? .3 : 1 - .5 * q) + f.turn, k = small ? 1.3 : 1; cp.set(x + Math.sin(f.h + sw) * 2.1 * k, y + .95 - .42 * q, z + Math.cos(f.h + sw) * 2.1 * k); cp.y = Math.max(cp.y, ter.at(cp.x, cp.z) * VE + .3);
  cam.position.lerp(cp, 1 - Math.exp(-dt * (f.near ? 7 : 2.6))); if (cam.position.distanceTo(cp) < .4) f.near = true; const lead = 1.1 + q * .9, up = f.up = (f.up || 0) + ((f.done ? (small ? .35 : .5) : 0) - (f.up || 0)) * (1 - Math.exp(-dt)), view = f.h + f.turn; look.set(x - Math.sin(view) * lead, y - (small ? .95 : .55) * (1 - q * (small ? .55 : .72)) - up, z - Math.cos(view) * lead); cam.up.set(0, 1, 0); cam.lookAt(look);
  const dp = drop.geometry.attributes.position; dp.setXYZ(0, x, y, z); dp.setXYZ(1, x, ter.at(x, z) * VE, z); dp.needsUpdate = true;
  if (t - lastUI > 90) { const km = Math.hypot(x, z), gone = s == SILENT; $('alt').textContent = gone ? '–' : Math.round(y / VE / .0003048 / 50) * 50; $('kt').textContent = gone ? '–' : Math.round(o.kmh / 1.852 / 5) * 5; $('nm').textContent = Math.round(km / 1.852); $('sig').textContent = s == POOR ? 'Poor' : s == GOOD ? 'Good' : gone ? 'No signal' : 'Not sent'; body.classList.toggle('poor', s == POOR && !f.done); if (s < 2 && f.said != null && f.said != s && play) f.cue = [s == POOR ? 'GPS just went poor. Radar does not need it.' : 'GPS is back.', t]; if (s < 2) f.said = s; if (!f.near5 && km < 9.3 && y / VE < 1 && !f.done) { f.near5 = 1; f.cue = ['Runway ahead.', t]; }
    $('sofar').textContent = f.cue && t - f.cue[1] < 4500 ? f.cue[0] : f.heard > 120 ? `Poor for ${Math.round(f.poor / 60)} of ${Math.round(f.heard / 60)} minutes heard so far` : f.poor > 10 ? 'Poor so far' : 'Good so far'; $('sofar').className = f.cue && t - f.cue[1] < 4500 ? 'cue' : ''; }
}
function landed(f) { const m = v => Math.max(1, Math.round(v / 60)), n = f.n - 1, ft = Math.round(f.y[n] / VE / .0003048 / 50) * 50, nm = Math.max(1, Math.round(Math.hypot(f.x[n], f.z[n]) / 1.852)), here = f.goal; $('end').hidden = false; $('end').innerHTML = `<h2>${here ? `Last heard at ${clock(D.start + f.t[n])}, ${ft} ft up` : 'Out of range'}</h2><p>${here ? `That is ${nm} nautical ${nm == 1 ? 'mile' : 'miles'} from the airport, probably too low for the public receivers. ` : ''}${f.poor > 20 ? `Its GPS was poor for ${m(f.poor)} of the ${m(f.heard)} minutes we could hear.` : 'Its GPS stayed good for the part we could hear.'} Radar and ground beacons do not need satellites.</p><div><button class="big" data-go="next">Next flight</button><button data-go="play">Now land one yourself</button></div>`; }

/* ---- controller ---- */
function fitGame() { rig.to.d = tall() ? 290 : 196; const a = [rig.a, rig.e, rig.d, rig.c.clone()]; rig.snap(); rig.tick(0); cam.updateMatrixWorld(); const p = under(tall() ? 26 : 40, tall() ? 225 : 100), q = under(W() - (tall() ? 26 : 40), H() - (tall() ? 60 : 40)); if (p && q) game.box = { x0: Math.min(p.x, q.x), x1: Math.max(p.x, q.x), z0: Math.min(p.z, q.z), z1: Math.max(p.z, q.z) }; if (!game.on) [rig.a, rig.e, rig.d] = a, rig.c.copy(a[3]); }
function intro() { $('end').hidden = false; $('end').innerHTML = '<h2>GPS is out. Radar is not.</h2><p>Guide each aircraft into the pale cone from its wide end. From there it follows a radio beam down to the runway.</p><p>Tap an aircraft, then tap where it should fly. Keep them 3 nautical miles apart until they are on the beam. In this game GPS drifts, shown by red diamonds. In the real data we only know its quality was poor.</p><div><button class="big" data-h="0">Start with three</button><button data-h="1">Busy shift</button></div><small>A game with invented flights, ten times faster than life.</small>'; }
function startGame(h) { $('end').hidden = true; rig.snap(); game.start(h == 1); }
$('end').onclick = e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.h) startGame(b.dataset.h); else if (b.dataset.go == 'next') $('next').click(); else if (b.dataset.go == 'play') tab('atc'); else if (b.dataset.go == 'find') tab('findings'); else if (b.dataset.copy) navigator.clipboard?.writeText(b.dataset.copy).then(() => { b.textContent = 'Copied'; }, () => { b.textContent = b.dataset.copy; }); };
function gameOver({ hard, landed, best, t, why }) {
  let top = 0; try { top = +localStorage.getItem('lj_best') || 0; if (hard && landed > top) localStorage.setItem('lj_best', landed); } catch { }
  $('end').hidden = false; $('end').innerHTML = hard ? `<h2>${landed} landed. ${rank(landed)}.</h2><p>${why} That was the third mistake. ${best > 1 ? `Your longest clean run was ${best}. ` : ''}${landed > top ? 'Your best shift so far.' : `Your best shift is ${top}.`} Real controllers do this with voices in both ears and no second try.</p><div><button class="big" data-h="1">Another shift</button><button data-copy="I landed ${landed} aircraft over Jakarta without GPS. Rank: ${rank(landed)}. https://heart-alphionanda.vercel.app/projects/langit-jakarta/site/#controller">Copy my result</button></div>`
    : `<h2>All three are down</h2><p>That took ${Math.floor(t / 60)} min ${t % 60} s, and no satellites. On 8 April 2026, Jakarta's controllers also used radar and conventional procedures. Indonesia reported 44 commercial flights affected.</p><div><button class="big" data-h="1">Try a busy shift</button><button data-go="find">What the data says</button></div>`;
}
const TAGS = [], GH = []; function tagFor(L, i, c) { while (L.length <= i) { const e = document.createElement('span'); e.className = c; $('atcl').append(e); L.push(e); } return L[i]; }
function atcLabels(L) {
  const at = L.map(l => proj(v3.set(...l.p))), boxes = [], hits = (i, a, b, y) => at.filter((q, j) => j != i && q.x > a - 16 && q.x < b + 16 && Math.abs(q.y - y) < 26).length + boxes.filter(o => o[0] < b && o[1] > a && Math.abs(o[2] - y) < 26).length;
  let g = 0; const put = (e, x, y, left) => { e.hidden = false; e.style.transform = `translate(${x}px,${y}px)${left ? ' translateX(-100%)' : ''}`; };
  L.forEach((l, i) => {
    const q = at[i], h = l.ghost && proj(tmp.set(...l.ghost)), e = tagFor(TAGS, i, ''), gap = tall() ? 34 : 28; let left = h ? h.x > q.x : false; if (left && q.x < 130) left = false; else if (!left && q.x > W() - 130) left = true; const wide = small && !l.me ? 62 : 112, span = s => s ? [q.x - gap - wide, q.x - gap] : [q.x + gap, q.x + gap + wide], cost = ([s, dy]) => hits(i, ...span(s), q.y + dy) * 10 + (span(s)[0] < 6 || span(s)[1] > W() - 6 ? 25 : 0) + Math.abs(dy) * .1 + (s != left), [side, dy] = [[left, 0], [!left, 0], [left, 30], [left, -30], [!left, 30], [!left, -30]].sort((a, b) => cost(a) - cost(b))[0]; left = side; boxes.push([...span(left), q.y + dy]);
    e.innerHTML = `${l.name}${small && !l.me ? '' : `<small>${l.sub}</small>`}`; e.className = l.warn ? 'w' : ''; put(e, q.x + (left ? -gap : gap), q.y - 10 + dy, left);
    if (h && l.tell) { const box = s => s ? [h.x - 98, h.x - 13] : [h.x + 13, h.x + 98], bad = s => hits(-1, ...box(s), h.y) + (box(s)[0] < 4 || box(s)[1] > W() - 4 ? 5 : 0), gl = bad(true) < bad(false) || (bad(true) == bad(false) && h.x < q.x); if (!bad(gl)) { const e = tagFor(GH, g++, 'gh'); e.textContent = 'GPS says here'; put(e, h.x + (gl ? -15 : 15), h.y - 9, gl); } }
  });
  for (let i = L.length; i < TAGS.length; i++) TAGS[i].hidden = true; for (; g < GH.length; g++) GH[g].hidden = true;
}

/* ---- input ---- */
let lastTouch = 0; const wake = () => { lastTouch = performance.now(); body.classList.remove('idle'); }; for (const n of ['pointermove', 'pointerdown', 'keydown', 'wheel']) addEventListener(n, wake, { passive: true });
if (rig) rig.tap = e => {
  if (story) { story.end(); return; } $('what').hidden = true; if (mode == 'atc') { const p = under(e.clientX, e.clientY); if (p) game.tap(p.x, p.z, cam.position.y * .035); return; }
  if (cmp || !A) return; let best = null, d = 30; for (const q of A.vis) { const s = proj(v3.set(q.x, q.y, q.z)); if (s.z > 1) continue; const k = Math.hypot(s.x - e.clientX, s.y - e.clientY); if (k < d) { d = k; best = q.f; } }
  if (best) { if (mode != 'ride') { mode = 'ride'; body.dataset.mode = 'ride'; document.querySelectorAll('nav button').forEach(b => b.setAttribute('aria-selected', b.dataset.m == 'ride')); } board(best); resize(); }
};
addEventListener('keydown', e => { if (story && e.key != 'Tab') { if (!/BUTTON/.test(e.target.tagName)) { e.preventDefault(); story.end(); } return; } if (mode == 'atc' && game?.key(e)) { e.preventDefault(); return; } if (e.key == ' ' && !/BUTTON|INPUT/.test(e.target.tagName) && mode != 'findings') { e.preventDefault(); $('play').click(); } if (e.key == 'Escape' && mode != 'replay') tab('replay'); });

/* ---- frame ---- */
let last = 0, slow = 0, lastUI = 0, freeze = false;
const turned = (f, x, y, z, bad) => { rings.add(x, y, z, bad, ride ? (f == ride ? 1.6 : 0) : cam.position.distanceTo(v3.set(x, y, z)) * .085); if (!ride || f == ride) sound.play(bad ? 'poor' : 'good'); };
function light() { // what the aircraft and the hour do to the ground and the sky
  const t = (D.start + T) % 86400, pools = ter.mat.uniforms.pool.value; dome.dawn.value = smooth(17100, 20700, t) * (1 - .6 * smooth(22800, 27000, t)) * (1 - smooth(59400, 65000, t)); ter.mat.uniforms.low.value = ride ? 1 - smooth(8, 34, cam.position.y) : 0;
  const near = mode == 'atc' ? [] : [...A.vis].sort((a, b) => a.d - b.d); pools.forEach((p, i) => { const q = near[i]; if (!q) { p.set(0, 0, 1, 0); return; } const k = .16 / (1 + q.y / 7) * (1 - .72 * ter.mat.uniforms.low.value); p.set(q.x, q.z, 4 + q.y * .5, q.s == POOR ? -k * 1.25 : q.s == GOOD ? k : k * .3); });
}
function frame(t) {
  const raw = (t - last) / 1000, dt = Math.min(.05, raw); last = t; if (raw > .034 && raw < .5) { if (++slow > 40 && cap > 1) { cap = Math.max(1, cap - .35); slow = 0; resize(); } } else slow = Math.max(0, slow - 1); if (!A || mode == 'findings') return;
  if (story) story.tick(dt); else if (play && mode != 'atc') { T += dt * speed; if (T > D.len && !ride) T = 0; }
  for (const X of [A, B]) { X.u.trail.value = ride ? 240 : 900; X.u.floor_.value = ride ? .02 : .055; }
  if (ride) rideTick(t, dt); else rig.tick(dt); if (mode == 'atc') { cam.updateMatrixWorld(); game.big = Math.max(3.2, cam.position.y * (tall() ? .03 : .026)); A.g.visible = B.g.visible = false; game.tick(dt); }
  cam.updateMatrixWorld(); light(); rings.tick(dt, cam); r.clear(); const o = { now: t / 1000, only: ride, big: 1, fade: ride?.done ? ride.gone = Math.min(1, (ride.gone || 0) + dt * .5) : 0, turn: cmp ? null : turned };
  if (cmp && mode == 'replay') { const v = tall(), w = v ? W() : W() / 2, h = v ? (H() - foot) / 2 : H(); r.setScissorTest(true); [A, B].forEach((X, k) => { const x = v ? 0 : k * w, y = v ? foot + (1 - k) * h : 0; r.setViewport(x, y, w, h); r.setScissor(x, y, w, h); A.g.visible = !k; B.g.visible = !!k; X.tick(T, cam, o); r.render(scene, cam); }); r.setScissorTest(false); }
  else { if (mode != 'atc') { A.g.visible = true; B.g.visible = false; A.tick(T, cam, o); } r.setViewport(0, 0, W(), H()); r.render(scene, cam); }
  if (t - lastUI > 90) {
    lastUI = t; if (mode != 'atc') { const k = T / D.len * 100, n = ([a, b]) => `<b>${a}</b> of ${b}`; $('time').textContent = clock(D.start + T); $('scrub').value = T; $('head').style.left = k + '%'; $('done').style.clipPath = `inset(0 ${100 - k}% 0 0)`; $('n').innerHTML = n(A.count(T)); $('n').className = A.count(T)[0] ? 'r' : ''; $('n2').innerHTML = n(B.count(T)); const [a, b] = D.bins[Math.min(D.bins.length - 1, T / 600 | 0)]; $('ten').textContent = a ? `${b} of ${a} in these ten minutes` : ''; }
    body.classList.toggle('idle', mode == 'replay' && !story && play && !small && t - lastTouch > 4500);
  }
  const show = mode == 'atc' || (mode == 'replay' && !cmp && !story); for (const l of LAB) { if (!show || (mode == 'atc' ? l.far || l.city : l.nm)) { l.e.hidden = true; continue; } const q = proj(v3.copy(l.p)); l.e.hidden = q.z > 1 || q.x < 0 || q.x > W() - 90 || q.y < (tall() ? 300 : 90) || (mode == 'atc' && q.x < 460 && q.y < 230) || q.y > H() - 170; l.e.style.transform = `translate(${q.x}px,${q.y}px)`; }
}
const loop = t => { if (!freeze) frame(t); requestAnimationFrame(loop); };

findings($('find'), idx, (d, s) => { tab('replay'); day(DAYS.findIndex(q => q.day == d), s); }, m => tab(m));
const HASH = { '#controller': 'atc', '#ride': 'ride', '#findings': 'findings' }[location.hash];
if (!r) tab('findings');
else { setPlay(true); await day(OPEN); $('load').hidden = true; if (calm) { rig.drift = false; setPlay(false); } else if (!HASH) await tell(); if (HASH) tab(HASH); requestAnimationFrame(loop); }
window.__l = { frame, tab, day, setCmp, get T() { return T; }, set T(v) { T = v; }, set freeze(v) { freeze = v; }, rig, get game() { return game; }, get ride() { return ride; }, get A() { return A; }, get story() { return story; }, cam, board };
