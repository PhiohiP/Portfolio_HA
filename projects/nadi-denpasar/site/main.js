import * as THREE from 'three';
import { world } from './world.js';
import { terminal, FL, HALL } from './terminal.js';
import { plants } from './plants.js';
import { Street } from './street.js';
import { Airport } from './crowd.js';
import { Rig } from './rig.js';
import { Walker } from './walk.js';
import { flightsOf, simulate, BACKUPS } from './bali.js';
import { median } from './model.js';
import { Europe } from './europe.js';
import { Shift } from './shift.js';
import { findings } from './findings.js';
import * as sound from './sound.js';

const $ = i => document.getElementById(i), body = document.body, W = () => innerWidth, H = () => innerHeight, tall = () => W() < 761, small = Math.min(W(), H()) < 700 || (navigator.maxTouchPoints > 1 && /Mobi|Android|iPhone|iPad/.test(navigator.userAgent)), calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
export const clock = m => { m = Math.floor(m) % 1440; return `${String(m / 60 | 0).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`; }, span = m => m < 89.5 ? `${Math.round(m)} min` : `${Math.floor(Math.round(m / 5) * 5 / 60)} h ${String(Math.round(m / 5) * 5 % 60).padStart(2, '0')}`, num = n => Math.round(n).toLocaleString('en-US');
const day = await (await fetch('day.json')).json(), F0 = flightsOf(day), T0 = 300, T1 = 1800, BRU = 4.1;
let r; try { r = new THREE.WebGLRenderer({ canvas: $('c'), antialias: !small, powerPreference: 'high-performance' }); } catch { body.classList.add('flat'); }
let mode = 'play', T = 400, play = true, speed = 120, res, base, W0, TR, ST, air, rig, walker, shift, story = null, cap = Math.min(devicePixelRatio, small ? 1.4 : 1.75), plan = { down: true, slow: BRU, back: 1800, on: {} }, t = 0;
const cam = new THREE.PerspectiveCamera(50, 1, .25, 60000), scene = new THREE.Scene(), solve = p => simulate(F0, p), backAt = () => plan.back >= 1800 ? 1e9 : plan.back;
const VIEW = { near: { c: [-74, 6, -640], a: PIa(.42), e: .50, d: 118 }, wide: { c: [-40, 0, -420], a: PIa(2.9), e: .26, d: 980 }, gate: { c: [-78, 8, -745], a: .28, e: .16, d: 120 } }; function PIa(v) { return v; }

/* ---- the plan and its result ---- */
function show(rs) { res = rs; ST?.load(rs); air?.load({ i: rs.r.i, d: rs.r.d }); beats = null; }
function apply() {
  const p = { ...plan, back: backAt() }; base = solve({ ...p, on: {} }); show(solve(p));
  $('slowv').textContent = plan.slow.toFixed(1) + '×'; $('slowh').textContent = Math.abs(plan.slow - BRU) < .05 ? 'As at Brussels on the first day' : Math.abs(plan.slow - 3) < .05 ? 'As at Berlin on the first day' : ''; $('backv').textContent = plan.back >= 1800 ? 'not today' : plan.back >= 1440 ? clock(plan.back) + ' next day' : clock(plan.back); body.classList.toggle('nil', !plan.down); const any = Object.values(plan.on).some(Boolean);
  $('opts').querySelectorAll('label').forEach(l => { const k = l.dataset.k, q = solve({ ...p, on: { ...plan.on, [k]: !plan.on[k] } }), d = plan.on[k] ? q.typical - res.typical : res.typical - q.typical; l.querySelector('em').textContent = !plan.down ? '' : d < 1 ? 'no gain' : `−${span(d)}`; });
  $('sum').innerHTML = !plan.down ? '<b>On time</b>A normal day.' : `<b>${res.typical < 1 ? 'On time' : span(res.typical) + ' late'}</b>a typical flight${any ? `, instead of ${span(base.typical)}` : ''}`; $('fold').innerHTML = `Plan <span>${res.typical < 1 ? 'on time' : span(res.typical) + ' late'}</span>`;
}
$('opts').innerHTML = BACKUPS.map(b => `<label data-k="${b.id}"><input type="checkbox"><b>${b.name}</b><em></em></label>`).join(''); $('opts').onchange = e => { plan.on = { ...plan.on, [e.target.closest('label').dataset.k]: e.target.checked }; sound.ding(e.target.checked); apply(); }; $('down').onchange = e => { plan.down = e.target.checked; sound.ding(!plan.down); apply(); }; $('slow').value = BRU; $('slow').oninput = e => { plan.slow = +e.target.value; apply(); }; $('back').value = 30; $('back').oninput = e => { plan.back = e.target.value * 60; apply(); };
const fold = v => { $('plan').classList.toggle('shut', v); $('fold').setAttribute('aria-expanded', !v); }; $('fold').onclick = () => fold(!$('plan').classList.contains('shut')); if (tall()) fold(true);

/* ---- the pulse strip ---- */
let beats = null; const QRS = [0, .06, -.12, .2, 1, -.42, .1, .03, 0];
function pulse() {
  const c = $('strip'), k = Math.min(2, devicePixelRatio), w = c.clientWidth, h = c.clientHeight; if (!w) return; if (beats?.w != w) { const X = v => (v - T0) / (T1 - T0) * w, mk = g => { const a = new Float32Array(w + 1), late = new Uint8Array(w + 1); for (const f of res.F) { const v = g(f); if (v == null || v > T1) continue; const x = Math.round(X(v)); for (let i = 0; i < QRS.length; i++) if (x + i - 4 >= 0 && x + i - 4 <= w) { a[x + i - 4] += QRS[i] * (f.w ? 1.25 : .9); if (v - f.t > 15) late[x + i - 4] = 1; } } return { a, late }; }; beats = { w, X, plan: mk(f => f.t), real: mk(f => f.dep) }; c.width = w * k; c.height = h * k; }
  const g = c.getContext('2d'); g.setTransform(k, 0, 0, k, 0, 0); g.clearRect(0, 0, w, h); const now = beats.X(T), y = v => h - 9 - Math.max(-6, Math.min(h * .82, v * h * .26)), draw = (s, col, x0, x1, lw, only) => { g.beginPath(); g.strokeStyle = col; g.lineWidth = lw; g.lineJoin = 'round'; let on = false; for (let x = Math.max(0, x0 | 0); x <= Math.min(w, x1); x++) { if (only && !(s.late[x] || s.late[x + 1])) { on = false; continue; } on ? g.lineTo(x, y(s.a[x])) : g.moveTo(x, y(s.a[x])); on = true; } g.stroke(); }; g.globalAlpha = .3; draw(beats.plan, '#f7efe0', 0, w, 1.2); g.globalAlpha = .35; draw(beats.real, '#ff7046', now, w, 1.2, true); g.globalAlpha = 1; draw(beats.real, '#f7efe0', 0, now, 1.7); draw(beats.real, '#ff7046', 0, now, 1.9, true); g.fillStyle = '#f2b21d'; g.fillRect(now - 1, 0, 2, h - 2);
}
$('scrub').oninput = e => { T = +e.target.value; }; const setPlay = v => { play = v; $('play').textContent = v ? 'Pause' : 'Play'; }; $('play').onclick = () => { if (T >= T1 - 1) T = T0; setPlay(!play); }; const setSpeed = v => { speed = v; $('speed').textContent = v + '×'; }, SP = [60, 120, 480]; $('speed').onclick = () => setSpeed(SP[(SP.indexOf(speed) + 1) % 3]);
let view = 'near'; const look = v => { view = v; $('view').textContent = v == 'near' ? 'Whole airport' : 'Inside the hall'; if (rig) { const o = VIEW[v], q = { ...o, d: o.d * (tall() ? 1.45 : 1) }; rig.a += Math.round((o.a - rig.a) / 2 / Math.PI) * 2 * Math.PI; rig.go(q); rig.drift = !calm; } }; $('view').onclick = () => look(view == 'near' ? 'wide' : 'near');
$('ask').onclick = () => { $('what').hidden = !$('what').hidden; }; $('what').onclick = e => { if (e.target.tagName == 'BUTTON') $('what').hidden = true; if (e.target.id == 'again') tell(); }; $('snd').onclick = () => { const on = sound.toggle(); $('snd').setAttribute('aria-pressed', on); $('snd').textContent = on ? 'Sound on' : 'Sound off'; };

/* ---- modes ---- */
const veil = () => { const e = $('veil'); e.classList.remove('go'); void e.offsetWidth; e.classList.add('go'); };
export const S = { $, body, get T() { return T; }, set T(v) { T = v; }, get res() { return res; }, get street() { return ST; }, get rig() { return rig; }, get walker() { return walker; }, get mode() { return mode; }, setPlay, setSpeed, get speed() { return speed; }, look, VIEW, clock, span, num, solve, show, F0, BRU, tall, tab, veil, day, sound, scene, cam, get plan() { return plan; }, set plan(v) { plan = v; }, use(p) { plan = { down: true, slow: BRU, back: 1800, on: {}, ...p }; $('down').checked = plan.down; $('slow').value = plan.slow; $('back').value = plan.back / 60; $('opts').querySelectorAll('label').forEach(l => { l.querySelector('input').checked = !!plan.on[l.dataset.k]; }); apply(); }, tell };
const eu = new Europe(S);
function tab(m) { if (story) story.end(true); $('what').hidden = true; const was = mode; mode = m; veil(); body.dataset.mode = m; document.querySelectorAll('nav button').forEach(b => b.setAttribute('aria-selected', b.dataset.m == m)); $('eu').hidden = m != 'europe'; $('find').hidden = m != 'findings'; $('card').hidden = true; if (walker) walker.on = m == 'play'; if (rig) rig.on = m == 'fly'; if (was == 'play' && m != 'play') shift.stop(); if (m == 'europe') eu.open(); if (m == 'findings') findings(S); if (m == 'fly' && r) { S.use({}); setSpeed(120); setPlay(true); if (T > 1500) T = 700; look('near'); rig.snap(); } if (m == 'play' && r) shift.open(); if (r) resize(); }
document.querySelectorAll('nav button').forEach(b => b.onclick = () => tab(b.dataset.m));
function resize() { if (r) { r.setPixelRatio(cap); r.setSize(W(), H(), false); cam.aspect = W() / H(); cam.fov = tall() ? 62 : 50; if (!tall() && mode == 'fly') cam.setViewOffset(W(), H(), W() * .07, 40, W(), H()); else cam.clearViewOffset(); cam.updateProjectionMatrix(); } beats = null; eu.size(); $('plan').style.bottom = tall() ? document.querySelector('footer').offsetHeight + 'px' : ''; } addEventListener('resize', resize);

/* ---- the opening: seven shots, few words ---- */
const mixv = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k), ease = k => k * k * (3 - 2 * k);
const SHOTS = [
  { s: 6.5, T: [352, 372], from: [-1850, 95, -120], to: [-1050, 70, -420], at: [[0, 40, -700], [-60, 24, -640]], say: '<i>Nadi Denpasar</i>', big: 1 },
  { s: 6, T: [404, 412], from: [-72.5, 1.7, -843], to: [-75.5, 2.5, -826], at: [[-79, 4.2, -800], [-79, 7, -780]], say: 'Bali, early morning.' },
  { s: 5.5, T: [420, 428], from: [-96, FL + 2.0, -671], to: [-88, FL + 2.6, -664], at: [[-76, FL + 4.4, -650], [-77, FL + 4.6, -648]], say: 'The airport has a pulse.' },
  { s: 5.5, T: [430, 436], cut: 1, from: [-120, FL + 2.7, -612.5], to: [-104, FL + 2.9, -612.5], at: [[-92, FL + 2.9, -602], [-70, FL + 2.9, -602]], say: 'Then check-in goes dark.' },
  { s: 7, T: [440, 1010], cut: 2, from: [-37.5, FL + 3.4, -671], to: [-37.5, FL + 7.6, -669], at: [[-88, FL + 1.0, -618], [-90, FL + 1.6, -612]], say: '<span id="live"></span>' },
  { s: 6.5, T: [1010, 1030], cut: 2, from: [-132, FL + 1.75, -627], to: [-122, FL + 1.75, -626], at: [[-112, FL + 1.25, -618], [-102, FL + 1.25, -616]], say: 'In September 2025 it happened in Brussels. A typical flight left <em>76 minutes late</em>.' }];
class Story {
  constructor() { this.k = -1; body.classList.add('story'); $('cap').hidden = false; $('card').hidden = true; walker.on = false; rig.on = false; S.use({ down: false }); this.next(); }
  next() { this.k++; this.t = 0; const s = SHOTS[this.k]; if (!s) return this.end(); veil(); if (this.k == 1) ST.po = .245 - t * .82 / ST.pl0; if (s.cut == 1) this.dark = 1; if (s.cut == 2 && this.dark != 2) { S.use({}); this.dark = 2; } $('line').innerHTML = s.say; $('line').className = s.big ? 'title' : ''; void $('line').offsetWidth; $('line').classList.add('in'); }
  tick(dt) { this.t += dt; const s = SHOTS[this.k], k = Math.min(1, this.t / s.s), e = s.T[1] - s.T[0] > 100 ? ease(k) : k; T = s.T[0] + (s.T[1] - s.T[0]) * e; cam.position.set(...mixv(s.from, s.to, ease(k) * .85 + k * .15)); cam.up.set(0, 1, 0); cam.lookAt(...mixv(s.at[0], s.at[1], ease(k))); if (this.dark == 1 && this.t > 1.6 && plan.down == false) { plan = { ...plan, down: true }; sound.ding(false); } if (this.k == 4) $('live').innerHTML = `${clock(T)}. <em>${num(ST.num(T).line)}</em> people in line.`; if (this.t > s.s) this.next(); }
  end(q) { story = null; body.classList.remove('story'); $('cap').hidden = true; if (!q) tab('play'); }
}
function tell() { if (!r) return; if (mode != 'play') { tab('play'); } shift.stop(); story = new Story(); }
$('skip').onclick = () => story?.end();

/* ---- frame ---- */
const env = {}; function mirror() { const p = new THREE.PMREMGenerator(r), s = new THREE.Scene(), d = W0.g.getObjectByName('dome'); s.add(d.clone()); const g = new THREE.Mesh(new THREE.CircleGeometry(9, 24).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: new THREE.Color('#5d6146').multiplyScalar(.12 + .7 * Math.min(1, W0.sun.intensity / 3)) })); g.position.y = -.6; s.add(g); const e = p.fromScene(s, 0, .1, 100); env.t?.dispose(); env.t = e; scene.environment = e.texture; scene.environmentIntensity = .5; p.dispose(); env.h = T; }
const cp = new THREE.Vector3(), cut = { value: 0 }; let last = 0, ticks = 0, slowF = 0; const lateNow = () => { const L = res.F.filter(f => !f.x && f.dep > T - 40 && f.dep <= T + 20).map(f => f.late); return L.length ? median(L) : null; }; let badv = 0;
function frame(now) {
  const dt = Math.max(0, Math.min(.05, (now - last) / 1000 || .016)); last = now; ticks++; if (!window.__n?.freeze) requestAnimationFrame(frame); if (mode == 'findings' || document.hidden) return; if (mode == 'europe') { eu.tick(dt); return; } t += dt;
  if (story) { if (!window.__n.hold) story.tick(dt); } else if (play) { T = Math.min(T1, T + dt * speed / 60); if (T >= T1 && mode == 'fly') setPlay(false); } const h = T / 60 % 24, lit = W0.light(h); W0.U.t.value += dt; if (env.h == null || Math.abs(T - env.h) > 45) mirror();
  if (mode == 'play' && !story) { walker.tick(dt); shift.tick(dt, t); } else if (mode == 'fly') rig.tick(dt); const fly = mode == 'fly' && !story; cp.copy(fly ? rig.c : cam.position); W0.U.far.value = Math.max(4200, cam.position.y * 9); if (!fly) cut.value = 0; else cut.value += ((fly && cam.position.y > 34 ? 1 : 0) - cut.value) * Math.min(1, dt * 5); TR.meshes.steel.visible = cut.value < .5;
  if (ticks % 12 == 0 || badv == null) { const l = lateNow(); badv = l ?? badv * .9; } const crowdIn = play || story ? 1 : 0, on = plan.on, st = { down: plan.down !== false && T < backAt(), bad: plan.down === false ? 0 : badv, pace: story ? .5 : speed / 60 * .5 * crowdIn, lists: on.lists && T >= (on.lists === true ? 330 : on.lists), crew: on.crew && T >= (on.crew === true ? 480 : on.crew), dt, far: fly ? 1400 : 420, lod: fly ? cam.position.distanceTo(cp) > 90 ? 2 : undefined : undefined, wide: fly }; st.listAge = st.lists ? (T - (on.lists === true ? 330 : on.lists)) / 90 : 0;
  const N = ST.draw(t, T, cam, mode == 'play' && !story ? walker.me : null, st); ST.drive(t); air.fly(T); if (ticks % 3 == 0) sound.tick(N.line, st.down ? 1 : 0);
  const nt = W0.night; TR.mats.lamp.emissiveIntensity = .9 + nt * 1.6; TR.mats.ceil.emissiveIntensity = .13 + nt * .32; TR.mats.glass.emissive.set('#ffcf8f'); TR.mats.glass.emissiveIntensity = nt * .22; for (const l of ST.lights) l.intensity = 14 + nt * 150; scene.environmentIntensity = .55 - nt * .25; r.toneMappingExposure = .92 + nt * .28; body.classList.toggle('dark', nt > .5);
  if (lit || ticks % (fly ? 5 : 3) == 0 || ticks < 4) { W0.shade(fly ? rig.c : mode == 'play' && !story ? cp.set(walker.x, walker.y, walker.z) : cp, fly ? rig.d : story ? Math.min(900, Math.max(80, cam.position.length() * .4)) : 70); r.shadowMap.needsUpdate = true; }
  r.render(scene, cam);
  if (ticks % 5 == 0 || window.__n.freeze) { $('time').textContent = clock(T); $('wait').textContent = num(N.line + (fly ? 0 : 0)); const l = plan.down === false ? 0 : lateNow(); $('late').textContent = l == null ? 'No' : l < 1 ? 'No' : span(l); $('lateline').classList.toggle('bad', l > 30); if (fly) { $('scrub').value = T; pulse(); } }
  if (dt > .042) { if (++slowF > 45 && !window.__n.freeze) { slowF = 0; if (ST.q > .5) ST.q -= .25; else if (cap > .8) { cap = Math.max(.8, cap * .84); resize(); } } } else if (slowF) slowF--;
}
window.__n = { S, get story() { return story; }, frame, eu, get shift() { return shift; }, get walker() { return walker; }, get W0() { return W0; }, r, tell };
if (r) {
  r.setClearColor(0xcfe6ee); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.shadowMap.autoUpdate = false; r.toneMapping = THREE.ACESFilmicToneMapping; const say = s => { $('load').querySelector('b').textContent = s; return new Promise(q => setTimeout(q, 20)); };
  await say('Drawing the island'); W0 = await world(small); scene.add(W0.g); await say('Raising the roof'); TR = terminal(small); scene.add(TR.g); for (const k of ['roof', 'ceil', 'kayon', 'white', 'gold', 'cloth', 'cloth2', 'poleng', 'lamp']) { const m = TR.mats[k]; m.onBeforeCompile = s => { s.uniforms.cut = cut; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vQ;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvQ=position;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vQ;uniform float cut;').replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>\nif(cut>.01&&vQ.x>-172.&&vQ.x<6.&&vQ.z>-722.&&vQ.z<-388.&&vQ.y>${k == 'roof' || k == 'ceil' ? '8.' : '12.6'}){if(fract(sin(dot(floor(gl_FragCoord.xy),vec2(12.9898,78.233)))*43758.5)<cut*1.02)discard;}`); }; }
  await say('Planting the garden'); const pr = M => { const q = []; for (let i = 0; i < (small ? 700 : 2400); i++) { const b = M.b[(i * 37) % M.b.length], x = b[1] + (i % 7 - 3) * 5, z = b[2] + (i % 5 - 2) * 6; if (Math.abs(z) < 330 && x > -1500 && x < 1500) continue; if (x > -650 && x < 480 && z > -900 && z < -330) continue; q.push([x, 0, z, .8 + (i % 9) * .06]); } return q; }; const Q = pr(W0.M); TR.spots.far = Q.filter((_, i) => i % 3); TR.spots.farT = Q.filter((_, i) => !(i % 3)); for (let i = 0; i < (small ? 500 : 1700); i++) { const a = Math.sin(i * 12.9898) * 43758.5, u = a - Math.floor(a), b = Math.sin(i * 78.233) * 12543.7, v = b - Math.floor(b); TR.spots.farT.push([1650 + u * 1300, 0, -2600 + v * 2300, 1.0 + u * .7]); } TR.spots.broad = TR.spots.frangi.filter((_, i) => i % 9 == 0).map(p => [p[0] + 6, p[1], p[2] + 5, p[3]]); const PL = plants(TR.spots, small, W0.U.t); scene.add(PL);
  await say('Letting people in'); ST = new Street(scene, TR, small, {}); ST.lights = [[-112, -630], [-44, -630], [-78, -470], [-110, -694], [-46, -694]].map(([x, z]) => { const l = new THREE.PointLight('#ffd9a6', 60, 95, 1.2); l.position.set(x, FL + (z < -680 ? 6.5 : 13), z); scene.add(l); return l; }); air = new Airport(scene, W0, small); rig = new Rig(cam, $('c')); rig.on = false; walker = new Walker(cam, $('c'), TR.road); shift = new Shift(S); apply(); resize(); $('load').hidden = true; body.classList.add('ready'); const h = location.hash.slice(1); if (['fly', 'europe', 'findings', 'play'].includes(h)) tab(h); else if (calm) tab('play'); else tell(); requestAnimationFrame(frame);
} else { apply(); $('load').hidden = true; tab('europe'); (function lp() { requestAnimationFrame(lp); if (mode == 'europe') eu.tick(.016); })(); }
