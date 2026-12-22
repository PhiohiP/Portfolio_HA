// People and aircraft. One dot is one departing passenger; positions follow the queue model minute by minute.
import { THREE } from './world.js';
import { CUM } from './model.js';
const rnd = i => { const x = Math.sin(i * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); }, TAU = Math.PI * 2;
export const HALL = { // where the lines form. The first number of rows fits indoors, the rest stand outside
  i: { x: -22, w: 1.95, n: 59, z: -537, d: 2.2, in: 51, out: -694, curb: [-150, 130, -702], desk: -528, way: [[-76, -470, 70], [-60, -386, 60]], pier: -386 },
  d: { x: -498, w: 1.95, n: 48, z: -447, d: 2.2, in: 24, out: -514, curb: [-588, 86, -520], desk: -438, way: [[-545, -405, 60], [-520, -346, 40]], pier: -346 } };
const slot = (H, i, o) => { const r = Math.floor(i / H.n), c = i % H.n; o[0] = H.x - (r & 1 ? H.n - 1 - c : c) * H.w; o[1] = r < H.in ? H.z - r * H.d : H.out - (r - H.in) * H.d; };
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
  const P = [], N = [], C = []; for (const [e, c] of g) { const m = e.index ? e.toNonIndexed() : e, p = m.attributes.position, n = m.attributes.normal; for (let i = 0; i < p.count; i++) { P.push(p.getX(i), p.getY(i) + D * .85, p.getZ(i)); N.push(n.getX(i), n.getY(i), n.getZ(i)); c ? C.push(.05, .36, .46) : C.push(.97, .98, .98); } }
  const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); o.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); o.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); return o; }

export class Airport {
  constructor(scene, W, small) {
    this.max = 14000; const g = this.geo = new THREE.BufferGeometry(); this.pos = new Float32Array(this.max * 3); this.col = new Float32Array(this.max); g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('k', new THREE.BufferAttribute(this.col, 1).setUsage(THREE.DynamicDrawUsage));
    this.mat = new THREE.ShaderMaterial({ uniforms: { px: { value: 1 }, h: { value: 800 }, night: W.U.night, haze: W.U.haze, far: W.U.far }, vertexShader: 'attribute float k;uniform float px,h;varying float vk,vs,vd;void main(){vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;vd=-p.z;float s=2.15*projectionMatrix[1][1]*h*.5/-p.z;gl_PointSize=max(s,1.9*px);vs=s/px;vk=k;}',
      fragmentShader: `varying float vk,vs,vd;uniform float night,far;uniform vec3 haze;void main(){vec2 q=gl_PointCoord-.5;float d;if(vs>9.){float head=length(q-vec2(0.,-.27))-.12;vec2 b=vec2(q.x,max(abs(q.y-.13)-.16,0.));float body=length(b)-.17;d=min(head,body);}else d=length(q)-.40;float a=1.-smoothstep(-.02,.04,d);if(a<.3)discard;vec3 c=vk>1.5?mix(vec3(.30,.44,.49),vec3(.42,.50,.52),night):vk>.5?vec3(.93,.20,.05):vec3(.03,.13,.17);if(vs>9.)c*=.82+.36*(.5-q.y);gl_FragColor=vec4(mix(c,haze,1.-exp(-pow(vd/far,1.7))),1.);\n#include <colorspace_fragment>\n}` });
    this.pts = new THREE.Points(g, this.mat); this.pts.frustumCulled = false; this.pts.renderOrder = 3; scene.add(this.pts);
    const pm = new THREE.MeshLambertMaterial({ vertexColors: true }); this.N = new THREE.InstancedMesh(plane(38, 35, 4), pm, 90); this.B = new THREE.InstancedMesh(plane(64, 60, 6), pm, 70); for (const m of [this.N, this.B]) { m.castShadow = true; m.frustumCulled = false; m.count = 0; scene.add(m); }
    this.R = new THREE.InstancedMesh(new THREE.RingGeometry(.93, 1, 56).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#ff3d10', transparent: true, opacity: .95, depthWrite: false }), 120); this.R.frustumCulled = false; this.R.count = 0; this.R.renderOrder = 2; scene.add(this.R); this.m = new THREE.Matrix4(); this.q = new THREE.Quaternion(); this.v = new THREE.Vector3(); this.s = new THREE.Vector3(); this.e = new THREE.Euler();
  }
  /* runs: { i: result of run(), d: … }. People keep their place on screen when the plan changes. */
  load(runs, stands = true) {
    const n = Object.values(runs).reduce((s, r) => s + r.F.reduce((q, f) => q + (f.x ? 0 : f.pax), 0), 0), keep = this.P?.n == n ? this.P : null, P = this.P = { n, a: new Float32Array(n), s: new Float32Array(n), f: new Int16Array(n), x: keep?.x || new Float32Array(n).fill(NaN), z: keep?.z || new Float32Array(n), r: keep?.r || Float32Array.from({ length: n }, (_, i) => rnd(i)) }; this.F = []; let i = 0;
    for (const k of ['i', 'd']) for (const f of runs[k].F) {
      if (f.x) continue; const id = this.F.push(f) - 1, C = CUM[k], desk = Math.round(f.n); f.lo = i; let m = 0, o = 0; for (let j = 0; j < f.pax; j++, i++) { P.f[i] = id; const viaDesk = j < desk; const q = viaDesk ? (j + .5) / desk : (j - desk + .5) / (f.pax - desk); while (m < C.length - 1 && C[m] < q) m++; if (!viaDesk && j == desk) { m = 0; while (m < C.length - 1 && C[m] < q) m++; } P.a[i] = f.from + m + P.r[i]; if (viaDesk) { while (o < f.out.length - 1 && f.out[o] < (j + .5) * .985) o++; P.s[i] = Math.max(P.a[i] + .5, f.from + o + P.r[i]); } else P.s[i] = P.a[i] + 1.5; } f.hi = i;
    }
    this.F.sort((a, b) => a.t - b.t); const free = STANDS.map(() => -1e9); for (const f of this.F) { const go = f.t - 52, L = STANDS.map((s, j) => j).filter(j => free[j] < go && !(f.w && STANDS[j].a)); let j = L.filter(j => STANDS[j].k == f.k).sort((a, b) => rnd(a * 7 + f.t) - rnd(b * 7 + f.t))[0] ?? L.find(j => STANDS[j].k == 'r') ?? L[0]; f.st = j == null ? null : STANDS[j]; if (j != null) free[j] = f.dep + 4; if (f.st) this.paths(f); }
    this.byRun = runs; this.last = null;
  }
  paths(f) {
    const s = f.st, x = s.x, z = s.z + (f.w ? 14 : 0) * (s.s ? -1 : 1), s0 = s.s ? 165 - x * .04 : lane(x), east = [[1205, s.s ? 100 : -160], [1243, -26], [1395, -32]];
    f.gx = s.a == Math.PI / 2 ? -601 : s.s ? (f.k == 'i' ? 100 : -300) : x; f.gz = s.a == Math.PI / 2 ? s.z : HALL[f.k].pier; f.px = x; f.pz = z; if (f.k == 'd' && f.gx > -210) f.gx = -230; if (f.k == 'i' && f.gx > 480) f.gx = 470;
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
  step(T, still) {
    const P = this.P, dt = this.last == null ? 99 : Math.abs(T - this.last), jump = dt > 6 || this.last == null, reach = dt * 105, o = [0, 0], cnt = { i: 0, d: 0 }; this.last = T; let n = 0; const A = this.pos, C = this.col;
    for (const k of ['i', 'd']) { const H = HALL[k]; let q = 0; for (const f of this.byRun[k].F) {
      if (f.x || T < f.from - 1 || T > f.dep) { if (!f.x && f.lo != null) for (let i = f.lo; i < f.hi && f.live; i++) P.x[i] = NaN; f.live = 0; continue; } f.live = 1; const late = T > f.t + 15 ? 1 : 0;
      for (let i = f.lo; i < f.hi; i++) {
        const a = P.a[i], s = P.s[i], u = P.r[i], v = rnd(i + .5); let x, z, c = late;
        if (T < a) continue; if (T < s) { slot(H, q++, o); x = o[0] + (u - .5) * 1.1; z = o[1] + (v - .5) * 1.1; }
        else { const e = T - s; if (!late) c = 2; if (T > f.dep - 28 + u * 18) { if (T > f.dep - 25 + u * 18) { P.x[i] = NaN; continue; } x = f.px; z = f.pz - 20; } else if (e < 1.2) { x = H.x - u * H.n * H.w; z = H.desk; } else if (e < 2.4) { x = H.way[0][0] + (u - .5) * H.way[0][2]; z = H.way[0][1] + v * 8; } else if (e < 3.6) { x = H.way[1][0] + (u - .5) * H.way[1][2]; z = H.way[1][1] + v * 8; } else { x = f.gx + (u - .5) * (f.gx < -600 ? 10 : 30); z = f.gz + (v - .5) * (f.gx < -600 ? 28 : 10); } }
        if (P.x[i] != P.x[i]) { if (jump) { P.x[i] = x; P.z[i] = z; } else { P.x[i] = H.curb[0] + u * H.curb[1]; P.z[i] = H.curb[2] - v * 6; } } else if (jump) { P.x[i] = x; P.z[i] = z; } else { const dx = x - P.x[i], dz = z - P.z[i], l = Math.hypot(dx, dz), m = reach * (.8 + u * .5); if (l > m) { P.x[i] += dx / l * m; P.z[i] += dz / l * m; } else { P.x[i] = x; P.z[i] = z; } }
        if (n < this.max) { A[n * 3] = P.x[i]; A[n * 3 + 1] = 2.7; A[n * 3 + 2] = P.z[i]; C[n++] = c; }
      } } cnt[k] = q; }
    this.geo.setDrawRange(0, n); this.geo.attributes.position.needsUpdate = this.geo.attributes.k.needsUpdate = true; this.wait = cnt; this.fly(T); return cnt;
  }
}
