// Aircraft: where each one stands, taxis and flies, minute by minute.
import { THREE } from './world.js';
const rnd = i => { const x = Math.sin(i * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); }, TAU = Math.PI * 2;
const PIER = { i: -386, d: -346 };
const STANDS = [...Array.from({ length: 16 }, (_, i) => ({ k: 'i', x: -152 + i * 42, z: -262, a: 0 })), ...Array.from({ length: 9 }, (_, i) => ({ k: 'd', x: -522 + i * 38, z: -262, a: 0 })), ...Array.from({ length: 5 }, (_, i) => ({ k: 'd', x: -655, z: -290 - i * 38, a: Math.PI / 2 })), ...Array.from({ length: 11 }, (_, i) => ({ k: 'r', x: 535 + i * 42, z: -262, a: 0 })), ...Array.from({ length: 15 }, (_, i) => ({ k: 'r', x: -100 + i * 35, z: 296 - i * 1.2, a: Math.PI, s: 1 }))];
const lane = x => -153 - .042 * (x + 89), rw = x => 52 - (x + 711) * 85 / 2135 + (x < -711 ? 0 : 0);
const line = P => { const L = [0]; for (let i = 1; i < P.length; i++) L.push(L[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); return { P, L, len: L[L.length - 1] }; };
const at = (Q, s) => { const { P, L } = Q; s = Math.max(0, Math.min(Q.len, s)); let i = 1; while (i < P.length - 1 && L[i] < s) i++; const k = (s - L[i - 1]) / (L[i] - L[i - 1] || 1); return [P[i - 1][0] + (P[i][0] - P[i - 1][0]) * k, P[i - 1][1] + (P[i][1] - P[i - 1][1]) * k]; };
const round = (P, r) => { const o = [P[0]]; for (let i = 1; i < P.length - 1; i++) { const [a, b, c] = [P[i - 1], P[i], P[i + 1]], u = Math.min(r, Math.hypot(a[0] - b[0], a[1] - b[1]) / 2), v = Math.min(r, Math.hypot(c[0] - b[0], c[1] - b[1]) / 2), l = Math.hypot(a[0] - b[0], a[1] - b[1]) || 1, m = Math.hypot(c[0] - b[0], c[1] - b[1]) || 1, p = [b[0] + (a[0] - b[0]) / l * u, b[1] + (a[1] - b[1]) / l * u], q = [b[0] + (c[0] - b[0]) / m * v, b[1] + (c[1] - b[1]) / m * v]; for (let k = 0; k <= 6; k++) { const t = k / 6; o.push([(1 - t) ** 2 * p[0] + 2 * t * (1 - t) * b[0] + t * t * q[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * b[1] + t * t * q[1]]); } } o.push(P[P.length - 1]); return o; };

function plane(L, S, D) { // a plain airliner: length, span, body width
  const g = [], R = D / 2, tube = new THREE.LatheGeometry([[0, -.5], [.18, -.495], [.62, -.46], [.92, -.40], [1, -.34], [1, .20], [.86, .32], [.5, .43], [.16, .5], [0, .5]].map(([r, y]) => new THREE.Vector2(r * R, y * L)), 14); tube.rotateX(-Math.PI / 2); tube.rotateX(Math.PI); g.push([tube, 0]);
  const wing = (p, t, y, c) => { const s = new THREE.Shape(p.map(v => new THREE.Vector2(...v))), e = new THREE.ExtrudeGeometry(s, { depth: t, bevelEnabled: false }); e.rotateX(Math.PI / 2); e.translate(0, y, 0); g.push([e, c]); };
  const s = S / 2; wing([[0, -.13 * L], [s, .10 * L], [s, .135 * L], [.32 * s, .07 * L], [0, .07 * L]], .5, -R * .35, 0); wing([[0, -.13 * L], [-s, .10 * L], [-s, .135 * L], [-.32 * s, .07 * L], [0, .07 * L]].reverse(), .5, -R * .35, 0); const q = s * .36; wing([[0, .38 * L], [q, .455 * L], [q, .48 * L], [0, .465 * L], [-q, .48 * L], [-q, .455 * L]], .4, R * .4, 0);
  const f = new THREE.ExtrudeGeometry(new THREE.Shape([[.34 * L, R * .7], [.445 * L, R * .7 + D * 1.75], [.495 * L, R * .7 + D * 1.75], [.47 * L, R * .5]].map(v => new THREE.Vector2(...v))), { depth: .5, bevelEnabled: false }); f.rotateY(-Math.PI / 2); f.translate(.25, 0, 0); g.push([f, 1]);
  for (const e of [-1, 1]) { const c = new THREE.CylinderGeometry(D * .27, D * .22, D * 1.05, 10); c.rotateX(Math.PI / 2); c.translate(e * s * .34, -R * .95, -.055 * L); g.push([c, 0]); }
  for (const e of [-1, 1]) { const s = new THREE.BoxGeometry(.06, D * .085, L * .60); s.translate(e * R * .985, D * .10, -.02 * L); g.push([s, 2]); } { const s = new THREE.BoxGeometry(D * .52, D * .13, L * .02); s.translate(0, D * .20, -.425 * L); g.push([s, 2]); }
  const P = [], N = [], C = []; for (const [e, c] of g) { const m = e.index ? e.toNonIndexed() : e, p = m.attributes.position, n = m.attributes.normal; for (let i = 0; i < p.count; i++) { P.push(p.getX(i), p.getY(i) + D * .85, p.getZ(i)); N.push(n.getX(i), n.getY(i), n.getZ(i)); C.push(...(c == 1 ? [.80, .16, .08] : c == 2 ? [.03, .05, .08] : [.95, .96, .97])); } }
  const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); o.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); o.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); return o; }

export class Airport {
  constructor(scene, W, small) {
    const pm = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .35, metalness: .15 }); this.N = new THREE.InstancedMesh(plane(38, 35, 4), pm, 90); this.B = new THREE.InstancedMesh(plane(64, 60, 6), pm, 70); for (const m of [this.N, this.B]) { m.castShadow = true; m.frustumCulled = false; m.count = 0; scene.add(m); }
    this.R = new THREE.InstancedMesh(new THREE.RingGeometry(.95, 1, 56).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#ff3d10', transparent: true, opacity: .6, depthWrite: false }), 120); this.R.frustumCulled = false; this.R.count = 0; this.R.renderOrder = 2; scene.add(this.R); this.m = new THREE.Matrix4(); this.q = new THREE.Quaternion(); this.v = new THREE.Vector3(); this.s = new THREE.Vector3(); this.e = new THREE.Euler();
  }
  load(runs) {
    this.F = []; for (const k of ['i', 'd']) for (const f of runs[k].F) if (!f.x) this.F.push(f);
    this.F.sort((a, b) => a.t - b.t); const free = STANDS.map(() => -1e9); for (const f of this.F) { const go = f.t - 52, L = STANDS.map((s, j) => j).filter(j => free[j] < go && !(f.w && STANDS[j].a)); let j = L.filter(j => STANDS[j].k == f.k).sort((a, b) => rnd(a * 7 + f.t) - rnd(b * 7 + f.t))[0] ?? L.find(j => STANDS[j].k == 'r') ?? L[0]; f.st = j == null ? null : STANDS[j]; if (j != null) free[j] = f.dep + 4; if (f.st) this.paths(f); }
    
  }
  paths(f) {
    const s = f.st, x = s.x, z = s.z + (f.w ? 14 : 0) * (s.s ? -1 : 1), s0 = s.s ? 165 - x * .04 : lane(x), east = [[1205, s.s ? 100 : -160], [1243, -26], [1395, -32]];
    f.gx = s.a == Math.PI / 2 ? -601 : s.s ? (f.k == 'i' ? 100 : -300) : x; f.gz = s.a == Math.PI / 2 ? s.z : PIER[f.k]; f.px = x; f.pz = z; if (f.k == 'd' && f.gx > -210) f.gx = -230; if (f.k == 'i' && f.gx > 480) f.gx = 470;
    f.out_ = line(round(s.a == Math.PI / 2 ? [[x, z], [-716, z], [-716, -150], [-560, lane(-560)], [1000, lane(1000)], ...east] : s.s ? [[x, z], [x, 185 - x * .04], [560, 160], [660, 60], [663, 20], [1300, -28], [1395, -32]] : [[x, z], [x, s0], [1000, lane(1000)], ...east], 45));
    f.in_ = line(round(s.a == Math.PI / 2 ? [[-420, rw(-420)], [-690, rw(-690)], [-790, -60], [-716, -160], [-716, z], [x, z]] : s.s ? [[-60, rw(-60)], [-265, 40], [-265, 170], [x, 185 - x * .04], [x, z]] : [[-420, rw(-420)], [-690, rw(-690)], [-790, -60], [-720, -147], [-560, lane(-560)], [x, s0], [x, z]], 45));
  }
  where(f, T) { // position, height, heading and pitch of one aircraft; null when it is not here
    const dir = (Q, s, b) => { const p = at(Q, s - 6), q = at(Q, s + 6); return Math.atan2(-(q[0] - p[0]), -(q[1] - p[1])) + (b ? Math.PI : 0); }, land = f.t - 62, g0 = Math.PI / 2;
    if (T < land - 3 || T > f.dep + 14) return null; const st = f.st, park = [f.px, f.pz, 0, st.a == Math.PI / 2 ? -Math.PI / 2 : st.s ? Math.PI : 0, 0];
    if (T < land) { const k = (T - land + 3) / 3, x = 1150 + (1 - k) * 9000; return [x, rw(Math.min(x, 1424)) - (x > 1424 ? (x - 1424) * .04 : 0), Math.max(0, (x - 1150) * .052), g0, .03]; }
    if (T < land + 1) { const k = T - land, x = 1150 - (1150 + 420) * (1 - (1 - k) ** 1.7); return st.s && x < -60 ? [-60, rw(-60), 0, g0, 0] : [x, rw(x), 0, g0, 0]; }
    const ti = T - land - 1; if (ti < 8) { const s = f.in_.len * (1 - (1 - ti / 8) ** 1.3); return [...at(f.in_, s), 0, dir(f.in_, s), 0]; }
    if (T < f.dep) return park; const u = T - f.dep; if (u < 9) { const s = f.out_.len * Math.min(1, u < 1.5 ? u / 1.5 * 100 / f.out_.len : 100 / f.out_.len + (1 - 100 / f.out_.len) * ((u - 1.5) / 7.5)); return [...at(f.out_, s), 0, dir(f.out_, s, s < 90), 0]; }
    const r = u - 9, x = r < .8 ? 1395 - 1900 * (r / .8) ** 1.8 : -505 - (r - .8) * 5200, y = x > -505 ? 0 : (-505 - x) * .13 * Math.min(1, (-505 - x) / 500); return [x, x < -1465 ? 82 : rw(x), y, g0, x > -350 ? 0 : -.16];
  }
  fly(T) {
    let n = 0, b = 0, r = 0; for (const f of this.F) { if (!f.st) continue; const w = this.where(f, T); f.w_ = w; if (!w) continue; this.e.set(w[4] ? -w[4] : 0, w[3], 0, 'YXZ'); this.q.setFromEuler(this.e); this.m.compose(this.v.set(w[0], w[2], w[1]), this.q, this.s.setScalar(1)); f.w ? this.B.setMatrixAt(b++, this.m) : this.N.setMatrixAt(n++, this.m); if (T > f.t + 15 && T < f.dep && r < 120) { this.m.compose(this.v.set(w[0], 1.6, w[1]), this.q.identity(), this.s.setScalar(f.w ? 35 : 21.5)); this.R.setMatrixAt(r++, this.m); } }
    this.N.count = n; this.B.count = b; this.R.count = r; for (const m of [this.N, this.B, this.R]) m.instanceMatrix.needsUpdate = true;
  }
}
