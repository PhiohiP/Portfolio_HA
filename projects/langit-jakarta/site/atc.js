// The controller game. Satellite positions drift away; the radar sweep is what you can trust.
import { THREE, geo, RUNWAYS, ICE, RED } from './view.js';
import { PLANE, planeMat } from './traffic.js';

const T0 = new THREE.Vector2(...geo(RUNWAYS[1][2], RUNWAYS[1][3])), T1 = new THREE.Vector2(...geo(RUNWAYS[1][0], RUNWAYS[1][1])); // threshold of 25R, and its far end
const FIN = T1.clone().sub(T0).normalize(), OUT = FIN.clone().negate(), SIDE = new THREE.Vector2(-FIN.y, FIN.x), FINH = Math.atan2(FIN.y, FIN.x);
const Y = 3, RATE = 10, SWEEP = 1.6, SEP = 5.56, NEAR = 9, CONE = [9, 36], SPREAD = .352, V = .128; // km, km/s. 5.56 km is 3 nautical miles
const NAMES = ['ALPHA', 'BRAVO', 'CIPTA', 'DELTA', 'ELANG', 'FAJAR', 'GARIS', 'HUJAN', 'INTAN', 'JALAK', 'KILAT', 'LANGIT', 'MELATI', 'NURI', 'OMBAK', 'PINUS'];
export const RANKS = [[0, 'Trainee'], [3, 'Assistant'], [9, 'Controller'], [15, 'Supervisor'], [20, 'Tower chief']], rank = n => RANKS.filter(r => n >= r[0]).pop()[1];
const wrap = a => { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a; }, clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const along = (x, z) => (x - T0.x) * OUT.x + (z - T0.y) * OUT.y, off = (x, z) => (x - T0.x) * SIDE.x + (z - T0.y) * SIDE.y;
const inCone = (x, z) => { const a = along(x, z); return a > CONE[0] + 2 && a < CONE[1] && Math.abs(off(x, z)) < (a - CONE[0]) * SPREAD; };
const spot = (d, w) => T0.clone().addScaledVector(OUT, d).addScaledVector(SIDE, w);

export class Game {
  constructor(scene, ui) {
    this.ui = ui; this.g = new THREE.Group(); this.g.visible = false; scene.add(this.g); this.P = []; this.box = { x0: -70, x1: 70, z0: -60, z1: 60 }; this.big = 4;
    this.cone = this.poly([spot(CONE[0], 0), spot(CONE[1], 9.5), spot(CONE[1], -9.5)], 0x9fd0f0, .13); this.mid = this.line([spot(0, 0), spot(CONE[1], 0)], 0xffffff, .5, true);
    const arrow = d => this.line([spot(d + 2.2, 2), spot(d, 0), spot(d + 2.2, -2)], 0xffffff, .75); this.g.add(this.cone, this.mid, this.line([spot(CONE[0], 0), spot(CONE[1], 9.5), spot(CONE[1], -9.5), spot(CONE[0], 0)], 0x9fd0f0, .5), arrow(29), arrow(24), arrow(19));
    this.sweep = this.wedge(); this.g.add(this.sweep); this.pairs = [...Array(5)].map(() => { const l = this.line([new THREE.Vector2(), new THREE.Vector2()], 0xff3b2f, .9, true); l.visible = false; this.g.add(l); return l; });
    this.target = this.ring(0xffffff); this.target.position.set(spot(30, 0).x, Y, spot(30, 0).y); this.g.add(this.target);
  }
  mat(c, o) { return new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: o, depthWrite: false, side: THREE.DoubleSide }); }
  poly(P, c, o) { const s = new THREE.BufferGeometry(); s.setAttribute('position', new THREE.Float32BufferAttribute(P.flatMap(p => [p.x, Y - 1, p.y]), 3)); s.setIndex([...Array(P.length - 2)].flatMap((_, i) => [0, i + 1, i + 2])); return new THREE.Mesh(s, this.mat(c, o)); }
  ring(c) { const r = new THREE.Mesh(new THREE.RingGeometry(2.7, 3.05, 40), this.mat(c, 0)); r.rotation.x = -Math.PI / 2; return r; }
  line(P, c, o, dash) { const m = { color: c, transparent: true, opacity: o, depthWrite: false }, l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(P.map(p => new THREE.Vector3(p.x, Y - .9, p.y))), dash ? new THREE.LineDashedMaterial({ ...m, dashSize: 1.4, gapSize: 1.2 }) : new THREE.LineBasicMaterial(m)); l.computeLineDistances(); l.frustumCulled = false; return l; }
  wedge() { // a bright edge with 40 degrees of afterglow
    const P = [], C = [], n = 40, R = 125; for (let i = 0; i < n; i++) { const a = -i * .0175, b = -(i + 1) * .0175, k = (1 - i / n) ** 2 * .17; P.push(0, Y - 1.2, 0, Math.cos(a) * R, Y - 1.2, Math.sin(a) * R, Math.cos(b) * R, Y - 1.2, Math.sin(b) * R); for (let j = 0; j < 3; j++) C.push(.62 * k, .82 * k, .94 * k); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, depthTest: false })); m.frustumCulled = false;
    m.add(this.line([new THREE.Vector2(0, 0), new THREE.Vector2(R, 0)], 0x9fd0f0, .55)); return m;
  }
  move(l, a, b) { const q = l.geometry.attributes.position; q.setXYZ(0, a[0], Y - .5, a[1]); q.setXYZ(1, b[0], Y - .5, b[1]); q.needsUpdate = true; l.computeLineDistances(); }

  start(hard) {
    this.clear(); Object.assign(this, { hard, on: true, t: 0, landed: 0, streak: 0, best: 0, lives: 3, spawned: 0, next: 0, sel: null, id: Math.floor(Math.random() * 16), touched: false, told: {}, beat: 0, skip: false, flash: 0, close: new Set() });
    this.g.visible = true; this.hud(); this.say(hard ? 'It starts quiet. Three mistakes and the shift is over.' : 'Tap inside the cone, on the pulsing ring.');
  }
  clear() { this.P.forEach(p => this.kill(p)); this.P = []; }
  stop() { this.on = false; this.g.visible = false; this.clear(); this.ui.labels([]); }
  say(t) { this.ui.say(t); }
  hud() { this.ui.hud({ landed: this.landed, lives: this.lives, streak: this.streak, hard: this.hard, total: 3 }); }
  mistake(t) { this.streak = 0; this.why = t; if (this.hard) this.lives--; this.ui.sound?.('bad'); this.say(t); this.hud(); if (this.hard && this.lives <= 0) this.finish(); }
  finish() { this.on = false; this.ui.labels([]); this.clear(); this.pairs.forEach(l => { l.visible = false; }); this.ui.done({ why: this.why, hard: this.hard, landed: this.landed, best: this.best, t: Math.round(this.t) }); }

  // Aircraft enter at the edge of what the player can see, away from the others
  entry() {
    const { x0, x1, z0, z1 } = this.box, easy = [[.92, .92], [.95, .06], [.30, .04]], at = (u, v) => [x0 + (x1 - x0) * u, z0 + (z1 - z0) * v];
    if (!this.hard) { const [x, z] = at(...easy[this.spawned % 3]), k = Math.min(1, (this.spawned ? 46 : 30) / Math.hypot(x - 20, z)); return [20 + (x - 20) * k, z * k]; }
    let best = null, far = -1; for (let i = 0; i < 24; i++) { const s = Math.random(), e = Math.random() * 4 | 0, p = at(...[[s, .02], [s, .98], [.02, s], [.98, s]][e]); const d = Math.min(...this.P.map(q => Math.hypot(q.x - p[0], q.z - p[1])), 60, Math.hypot(p[0] - T0.x, p[1] - T0.y)); if (d > far) { far = d; best = p; } } return best;
  }
  spawn() {
    const [x, z] = this.entry(), h = Math.atan2(-4 - z, 22 - x) + (this.hard ? (Math.random() - .5) * .5 : 0), a = Math.random() * 6.28;
    const p = { n: NAMES[this.id++ % NAMES.length], x, z, h, th: h, rx: x, rz: z, rh: h, spd: V, est: false, hist: [], warn: 0, seen: 0, born: this.t, drift: [Math.cos(a), Math.sin(a)], alt: 6000 + Math.round(Math.random() * 6) * 500 };
    p.M = new THREE.Mesh(PLANE, planeMat()); p.ring = this.ring(0xffffff); p.gm = new THREE.Mesh(new THREE.RingGeometry(1, 1.35, 4), this.mat(0xff3b2f, .85)); p.gm.rotation.x = -Math.PI / 2; p.gl = this.line([new THREE.Vector2(), new THREE.Vector2()], 0xff3b2f, .35, true); p.way = this.line([new THREE.Vector2(), new THREE.Vector2()], 0xdcecf7, .7, true); p.way.visible = false;
    p.dots = [...Array(5)].map((_, i) => { const d = new THREE.Mesh(new THREE.CircleGeometry(.42, 10), this.mat(0xdcecf7, .55 - i * .1)); d.rotation.x = -Math.PI / 2; d.visible = false; return d; });
    this.g.add(p.M, p.ring, p.gm, p.gl, p.way, ...p.dots); this.P.push(p); this.spawned++; if (!this.sel) this.sel = p;
  }
  kill(p) { this.g.remove(p.M, p.ring, p.gm, p.gl, p.way, ...p.dots); p.M.material.dispose(); if (this.sel == p) this.sel = null; }
  drop(p) { this.kill(p); this.P.splice(this.P.indexOf(p), 1); }

  tap(x, z, reach) {
    if (!this.on) return; let best = null, d = reach; for (const p of this.P) { if (p.est) continue; const q = Math.hypot(p.rx - x, p.rz - z); if (q < d) { d = q; best = p; } }
    if (best && best != this.sel) { this.sel = best; return; } const s = this.sel; if (!s || s.est || best) return;
    s.to = [x, z]; s.steep = false; this.touched = true; const deg = Math.round((Math.atan2(x - s.x, -(z - s.z)) * 180 / Math.PI + 360) % 360 / 5) * 5 % 360 || 360; this.say(`${s.n}, radar heading ${String(deg).padStart(3, '0')}.`);
  }
  key(e) {
    if (!this.on) return false;
    if (e.key == 'Tab') { const L = this.P.filter(p => !p.est); if (L.length) this.sel = L[(L.indexOf(this.sel) + 1) % L.length]; return true; }
    const k = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (!k || !this.sel || this.sel.est) return false; this.sel.to = null; this.sel.th = wrap(this.sel.th + k * .175); this.touched = true; return true;
  }
  establish(p) { p.est = true; p.to = null; this.flash = 1; if (this.sel == p) this.sel = this.P.find(q => !q.est) || null; this.ui.sound?.('ok'); this.say(`${p.n} is on the landing beam. It needs no GPS from here.`); }

  tick(dt) {
    if (!this.on) return; const S = dt * RATE; this.t += dt; this.next -= dt; this.flash = Math.max(0, this.flash - dt * 1.6);
    const cap = this.hard ? Math.min(8, 3 + Math.floor(this.landed / 3)) : 3; if (this.next <= 0 && (this.hard ? this.P.length < cap : this.spawned < 3)) { this.spawn(); this.next = this.hard ? this.spawned < 2 ? 1.5 : Math.max(5, 10 - this.landed * .3) : 10; }
    const ang = this.t / SWEEP * 2 * Math.PI, beat = Math.floor(this.t / SWEEP); this.sweep.rotation.y = -ang;
    if (beat != this.beat) { this.beat = beat; this.ui.sound?.('tick'); const was = this.skip; this.skip = this.hard && this.landed >= 6 && !was && Math.random() < .14; if (this.skip) this.say('The radar missed a sweep. Remember where they were heading.');
      for (const p of this.P) if (p.dark) p.dark--; const L = this.P.filter(p => !p.est && !p.dark); if (this.hard && this.landed >= 4 && L.length > 1 && !this.P.some(p => p.dark) && Math.random() < .12) { const p = L[Math.random() * L.length | 0]; p.dark = 4; this.say(`${p.n} dropped off radar. Go by its last heading.`); } }
    this.sweep.visible = !this.skip;
    for (const p of [...this.P]) {
      if (p.est) {
        const a = along(p.x, p.z); p.th = FINH - clamp(off(p.x, p.z) * .16, -.6, .6); p.spd += (.1 - p.spd) * Math.min(1, dt * .3); p.k = clamp(a / CONE[1], 0, 1);
        if (a < .4) { this.landed++; this.streak++; this.best = Math.max(this.best, this.streak); this.ui.sound?.('land', [T0.x, T0.y]); this.say(`${p.n} is down.${this.landed == 1 && !this.hard ? ' Nobody needed a satellite.' : ''}`); this.drop(p); this.hud(); if (!this.hard && this.landed >= 3) return this.finish(); continue; }
      } else if (p.to) { const dx = p.to[0] - p.x, dz = p.to[1] - p.z; p.th = Math.atan2(dz, dx); if (Math.hypot(dx, dz) < 1.6) { const cone = inCone(...p.to); p.to = null; if (cone) { this.establish(p); continue; } } }
      const w = (p.est ? .09 : .052) * S; p.h += clamp(wrap(p.th - p.h), -w, w); p.x += Math.cos(p.h) * p.spd * S; p.z += Math.sin(p.h) * p.spd * S;
      if (!p.est) {
        const inside = inCone(p.x, p.z), turn = Math.abs(wrap(p.h - FINH)); if (inside && turn < .8 && !(p.to && inCone(...p.to))) { this.establish(p); continue; }
        if (p.in && !inside && !p.to) this.say(`${p.n} crossed the cone too steeply. Bring it in from the wide end.`); p.in = inside;
        const { x0, x1, z0, z1 } = this.box, m = 9; if (p.x < x0 - m || p.x > x1 + m || p.z < z0 - m || p.z > z1 + m) { this.drop(p); if (!this.hard) this.spawned--; this.mistake(`${p.n} left your airspace. The next sector sends its regards.`); if (!this.on) return; continue; }
      }
      let q = (ang - Math.atan2(p.z, p.x)) % (2 * Math.PI); if (q < 0) q += 2 * Math.PI; p.lit = Math.max(0, (p.lit || 0) - dt * 2); if (!this.skip && !p.dark && q < dt / SWEEP * 2 * Math.PI + .02) { p.hist.unshift([p.rx, p.rz]); p.hist.length = Math.min(5, p.hist.length); p.rx = p.x; p.rz = p.z; p.rh = p.h; p.lit = 1; }
    }
    this.separation(); if (this.on) this.draw();
  }
  // Warn when two courses will meet within a minute of flight, and count it when they are closer than 3 nautical miles
  separation() {
    for (const p of this.P) p.warn = 0; let n = 0;
    for (let i = 0; i < this.P.length; i++) for (let j = i + 1; j < this.P.length; j++) {
      const a = this.P[i], b = this.P[j]; if (a.est && b.est) continue; const k = a.n + b.n, dx = b.x - a.x, dz = b.z - a.z, d = Math.hypot(dx, dz), both = 1, vx = Math.cos(b.h) * b.spd - Math.cos(a.h) * a.spd, vz = Math.sin(b.h) * b.spd - Math.sin(a.h) * a.spd, t = clamp(-(dx * vx + dz * vz) / Math.max(1e-6, vx * vx + vz * vz), 0, 75), miss = Math.hypot(dx + vx * t, dz + vz * t);
      if (d < NEAR * both || miss < SEP * both) { a.warn = b.warn = 1; if (n < this.pairs.length) { const l = this.pairs[n++]; l.visible = true; this.move(l, [a.rx, a.rz], [b.rx, b.rz]); } }
      if (d < SEP * both) { if (!this.close.has(k)) { this.close.add(k); this.mistake(`${a.n} and ${b.n} came closer than 3 nautical miles.${this.hard ? '' : ' This round, that is free.'}`); if (!this.on) return; } } else if (d > NEAR) this.close.delete(k);
    }
    for (; n < this.pairs.length; n++) this.pairs[n].visible = false;
  }
  draw() {
    const L = [], u = this.big / 4.2; this.cone.material.opacity = .13 + this.flash * .35; this.mid.material.opacity = .5 + this.flash * .5;
    const hint = !this.touched && this.P.length; this.target.visible = !!hint; if (hint) { const k = (this.t * .8) % 1; this.target.scale.setScalar(u * (.7 + k * .8)); this.target.material.opacity = 1 - k; }
    for (const p of this.P) {
      const y = Y + (p.est ? p.k * 2 : 2), lost = Math.max(0, this.t - p.born - 7), far = Math.min(13, lost * .8), me = p == this.sel;
      if (lost > 0 && this.touched && !this.told.drift && !p.est) { this.told.drift = 1; this.say('In this game, GPS now drifts. Trust the radar.'); }
      p.M.position.set(p.rx, y, p.rz); p.M.rotation.set(0, -p.rh - Math.PI / 2, 0); p.M.scale.setScalar(this.big); p.M.material.color.copy(p.warn ? RED : ICE).multiplyScalar(p.dark ? .3 : .75 + (p.lit || 0) * 1.1);
      p.ring.position.set(p.rx, y - .3, p.rz); p.ring.scale.setScalar(u); p.ring.material.opacity = me ? .95 : p.warn ? .8 : 0; p.ring.material.color.set(p.warn ? 0xff3b2f : 0xffffff);
      const gx = p.x + p.drift[0] * far + Math.sin(this.t * .7 + p.born) * Math.min(2, far * .3), gz = p.z + p.drift[1] * far + Math.cos(this.t * .5 + p.born) * Math.min(2, far * .3), ghost = !p.est && far > 5.2 * u;
      p.gm.visible = p.gl.visible = ghost; if (ghost) { p.gm.position.set(gx, Y, gz); p.gm.scale.setScalar(u); this.move(p.gl, [p.rx, p.rz], [gx, gz]); }
      p.dots.forEach((d, i) => { const h = p.hist[i]; d.visible = !!h; if (h) { d.position.set(h[0], Y, h[1]); d.scale.setScalar(u); } });
      p.way.visible = !p.est && (!!p.to || me); if (p.way.visible) this.move(p.way, [p.rx, p.rz], p.to || [p.x + Math.cos(p.th) * 16, p.z + Math.sin(p.th) * 16]);
      const ft = Math.round((p.est ? p.k * 3000 : 3000 + (p.alt - 3000) * clamp((Math.hypot(p.x - 25, p.z) - 5) / 50, 0, 1)) / 100) * 100; L.push({ p: [p.rx, y, p.rz], name: p.n, dark: p.dark, sub: p.dark ? 'no radar' : p.est ? `landing, ${ft} ft` : `${ft} ft, ${Math.round(p.spd * 3600 / 1.852 / 5) * 5} kt`, warn: p.warn, me, ghost: ghost ? [gx, Y, gz] : null, tell: !this.hard && far > 6 });
    }
    this.ui.labels(L);
  }
}
