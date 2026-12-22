import { THREE, world } from './world.js';
import { Airport } from './crowd.js';
import { Rig } from './rig.js';
import { flightsOf, simulate, BACKUPS } from './bali.js';
import { median } from './model.js';
import { Europe } from './europe.js';
import { Duty } from './duty.js';
import { findings } from './findings.js';

const $ = i => document.getElementById(i), body = document.body, W = () => innerWidth, H = () => innerHeight, tall = () => W() < 761, small = Math.min(W(), H()) < 700, calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
export const clock = m => { m = Math.floor(m) % 1440; return `${String(m / 60 | 0).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`; }, span = m => m < 89.5 ? `${Math.round(m)} min` : `${Math.floor(Math.round(m / 5) * 5 / 60)} h ${String(Math.round(m / 5) * 5 % 60).padStart(2, '0')}`, num = n => Math.round(n).toLocaleString('en-US');
const day = await (await fetch('day.json')).json(), F0 = flightsOf(day), T0 = 300, T1 = 1800, BRU = 4.1;
let r; try { r = new THREE.WebGLRenderer({ canvas: $('c'), antialias: !small, powerPreference: 'high-performance' }); } catch { body.classList.add('flat'); }
let mode = 'bali', T = 390, play = true, speed = 180, res, base, wrld, air, rig, story = null, cap = Math.min(devicePixelRatio, small ? 1.75 : 2), plan = { down: true, slow: BRU, back: 1800, on: {} };
const cam = new THREE.PerspectiveCamera(38, 1, 4, 60000), scene = new THREE.Scene();
const VIEW = { near: () => tall() ? { c: [-70, 0, -500], a: 3.62, e: .74, d: 830 } : { c: [-20, 0, -505], a: 3.62, e: .60, d: 690 }, wide: () => tall() ? { c: [-60, 0, -260], a: 2.62, e: .42, d: 2300 } : { c: [40, 0, -230], a: 2.62, e: .29, d: 1650 } };

/* ---- the plan and its result ---- */
const backAt = () => plan.back >= 1800 ? 1e9 : plan.back;
export const solve = p => simulate(F0, p);
function apply() {
  const p = { ...plan, back: backAt() }; res = solve(p); base = plan.down ? solve({ ...p, on: {} }) : res; if (air) { air.load({ i: res.r.i, d: res.r.d }); }
  $('slowv').textContent = plan.slow.toFixed(1) + '×'; $('slowh').textContent = Math.abs(plan.slow - BRU) < .05 ? 'As at Brussels on the first day' : Math.abs(plan.slow - 3) < .05 ? 'As at Berlin on the first day' : plan.slow < 2.1 ? 'About as slow as an ordinary bad day' : ''; $('backv').textContent = plan.back >= 1800 ? 'not today' : plan.back >= 1440 ? clock(plan.back) + ' next day' : clock(plan.back); body.classList.toggle('nil', !plan.down);
  const any = Object.values(plan.on).some(Boolean);
  $('opts').querySelectorAll('label').forEach(l => { const k = l.dataset.k, q = solve({ ...p, on: { ...plan.on, [k]: !plan.on[k] } }), d = plan.on[k] ? q.typical - res.typical : res.typical - q.typical; l.querySelector('em').textContent = !plan.down ? '' : d < 1 ? 'no gain' : `−${span(d)}`; });
  $('sum').innerHTML = !plan.down ? '<b>On time</b>A normal day. Nobody misses a flight because of the desks.' : `<b>${span(res.typical)} late</b>for a typical flight${any ? `, instead of ${span(base.typical)}` : ''}. ${num(res.two)} people leave more than two hours late${res.cancelled ? `, and ${num(res.lost)} do not fly` : ''}.`;
  $('fold').innerHTML = `Plan <span>typical flight ${res.typical < 1 ? 'on time' : span(res.typical) + ' late'}</span>`; beats = null;
}
$('opts').innerHTML = BACKUPS.map(b => `<label data-k="${b.id}"><input type="checkbox"><b>${b.name}</b><em></em><small>${b.note}</small></label>`).join('');
$('opts').onchange = e => { plan.on = { ...plan.on, [e.target.closest('label').dataset.k]: e.target.checked }; apply(); };
$('down').onchange = e => { plan.down = e.target.checked; apply(); }; $('slow').value = BRU; $('slow').oninput = e => { plan.slow = +e.target.value; apply(); }; $('back').value = 30; $('back').oninput = e => { plan.back = e.target.value * 60; apply(); };
const fold = v => { $('plan').classList.toggle('shut', v); $('fold').setAttribute('aria-expanded', !v); }; $('fold').onclick = () => fold(!$('plan').classList.contains('shut')); if (tall()) fold(true);

/* ---- the pulse: one beat per departure ---- */
let beats = null; const QRS = [0, .06, -.12, .2, 1, -.42, .1, .03, 0];
function pulse() {
  const c = $('strip'), k = Math.min(2, devicePixelRatio), w = c.clientWidth, h = c.clientHeight; if (!w) return; const key = [w, body.classList.contains('dark')].join(); if (beats?.key != key) {
    const X = t => (t - T0) / (T1 - T0) * w, mk = g => { const a = new Float32Array(w + 1), late = new Uint8Array(w + 1); for (const f of res.F) { const t = g(f); if (t == null || t > T1) continue; const x = Math.round(X(t)); for (let i = 0; i < QRS.length; i++) if (x + i - 4 >= 0 && x + i - 4 <= w) { a[x + i - 4] += QRS[i] * (f.w ? 1.25 : .9); if (g(f) - f.t > 15) late[x + i - 4] = 1; } } return { a, late }; }; beats = { key, X, plan: mk(f => f.t), real: mk(f => f.dep) }; c.width = w * k; c.height = h * k; }
  const g = c.getContext('2d'), cs = getComputedStyle(body), ink = cs.getPropertyValue('--ink'), red = cs.getPropertyValue('--late'); g.setTransform(k, 0, 0, k, 0, 0); g.clearRect(0, 0, w, h); const now = beats.X(T), y = (b, v) => b - Math.max(-6, Math.min(h * .82, v * h * .26)), draw = (s, b, col, x0, x1, lw, only) => { g.beginPath(); g.strokeStyle = col; g.lineWidth = lw; g.lineJoin = 'round'; let on = false; for (let x = Math.max(0, x0 | 0); x <= Math.min(w, x1); x++) { if (only && !(s.late[x] || s.late[x + 1])) { on = false; continue; } on ? g.lineTo(x, y(b, s.a[x])) : g.moveTo(x, y(b, s.a[x])); on = true; } g.stroke(); };
  g.globalAlpha = .28; draw(beats.plan, h - 9, ink, 0, w, 1.2); g.globalAlpha = .30; draw(beats.real, h - 9, red, now, w, 1.2, true); g.globalAlpha = 1; draw(beats.real, h - 9, ink, 0, now, 1.7); draw(beats.real, h - 9, red, 0, now, 1.9, true); g.fillStyle = ink; g.fillRect(now - 1, 0, 2, h - 2);
}
$('scrub').oninput = e => { T = +e.target.value; }; const setPlay = v => { play = v; $('play').textContent = v ? 'Pause' : 'Play'; }; $('play').onclick = () => { if (T >= T1 - 1) T = T0; setPlay(!play); };
const setSpeed = v => { speed = v; $('speed').textContent = v + '×'; }, SP = [60, 180, 600]; $('speed').onclick = () => setSpeed(SP[(SP.indexOf(speed) + 1) % 3]); setSpeed(180);
let wideView = false; const look = v => { wideView = v; $('view').textContent = v ? 'See the crowd' : 'See the whole airport'; if (rig) { const o = (v ? VIEW.wide : VIEW.near)(); rig.a += Math.round((o.a - rig.a) / 2 / Math.PI) * 2 * Math.PI; rig.go(o); rig.drift = !calm; } }; $('view').onclick = () => look(!wideView);
$('ask').onclick = () => { $('what').hidden = !$('what').hidden; }; $('what').onclick = e => { if (e.target.tagName == 'BUTTON') $('what').hidden = true; if (e.target.id == 'again') tell(); };

/* ---- labels ---- */
const LAB = [['International terminal', -78, 26, -668], ['Domestic terminal', -550, 22, -500], ['Runway', 560, 4, 4], ['Kuta', -250, 14, -2600, 1], ['Mount Agung, 3,000 m high', 38500, 3100, -47600, 1], ['Indian Ocean', -2700, 0, 700, 1], ['Mangroves', 2400, 6, -1700, 1]].map(([n, x, y, z, far]) => { const e = document.createElement('span'); e.textContent = n; if (far) e.className = 'far'; $('labels').append(e); return { e, p: new THREE.Vector3(x, y, z), far, w: 0 }; }), RED = [0, 1, 2].map(() => { const e = document.createElement('span'); e.className = 'red'; $('labels').append(e); return e; });
const v3 = new THREE.Vector3(), cp = new THREE.Vector3();
function labels() {
  const B = [], top = tall() ? 330 : 90, free = (x, y, w) => { for (const b of B) if (Math.abs(x - b[0]) < (w + b[2]) / 2 + 10 && Math.abs(y - b[1]) < 20) return false; if (x - w / 2 < 6 || x + w / 2 > W() - 6 || y < 66 || y > H() - (mode == 'bali' ? tall() ? 170 : 110 : 20)) return false; if (!tall() && mode == 'bali' && x + w / 2 > W() - 355) return false; if (x - w / 2 < (tall() ? 330 : 430) && y < (tall() ? 285 : 330)) return false; B.push([x, y, w]); return true; };
  for (const l of LAB) { v3.copy(l.p).applyMatrix4(cam.matrixWorldInverse); const front = v3.z < 0; v3.copy(l.p).project(cam); l.w ||= l.e.offsetWidth; const x = (v3.x + 1) / 2 * W(), y = (1 - v3.y) / 2 * H(), ok = front && (!l.far || rig.d > 900) && !(l.p.x < -2000 && rig.d < 1500) && free(x, y, l.w); l.e.style.opacity = ok ? 1 : 0; if (ok) l.e.style.transform = `translate(${(x - l.w / 2).toFixed(1)}px,${(y - 10).toFixed(1)}px)`; }
  const L = air.F.filter(f => f.w_ && f.st && T > f.t + 30 && T < f.dep).sort((a, b) => a.t - b.t); let k = 0; for (const f of L) { if (k > 2) break; v3.set(f.w_[0], 30, f.w_[1]).project(cam); const x = (v3.x + 1) / 2 * W(), y = (1 - v3.y) / 2 * H(); if (v3.z < 1 && free(x, y, 120)) { RED[k].textContent = `${span(T - f.t)} late`; RED[k].style.opacity = 1; RED[k].style.transform = `translate(${x - 45}px,${y - 14}px)`; k++; } } for (; k < 3; k++) RED[k].style.opacity = 0;
}

/* ---- modes ---- */
const veil = () => { const e = $('veil'); e.classList.remove('go'); void e.offsetWidth; e.classList.add('go'); };
export const S = { $, body, get T() { return T; }, set T(v) { T = v; }, get res() { return res; }, get air() { return air; }, get rig() { return rig; }, setPlay, setSpeed, look, VIEW, clock, span, num, solve, F0, BRU, tall, tab, veil, day, use(p) { plan = { down: true, slow: BRU, back: 1800, on: {}, ...p }; $('down').checked = plan.down; $('slow').value = plan.slow; $('back').value = plan.back / 60; $('opts').querySelectorAll('label').forEach(l => { l.querySelector('input').checked = !!plan.on[l.dataset.k]; }); apply(); }, show(rs) { res = rs; air?.load({ i: rs.r.i, d: rs.r.d }); beats = null; }, tell };
const eu = new Europe(S), duty = new Duty(S);
function tab(m) {
  if (story && m != mode) story.end(true); if (m == mode) return; const was = mode; mode = m; veil(); body.dataset.mode = m; document.querySelectorAll('nav button').forEach(b => b.setAttribute('aria-selected', b.dataset.m == m)); $('eu').hidden = m != 'europe'; $('find').hidden = m != 'findings'; $('what').hidden = true; $('ask2').hidden = true; if (was == 'duty') { duty.stop(); $('day').textContent = 'A simulated day in Bali'; S.use({}); setSpeed(180); setPlay(true); } if (m == 'europe') eu.open(); if (m == 'duty') { if (r) duty.open(); else tab('findings'); } if (m == 'bali') { resize(); look(false); } if (m == 'findings') findings(S);
}
document.querySelectorAll('nav button').forEach(b => b.onclick = () => tab(b.dataset.m));
function resize() { if (r) { r.setPixelRatio(cap); r.setSize(W(), H(), false); cam.aspect = W() / H(); cam.fov = tall() ? 46 : 38; if (!tall() && mode == 'bali') cam.setViewOffset(W(), H(), 40, 40, W(), H()); else if (tall()) cam.setViewOffset(W(), H(), 0, mode == 'bali' ? 20 : 60, W(), H()); else cam.clearViewOffset(); cam.updateProjectionMatrix(); if (air) { air.mat.uniforms.px.value = cap; air.mat.uniforms.h.value = H() * cap; } } beats = null; eu.size(); if (tall()) $('plan').style.bottom = document.querySelector('footer').offsetHeight + 'px'; else $('plan').style.bottom = ''; }
addEventListener('resize', resize);

/* ---- the opening, about 25 seconds ---- */
class Story {
  constructor() { this.k = -1; this.t = 0; body.classList.add('story'); $('cap').hidden = false; $('what').hidden = true; S.use({ down: false }); T = 505; setPlay(true); setSpeed(60); this.next(); }
  say(h, b) { $('line').innerHTML = h; $('capb').innerHTML = b || '<button id="skip">Skip</button>'; const e = $('line'); e.classList.remove('in'); void e.offsetWidth; e.classList.add('in'); }
  next() { this.k++; this.t = 0; const k = this.k;
    if (k == 0) { rig.go(VIEW.wide()); rig.snap(); this.say('Bali airport on a normal morning.'); }
    if (k == 1) { const n = VIEW.near(); rig.go(n); this.say('Every dot is a passenger. Check-in keeps the line short.'); }
    if (k == 2) { eu.film(); $('eu').hidden = false; body.dataset.mode = 'europe'; this.say('In September 2025, ransomware took down shared check-in software in Europe. In Brussels, a typical flight left <em>76 minutes late</em>.'); }
    if (k == 3) { eu.unfilm(); $('eu').hidden = true; body.dataset.mode = 'bali'; veil(); S.use({}); T = 440; rig.go(VIEW.near()); rig.snap(); this.say('<span id="live">What if it hit Bali?</span>'); this.from = T; }
    if (k == 4) { setSpeed(180); this.say('Which backup would you switch on first?', '<button class="big" id="run">Run the airport</button><button id="skip">Look around</button>'); }
    if (k == 5) this.end(); }
  tick(dt) { this.t += dt; const t = this.t, k = this.k; if (k == 0 && t > 4.6) this.next(); else if (k == 1 && t > 5) this.next(); else if (k == 2 && t > 8) this.next(); else if (k == 3) { const q = Math.min(1, t / 9), e = q * q * (3 - 2 * q); T = this.from + e * 560; if (t > 2.4) $('live').innerHTML = `What if it hit Bali? By ${clock(T)}, <em>${num(air.wait.i + air.wait.d)}</em> people are stuck in line.`; if (t > 11.5) this.next(); } else if (k == 4 && t > 16) this.next(); }
  end(q) { if (this.k == 2) { eu.unfilm(); } if (mode == 'bali') { $('eu').hidden = true; body.dataset.mode = 'bali'; } story = null; body.classList.remove('story'); $('cap').hidden = true; S.use({}); setSpeed(180); if (!q) { T = Math.max(T, 620); look(false); } resize(); }
}
function tell() { if (!r) return; if (mode != 'bali') tab('bali'); story = new Story(); }
$('cap').onclick = e => { const b = e.target.closest('button'); if (!b || !story) return; const run = b.id == 'run'; story.end(run); if (run) tab('duty'); };

/* ---- frame ---- */
let last = 0, ticks = 0, slowF = 0; const dep10 = () => { const L = res.F.filter(f => !f.x && f.dep > T - 40 && f.dep <= T + 20).map(f => f.late); return L.length ? median(L) : null; };
function frame(now) {
  const dt = Math.max(0, Math.min(.05, (now - last) / 1000 || .016)); last = now; ticks++; if (!window.__n?.freeze) requestAnimationFrame(frame); if (mode == 'findings') return; if (story && !window.__n.hold) story.tick(dt); if (mode == 'europe' || story?.k == 2) { eu.tick(dt); return; }
  if (play && !(story && story.k == 3)) { T += dt * speed / 60; if (T >= T1) { T = T1; if (mode == 'bali') setPlay(false); } } if (mode == 'duty') duty.tick(dt);
  const lit = wrld.light(T / 60 % 24); body.classList.toggle('dark', wrld.night > .55); wrld.U.t.value += dt; rig.tick(dt); wrld.U.far.value = Math.max(5200, rig.d * 4.2); cp.copy(rig.c); const w = air.step(T);
  if (lit || ticks % 5 == 0 || ticks < 4) { wrld.shade(cp, rig.d); r.shadowMap.needsUpdate = true; } r.render(scene, cam); labels();
  if (ticks % 4 == 0 || window.__n.freeze) { $('time').textContent = clock(T); $('wait').textContent = num(w.i + w.d); const l = dep10(); $('lateline').style.visibility = l == null ? 'hidden' : ''; $('late').textContent = l == null ? '' : l < 1 ? 'On time' : span(l); $('late').nextSibling.textContent = l < 1 ? ', a typical flight leaving now' : ' late, a typical flight leaving now'; $('lateline').classList.toggle('bad', l > 30); if (mode == 'bali' && !story) { $('scrub').value = T; pulse(); } }
  if (dt > .045) { if (++slowF > 50 && cap > 1 && !window.__n.freeze) { cap = Math.max(1, cap * .8); slowF = 0; resize(); } } else if (slowF) slowF--;
}
window.__n = { S, get story() { return story; }, frame, eu, duty, apply, get wrld() { return wrld; } };
if (r) {
  r.setClearColor(0xd5e8ef); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.shadowMap.autoUpdate = false; wrld = await world(small); scene.add(wrld.g); air = new Airport(scene, wrld, small); rig = new Rig(cam, $('c')); apply(); rig.go(VIEW.near()); rig.snap(); resize(); $('load').hidden = true; requestAnimationFrame(frame); const h = location.hash.slice(1); if (['europe', 'duty', 'findings'].includes(h)) tab(h); else if (!calm && h != 'bali') tell();
} else { apply(); $('load').hidden = true; tab('europe'); (function lp(t) { requestAnimationFrame(lp); if (mode == 'europe') eu.tick(.016); })(0); }
