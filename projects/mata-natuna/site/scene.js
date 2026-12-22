import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { TLE } from './tle.js';
import { LAND } from './data.js';
import { GLB } from './models.js';
import { RAW, GAP } from './vessels.js';
import { makeSea, FLEET, DUR } from './sea.js';
import * as sim from './sim.js';
const $ = i => document.getElementById(i),
  R = Math.PI / 180,
  RE = 6378.137,
  still = matchMedia('(prefers-reduced-motion:reduce)').matches,
  sl = window.satellite;
export const st = { mode: 'live', run: !still, sel: null };
// ECEF (x ke 0°, y ke 90°T, z ke utara) -> sumbu three.js
const w = (v, k = 1) => new THREE.Vector3(v[0] * k, v[2] * k, -v[1] * k),
  ll = (la, lo, k = 1) => w(sim.vec(la, lo), k);
const cv = $('earth'),
  ren = new THREE.WebGLRenderer({ canvas: cv, antialias: true }),
  sc = new THREE.Scene(),
  cam = new THREE.PerspectiveCamera(32, 1, 0.01, 60);
ren.setPixelRatio(Math.min(2, devicePixelRatio));
ren.setClearColor('#000000');
const pm = new THREE.PMREMGenerator(ren);
sc.environment = pm.fromScene(new RoomEnvironment(), 0.03).texture;
sc.environmentIntensity = 0.45;
const ctl = new OrbitControls(cam, cv);
ctl.enablePan = ctl.enableZoom = false;
ctl.enableDamping = !still;
ctl.rotateSpeed = 0.45;
cv.style.touchAction = 'pan-y';
const sunL = new THREE.DirectionalLight('#fff6e8', 3);
sc.add(sunL);
const man = new THREE.LoadingManager();
man.onProgress = (u, a, b) => ($('load').textContent = `Loading imagery and models, ${a} of ${b}`);
man.onLoad = () => ($('load').hidden = true);
man.onError = () => ($('load').textContent = 'Some imagery failed to load. Reload the page.');
const tx = new THREE.TextureLoader(man),
  T = (f, c) => {
    const t = tx.load(f);
    if (c) t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    t.wrapS = THREE.RepeatWrapping;
    return t;
  };
const U = {
  day: { value: T('day-4096.webp', 1) },
  night: { value: T('night-2048.webp', 1) },
  cloud: { value: T('clouds-2048.webp') },
  water: { value: T('water-2048.webp') },
  sun: { value: new THREE.Vector3(1, 0, 0) },
  near: { value: 0 },
  drift: { value: 0 },
};
const vs =
  'varying vec2 vu;varying vec3 vn,vp;void main(){vu=uv;vn=normalize(position);vp=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}';
sc.add(
  new THREE.Mesh(
    new THREE.SphereGeometry(1, 160, 96),
    new THREE.ShaderMaterial({
      uniforms: U,
      vertexShader: vs,
      fragmentShader: `
uniform sampler2D day,night,cloud,water;uniform vec3 sun;uniform float near,drift;varying vec2 vu;varying vec3 vn,vp;
void main(){vec3 n=normalize(vn),v=normalize(cameraPosition-vp);float d=dot(n,sun),l=smoothstep(-.12,.22,d);
 vec3 c=texture2D(day,vu).rgb;float wt=texture2D(water,vu).r,cl=texture2D(cloud,vu+vec2(drift,0.)).r*(1.-near*.85);
 float sh=texture2D(cloud,vu+vec2(drift+.0015,.001)).r*(1.-near);
 vec3 lit=c*(.04+1.15*max(d,0.))*(1.-sh*.35);lit+=wt*pow(max(dot(reflect(-sun,n),v),0.),42.)*vec3(.55,.5,.42);
 lit=mix(lit,vec3(.95)*(.03+1.05*max(d,0.)),cl*.82);
 vec3 dark=c*vec3(.075,.095,.13)+pow(texture2D(night,vu).rgb,vec3(1.35))*vec3(1.7,1.4,1.05)*(1.-cl*.6);
 vec3 o=mix(dark,lit,l);float f=pow(1.-max(dot(n,v),0.),3.2);o+=f*vec3(.18,.42,.75)*(.1+.9*smoothstep(-.25,.3,d));
 o=mix(o,c*vec3(.2,.26,.34)+vec3(.004,.008,.013),near*.82);
 gl_FragColor=vec4(o,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`,
    }),
  ),
);
sc.add(
  new THREE.Mesh(
    new THREE.SphereGeometry(1.022, 96, 64),
    new THREE.ShaderMaterial({
      uniforms: U,
      vertexShader: vs,
      side: THREE.BackSide,
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      fragmentShader: `
uniform vec3 sun;varying vec3 vn,vp;void main(){vec3 n=normalize(vn),v=normalize(vp-cameraPosition);float f=pow(clamp(dot(n,v)*3.3,0.,1.),2.4);gl_FragColor=vec4(vec3(.25,.55,1.)*f*(.08+.9*smoothstep(-.3,.35,dot(n,sun))),1.);}`,
    }),
  ),
);
{
  const n = 2600,
    p = new Float32Array(n * 3),
    c = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const v = new THREE.Vector3().randomDirection().multiplyScalar(30);
    v.toArray(p, i * 3);
    const b = 0.15 + 0.85 * Math.random() ** 6;
    c.set([b, b, b * 1.05], i * 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  g.setAttribute('color', new THREE.BufferAttribute(c, 3));
  sc.add(new THREE.Points(g, new THREE.PointsMaterial({ size: 1.6, sizeAttenuation: false, vertexColors: true })));
}
function lines(rings, k, col, op) {
  const p = [];
  for (const r of rings)
    for (let i = 0; i < r.length - 3; i += 2) {
      const a = ll(r[i + 1], r[i], k),
        b = ll(r[i + 3], r[i + 2], k);
      p.push(a.x, a.y, a.z, b.x, b.y, b.z);
    }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  const m = new THREE.LineSegments(
    g,
    new THREE.LineBasicMaterial({ color: col, transparent: true, opacity: op, depthWrite: false }),
  );
  sc.add(m);
  return m;
}
const coast = lines(LAND, 1.0006, '#a9c4d6', 0.28);
const grat = [];
for (let a = -20; a <= 30; a += 2) {
  const r = [],
    q = [];
  for (let b = 90; b <= 130; b += 1) r.push(b, a);
  for (let b = -20; b <= 30; b += 1) q.push(110 + a * 0.8, b);
  grat.push(r);
  if (a % 2 == 0) grat.push([].concat(...Array.from({ length: 51 }, (_, i) => [100 + (a + 20) * 0.5, i - 20])));
}
const grid = lines(grat, 1.0004, '#6f8797', 0);
const boxR = [];
for (let x = 106; x <= 110; x += 0.25) boxR.push(x, 4);
for (let y = 4; y <= 7; y += 0.25) boxR.push(110, y);
for (let x = 110; x >= 106; x -= 0.25) boxR.push(x, 7);
for (let y = 7; y >= 4; y -= 0.25) boxR.push(106, y);
const box = lines([boxR], 1.001, '#ff4f3f', 0.95);

// ---------- real satellites: SGP4 from public orbit elements ----------
const real = TLE.map(([n, k, a, b]) => ({ n, k, rec: sl.twoline2satrec(a, b), v: new THREE.Vector3(9, 9, 9) })).filter(
  s => !s.rec.error,
);
const COL = { sar: '#e8eef3', rf: '#59d0e6', ais: '#ff4f3f', opt: '#e8eef3' },
  KIND = { sar: 'Imaging radar', rf: 'Radio listener', ais: 'AIS receiver', opt: 'Optical camera' };
const dot = (() => {
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const x = c.getContext('2d');
  x.fillStyle = '#fff';
  x.beginPath();
  x.arc(32, 32, 15, 0, 7);
  x.fill();
  x.lineWidth = 3;
  x.strokeStyle = 'rgba(255,255,255,.35)';
  x.beginPath();
  x.arc(32, 32, 27, 0, 7);
  x.stroke();
  return new THREE.CanvasTexture(c);
})();
function cloud(n, size) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  const p = new THREE.Points(
    g,
    new THREE.PointsMaterial({
      size,
      sizeAttenuation: false,
      map: dot,
      vertexColors: true,
      transparent: true,
      depthWrite: false,
      alphaTest: 0.02,
    }),
  );
  p.frustumCulled = false;
  sc.add(p);
  return p;
}
const rp = cloud(real.length, 11),
  sp = cloud(168, 12);
{
  const c = new THREE.Color();
  real.forEach((s, i) => {
    c.set(COL[s.k]).toArray(rp.geometry.attributes.color.array, i * 3);
  });
}
const orbG = new THREE.BufferGeometry();
orbG.setAttribute('position', new THREE.BufferAttribute(new Float32Array(181 * 3), 3));
const orb = new THREE.Line(orbG, new THREE.LineBasicMaterial({ color: '#59d0e6', transparent: true, opacity: 0.75 }));
orb.frustumCulled = false;
sc.add(orb);
function at(s, d) {
  const q = sl.propagate(s.rec, d);
  if (!q || !q.position) return null;
  const g = sl.gstime(d),
    e = sl.eciToEcf(q.position, g);
  return { e, g, q };
}
function orbit(s, d) {
  const g = sl.gstime(d),
    P = ((2 * Math.PI) / s.rec.no) * 60e3,
    a = orbG.attributes.position;
  for (let i = 0; i <= 180; i++) {
    const q = sl.propagate(s.rec, new Date(+d + (P * i) / 180));
    if (!q || !q.position) return;
    const e = sl.eciToEcf(q.position, g);
    w([e.x, e.y, e.z], 1 / RE).toArray(a.array, i * 3);
  }
  a.needsUpdate = true;
}
export function select(n) {
  st.sel = real.find(s => s.n == n);
  lastOrb = 0;
}
let lastOrb = 0,
  lastR = 0;
function live(now) {
  const d = new Date();
  if (now - lastR > (st.mode == 'live' ? 90 : 500)) {
    lastR = now;
    const a = rp.geometry.attributes.position;
    real.forEach((s, i) => {
      const q = at(s, d);
      if (q) s.v.copy(w([q.e.x, q.e.y, q.e.z], 1 / RE)).toArray(a.array, i * 3);
    });
    a.needsUpdate = true;
    tele(d);
  }
  if (st.sel && now - lastOrb > 4000) {
    lastOrb = now;
    orbit(st.sel, d);
  }
}
function tele(d) {
  const s = st.sel;
  if (!s || st.mode != 'live') return;
  const q = at(s, d);
  if (!q) return;
  const g = sl.eciToGeodetic(q.q.position, q.g),
    la = g.latitude / R,
    lo = g.longitude / R,
    v = q.q.velocity,
    f = (x, a, b) => Math.abs(x).toFixed(2) + '° ' + (x < 0 ? b : a);
  const age = (+d - Date.UTC(2000 + s.rec.epochyr, 0, 1) - (s.rec.epochdays - 1) * 864e5) / 864e5,
    c = Math.acos(Math.max(-1, Math.min(1, sim.dot(sim.vec(la, lo), sim.vec(5.5, 108))))) * RE;
  const o = {
    nm: s.n,
    kd: KIND[s.k],
    la: f(la, 'N', 'S'),
    lo: f(lo, 'E', 'W'),
    al: g.height.toFixed(0) + ' km',
    sp: Math.hypot(v.x, v.y, v.z).toFixed(2) + ' km/s',
    inc: (s.rec.inclo / R).toFixed(1) + '°',
    di: Math.round(c).toLocaleString('en-US') + ' km',
    ag: age.toFixed(1) + ' days',
  };
  for (const k in o) $('t-' + k).textContent = o[k];
}

// ---------- proposed constellation ----------
const gl = new GLTFLoader(man),
  mod = {},
  cons = new THREE.Group();
sc.add(cons);
export const models = Promise.all(
  ['sar', 'rf', 'trawler', 'local', 'cargo'].map(n =>
    gl.parseAsync(Uint8Array.from(atob(GLB[n]), c => c.charCodeAt(0)).buffer, '').then(g => (mod[n] = g.scene)),
  ),
).then(() => {
  fill();
  return mod;
});
let units = [],
  rings = [];
function swath() {
  const g = new THREE.BufferGeometry(),
    n = 25,
    ix = [];
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 4 * 3), 3));
  g.setAttribute(
    'color',
    new THREE.BufferAttribute(
      new Float32Array(n * 4 * 4).map((_, i) =>
        i % 4 == 3 ? 0.85 * (1 - Math.floor(i / 16) / (n - 1)) : [1, 0.46, 0.04][i % 4],
      ),
      4,
    ),
  );
  for (let i = 0; i < n - 1; i++)
    for (const s of [0, 2]) {
      const a = i * 4 + s;
      ix.push(a, a + 1, a + 4, a + 1, a + 5, a + 4);
    }
  g.setIndex(ix);
  const m = new THREE.Mesh(
    g,
    new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, side: THREE.DoubleSide, depthWrite: false }),
  );
  m.frustumCulled = false;
  return m;
}
export function fill() {
  cons.clear();
  units = [];
  rings = [];
  if (!mod.sar) return;
  const seen = new Set();
  for (const s of sim.sats) {
    const g = new THREE.Group(),
      m = mod[s.kind].clone();
    m.scale.setScalar(s.kind == 'sar' ? 0.036 : 0.06);
    m.rotation.x = -Math.PI / 2;
    g.add(m);
    cons.add(g);
    const u = { s, g, m };
    if (s.kind == 'rf') {
      const h = sim.A / RE - Math.cos(sim.REACH),
        geo = new THREE.ConeGeometry(Math.sin(sim.REACH), h, 64, 1, true);
      geo.translate(0, -h / 2, 0);
      geo.rotateX(Math.PI / 2);
      u.c = new THREE.Mesh(
        geo,
        new THREE.MeshBasicMaterial({
          color: '#59d0e6',
          transparent: true,
          opacity: 0.1,
          side: THREE.DoubleSide,
          depthWrite: false,
        }),
      );
      const p = [];
      for (let i = 0; i <= 96; i++) {
        const t = (i / 96) * 2 * Math.PI;
        p.push(new THREE.Vector3(Math.sin(sim.REACH) * Math.cos(t), Math.sin(sim.REACH) * Math.sin(t), -h + 0.002));
      }
      u.c.add(
        new THREE.Line(
          new THREE.BufferGeometry().setFromPoints(p),
          new THREE.LineBasicMaterial({ color: '#59d0e6', transparent: true, opacity: 0.8 }),
        ),
      );
      cons.add(u.c);
    } else {
      u.w = swath();
      cons.add(u.w);
    }
    units.push(u);
    const k = s.O.toFixed(3);
    if (!seen.has(k)) {
      seen.add(k);
      const l = new THREE.Line(
        new THREE.BufferGeometry().setFromPoints(Array.from({ length: 181 }, () => new THREE.Vector3())),
        new THREE.LineBasicMaterial({ color: '#c9d6df', transparent: true, opacity: 0.35 }),
      );
      l.frustumCulled = false;
      cons.add(l);
      rings.push([l, s]);
    }
  }
  place();
}
const zc = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  un = a => {
    const m = Math.hypot(...a);
    return a.map(x => x / m);
  },
  M4 = new THREE.Matrix4();
function place() {
  for (const u of units) {
    const p = sim.pos(u.s, sim.T),
      q = sim.pos(u.s, sim.T + 5),
      k = sim.A / RE,
      z = w(p),
      x = w(q).sub(w(p)).normalize(),
      y = new THREE.Vector3().crossVectors(z, x).normalize();
    x.crossVectors(y, z);
    u.g.position.copy(w(p, k));
    u.g.quaternion.setFromRotationMatrix(M4.makeBasis(x, y, z));
    u.m.rotation.set(Math.PI / 2, 0, 0);
    if (u.c) {
      u.c.position.copy(u.g.position);
      u.c.quaternion.copy(u.g.quaternion);
    }
    if (u.w) {
      const a = u.w.geometry.attributes.position;
      for (let i = 0; i < 25; i++) {
        const c = sim.pos(u.s, sim.T - i * 24),
          d = sim.pos(u.s, sim.T - i * 24 + 5),
          r = un(zc(d, c));
        (q => [
          [q.side, q.a],
          [q.side, q.b],
          [q.side, q.a],
          [q.side, q.b],
        ])(u.s.plan || { side: 1, a: sim.NEAR + 0.008, b: sim.NEAR + 0.008 + sim.STRIP }).forEach(([s, t], j) => {
          w(
            c.map((v, h) => v * Math.cos(t) + s * r[h] * Math.sin(t)),
            1.0012,
          ).toArray(a.array, (i * 4 + j) * 3);
        });
      }
      a.needsUpdate = true;
    }
  }
  for (const [l, s] of rings) {
    const a = l.geometry.attributes.position,
      P = (2 * Math.PI) / s.ud;
    for (let i = 0; i <= 180; i++) {
      const u = (i / 180) * 2 * Math.PI,
        q = s.O + (s.Od - 7.292115e-5) * sim.T,
        c = Math.cos(s.inc);
      w(
        [
          Math.cos(u) * Math.cos(q) - Math.sin(u) * c * Math.sin(q),
          Math.cos(u) * Math.sin(q) + Math.sin(u) * c * Math.cos(q),
          Math.sin(u) * Math.sin(s.inc),
        ],
        sim.A / RE,
      ).toArray(a.array, i * 3);
    }
    a.needsUpdate = true;
  }
  const a = sp.geometry.attributes.position,
    c = sp.geometry.attributes.color,
    K = new THREE.Color();
  sim.ships.forEach((s, i) => {
    ll(s.la, s.lo, 1.0014).toArray(a.array, i * 3);
    K.set(s.f ? (sim.seen(s) ? '#ff4f3f' : '#7a3a34') : '#6f8797').toArray(c.array, i * 3);
  });
  a.needsUpdate = c.needsUpdate = true;
  $('c-n').textContent = sim.known();
  $('c-t').textContent =
    `Day ${Math.floor(sim.T / 86400) + 1}, ${String(Math.floor(sim.T / 3600) % 24).padStart(2, '0')}:${String(Math.floor(sim.T / 60) % 60).padStart(2, '0')}`;
}

// ---------- real vessels: Sentinel-1 radar detections ----------
const D = (() => {
  const b = Uint8Array.from(atob(RAW), c => c.charCodeAt(0)),
    v = new DataView(b.buffer),
    n = b.length / 6,
    p = new Float32Array(n * 3),
    c = new Float32Array(n * 3),
    idx = new Uint32Array(61).fill(n),
    box = Array.from({ length: 61 }, () => [0, 0, 0]),
    K = [
      [0.36, 0.43, 0.48],
      [1, 0.09, 0.05],
      [0.12, 0.65, 0.26],
      [0.12, 0.65, 0.26],
    ];
  for (let i = 0; i < n; i++) {
    const o = i * 6,
      la = 2.5 + (v.getUint16(o, true) / 65535) * 5.5,
      lo = 104 + (v.getUint16(o + 2, true) / 65535) * 7,
      m = b[o + 4],
      f = b[o + 5];
    ll(la, lo, 1.0012).toArray(p, i * 3);
    c.set(K[f], i * 3);
    if (idx[m] == n) idx[m] = i;
    if (la >= 4 && la <= 7 && lo >= 106 && lo <= 110)
      for (const k of [m, 60]) {
        box[k][0]++;
        if (f & 1) {
          box[k][1]++;
          if (f == 1) box[k][2]++;
        }
      }
  }
  for (let m = 59; m >= 0; m--) if (idx[m] > idx[m + 1]) idx[m] = idx[m + 1];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  g.setAttribute('color', new THREE.BufferAttribute(c, 3));
  const pt = new THREE.Points(
    g,
    new THREE.PointsMaterial({ size: 3, sizeAttenuation: false, vertexColors: true, transparent: true, depthWrite: false }),
  );
  pt.frustumCulled = false;
  sc.add(pt);
  return { pt, idx, box, n };
})();
const gapM = (() => {
  const p = [];
  for (const [a, o, e] of GAP)
    for (let x = o; x < e - 1e-6; x += 0.5) {
      const y = Math.min(e, x + 0.5),
        q = [ll(a, x, 1.0007), ll(a, y, 1.0007), ll(a + 0.1, y, 1.0007), ll(a + 0.1, x, 1.0007)];
      for (const i of [0, 1, 2, 0, 2, 3]) p.push(q[i].x, q[i].y, q[i].z);
    }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  const m = new THREE.Mesh(
    g,
    new THREE.MeshBasicMaterial({
      color: '#59d0e6',
      transparent: true,
      opacity: 0.17,
      side: THREE.DoubleSide,
      depthWrite: false,
    }),
  );
  sc.add(m);
  return m;
})();
export function month(m) {
  const a = m >= 60;
  D.pt.geometry.setDrawRange(a ? 0 : D.idx[m], a ? D.n : D.idx[m + 1] - D.idx[m]);
  D.pt.material.size = a ? 2.2 : 7;
  D.pt.material.opacity = a ? 0.42 : 1;
  if (!a) D.pt.material.map = dot;
  else D.pt.material.map = null;
  D.pt.material.alphaTest = a ? 0 : 0.02;
  D.pt.material.needsUpdate = true;
  frame(performance.now(), 1);
  return D.box[m];
}

// ---------- label ----------
const TAG = [
  ['TELEOS-2', 1],
  ['DS-SAR', 1],
  ['LAPAN-A3', 0],
  ['SENTINEL-1A', 0],
  ['SENTINEL-1C', 0],
]
  .map(([n, p]) => ({ s: real.find(s => s.n == n), t: n, m: 'live' }))
  .filter(t => t.s);
const PL = [
  [1.35, 103.82, 'Singapore'],
  [-6.2, 106.85, 'Jakarta'],
  [3.95, 108.2, 'Natuna Besar'],
  [10.78, 106.7, 'Ho Chi Minh City'],
  [1.55, 110.35, 'Kuching'],
  [7.22, 107.0, 'Study area, not a boundary', 'box'],
  [5.9, 106.9, 'No Sentinel-1 images', 'gap'],
  [4.0502, 104.7738, 'Seizure, 14 Apr 2025', 'ev'],
];
for (const [a, o, t, c] of PL)
  TAG.push({ v: ll(a, o, 1.001), t, m: c == 'gap' ? 'ships' : c == 'ev' ? 'natuna' : 'natuna ships', c });
const ev = cloud(1, 15);
ll(4.0502, 104.7738, 1.0014).toArray(ev.geometry.attributes.position.array, 0);
new THREE.Color('#ffffff').toArray(ev.geometry.attributes.color.array, 0);
const LB = $('labels');
for (const t of TAG) {
  t.el = document.createElement(t.s ? 'button' : 'span');
  t.el.textContent = t.t;
  t.el.className = t.c || '';
  if (t.s)
    t.el.onclick = () => {
      select(t.s.n);
      $('pick').value = t.s.n;
    };
  LB.append(t.el);
}
const V = new THREE.Vector3();
function labels(W, H) {
  const used = [];
  for (const t of TAG) {
    const p = t.s ? t.s.v : t.v;
    let on = t.m.split(' ').includes(st.mode);
    if (on) {
      const d = V.copy(cam.position).sub(p),
        r = p.clone().normalize();
      const b = cam.position.dot(p),
        L = d.length(),
        k = -p.dot(d) / L / L;
      if (k > 0 && k < 1 && p.clone().addScaledVector(d, k).length() < 0.995) on = false;
      else if (!t.s && d.normalize().dot(r) < 0.1) on = false;
    }
    if (on) {
      V.copy(p).project(cam);
      const x = ((V.x + 1) / 2) * W + 11,
        y = ((1 - V.y) / 2) * H + (t.c == 'ev' ? 10 : -11),
        wd = t.t.length * 7.2 + 10;
      on =
        x > 4 &&
        x + wd < W - 4 &&
        y > 8 &&
        y < H - under() &&
        !used.some(u => x < u[0] + u[2] && x + wd > u[0] && Math.abs(y - u[1]) < 24);
      if (on) {
        used.push([x, y, wd]);
        t.el.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;
      }
    }
    t.el.style.visibility = on ? 'visible' : 'hidden';
  }
}
cv.addEventListener('click', e => {
  if (st.mode == 'natuna') {
    pickShip(e);
    return;
  }
  if (st.mode != 'live') return;
  const b = cv.getBoundingClientRect(),
    x = e.clientX - b.left,
    y = e.clientY - b.top;
  let m = 22,
    h = null;
  for (const s of real) {
    if (s.v.length() > 8) continue;
    const d = V.copy(cam.position).sub(s.v),
      L = d.length(),
      k = -s.v.dot(d) / L / L;
    if (k > 0 && k < 1 && s.v.clone().addScaledVector(d, k).length() < 1) continue;
    V.copy(s.v).project(cam);
    const q = Math.hypot(((V.x + 1) / 2) * b.width - x, ((1 - V.y) / 2) * b.height - y);
    if (q < m) {
      m = q;
      h = s;
    }
  }
  if (h) {
    select(h.n);
    $('pick').value = h.n;
  }
});

// ---------- camera and render loop ----------
let fly = null;
const wide = () => cv.clientWidth > 620;
const asp = (d, k) => {
  const q = Math.max(1, 1.06 / ((cv.clientWidth - (innerWidth > 900 ? 352 : 0)) / cv.clientHeight || 1));
  return k ? 1 + (d - 1) * q : d * q;
};
// keep the subject centred in the space left of the panel
export const shift = (c, W, H, dy = 0) => {
  if (innerWidth > 900) c.setViewOffset(W, H, 118, dy, W, H);
  else c.clearViewOffset();
};
const under = () => (innerWidth > 900 ? 96 : 4);
const VIEW = {
  ships: () => [ll(4.9, 107.6, asp(1.27, 1)), 1],
  live: () => [ll(12, 104, asp(4.5)), 0],
  cons: () => [ll(24, 110, asp(4)), 0],
  natuna: () => [ll(5.2, 108, asp(1.24, 1)), 1],
};
export function mode(m) {
  st.mode = m;
  const own = m == 'sea' || m == 'bay';
  ctl.enabled = !own;
  bay.ctl.enabled = m == 'bay';
  ren.toneMapping = own ? THREE.ACESFilmicToneMapping : THREE.NoToneMapping;
  $('tags').hidden = m != 'sea';
  if (own) {
    for (const e of LB.children) e.style.visibility = 'hidden';
    size();
    frame(performance.now(), 1);
    return;
  }
  const [p, n] = VIEW[m]();
  fly = { a: cam.position.clone(), b: p, t: still ? 1 : 0, n0: U.near.value, n };
  if (still) {
    cam.position.copy(p);
    U.near.value = n;
    fly = null;
  }
  const nr = m == 'natuna' || m == 'ships',
    mk = m == 'cons' || m == 'natuna';
  rp.visible = orb.visible = m == 'live';
  cons.visible = sp.visible = mk;
  D.pt.visible = gapM.visible = m == 'ships';
  ev.visible = m == 'natuna';
  box.visible = true;
  grid.material.opacity = nr ? 0.16 : 0;
  coast.material.opacity = nr ? 0.75 : 0.28;
  sp.material.size = m == 'natuna' ? 13 : 4;
  for (const u of units) u.m.visible = m != 'natuna';
  frame(performance.now(), 1);
}
export function zoom(k) {
  const p = cam.position.clone().multiplyScalar(k),
    l = p.length();
  if (l > 1.2 && l < 9) cam.position.copy(p);
  frame(performance.now(), 1);
}
function sun(d) {
  const n = (+d - Date.UTC(2000, 0, 1, 12)) / 864e5,
    g = (357.528 + 0.9856003 * n) * R,
    l = (280.46 + 0.9856474 * n + 1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) * R,
    e = 23.439 * R,
    ra = Math.atan2(Math.cos(e) * Math.sin(l), Math.cos(l)),
    de = Math.asin(Math.sin(e) * Math.sin(l)),
    lo = ra - sl.gstime(d);
  return ll(de / R, lo / R);
}
let pt = 0,
  acc = 0,
  vis = true;
function size() {
  const W = cv.clientWidth,
    H = cv.clientHeight;
  if (!W) return;
  ren.setSize(W, H, false);
  cam.aspect = W / H;
  shift(cam, W, H);
  cam.updateProjectionMatrix();
}
function frame(t, once) {
  const dt = Math.max(0, Math.min(60, t - pt));
  pt = t;
  const W = cv.clientWidth,
    H = cv.clientHeight;
  if (!W) return;
  if (st.mode == 'sea') {
    if (!S3) return;
    shift(S3.cam, W, H, S3.focused ? 0 : 30);
    S3.update(once ? 0 : dt, st.run && !once, W, H);
    ren.render(S3.sc, S3.cam);
    tags(W, H);
    st.tick && st.tick(S3);
    return;
  }
  if (st.mode == 'bay') {
    bay.draw(W, H);
    return;
  }
  if (fly) {
    fly.t = Math.min(1, fly.t + dt / 1500);
    const e = fly.t * fly.t * (3 - 2 * fly.t),
      r = THREE.MathUtils.lerp(fly.a.length(), fly.b.length(), e);
    cam.position.copy(fly.a.clone().normalize().lerp(fly.b.clone().normalize(), e).normalize().multiplyScalar(r));
    U.near.value = THREE.MathUtils.lerp(fly.n0, fly.n, e);
    if (fly.t == 1) fly = null;
  }
  cam.lookAt(0, 0, 0);
  ctl.update();
  U.sun.value.copy(sun(new Date()));
  sunL.position.copy(U.sun.value).multiplyScalar(5);
  if (st.mode == 'cons') sunL.position.copy(cam.position).add(new THREE.Vector3(2, 3, 0));
  live(t);
  if (st.mode == 'cons' || st.mode == 'natuna') {
    if (st.run && !once) {
      acc += dt * (st.mode == 'natuna' ? 0.18 : 0.12);
      let n = 0;
      while (acc >= 10 && n++ < 3) {
        sim.step(10);
        acc -= 10;
      }
    }
    place();
  }
  ren.render(sc, cam);
  labels(W, H);
}
function loop(t) {
  if (vis && !document.hidden) frame(t);
  requestAnimationFrame(loop);
}
new IntersectionObserver(e => (vis = e[0].isIntersecting)).observe(cv);
const ro = new ResizeObserver(() => {
  size();
  frame(performance.now(), 1);
});
ro.observe(cv);
export function start() {
  size();
  cam.position.copy(VIEW.live()[0]);
  live(1e4);
  const o = ll(5.5, 108);
  const n = real.filter(s => s.v.length() < 2).sort((a, b) => a.v.distanceTo(o) - b.v.distanceTo(o))[0];
  select(n.n);
  $('pick').value = n.n;
  lastR = 0;
  mode('live');
  requestAnimationFrame(loop);
}
export const names = real.map(s => s.n).sort((a, b) => a.localeCompare(b, 'id', { numeric: true })),
  count = k => real.filter(s => s.k == k).length;

// ---------- spacecraft bay ----------
const bay = (() => {
  const s = new THREE.Scene(),
    k = new THREE.PerspectiveCamera(28, 1, 0.1, 50);
  s.environment = sc.environment;
  s.environmentIntensity = 0.55;
  const a = new THREE.DirectionalLight('#fff4e2', 3.4);
  a.position.set(4, 5, 3);
  const b = new THREE.DirectionalLight('#7fb4ff', 1.6);
  b.position.set(-5, -2, -4);
  s.add(a, b);
  const o = new OrbitControls(k, cv);
  o.enablePan = o.enableZoom = false;
  o.enabled = false;
  o.enableDamping = !still;
  o.autoRotate = !still;
  o.autoRotateSpeed = 0.8;
  cv.style.touchAction = 'pan-y';
  let cur = 'sar',
    h = {},
    asked = 1;
  return {
    ctl: o,
    put(m) {
      h = { sar: m.sar.clone(), rf: m.rf.clone() };
      s.add(h.sar, h.rf);
      this.show(cur);
    },
    show(n) {
      cur = n;
      asked = 1;
      if (h.sar) {
        h.sar.visible = n == 'sar';
        h.rf.visible = n == 'rf';
      }
      frame(performance.now(), 1);
    },
    draw(W, H) {
      if (asked) {
        asked = 0;
        const z = (cur == 'sar' ? (innerWidth > 900 ? 1.12 : 1) : 0.62) * Math.max(1, 1.5 / (W / H));
        k.position.set(3.3 * z, 2.7 * z, 5.8 * z);
        o.target.set(0, cur == 'sar' ? 0.3 : 0.12, 0);
      }
      k.aspect = W / H;
      shift(k, W, H);
      k.updateProjectionMatrix();
      if (o.enabled) o.update();
      ren.render(s, k);
    },
  };
})();
export const craft = n => bay.show(n);
// ---------- sea-surface scan ----------
let S3 = null;
const TG = $('tags');
for (const s of FLEET) {
  s.el = document.createElement('button');
  s.el.innerHTML = '<b></b><span></span>';
  s.el.onclick = () => S3.focus(S3.focused == s ? null : s);
  TG.append(s.el);
}
function tags(W, H) {
  const R = FLEET.map(s => S3.rect(s, W, H)),
    used = S3.focused
      ? []
      : FLEET.flatMap((s, i) => (R[i] && s.k != 'cargo' ? [[R[i][0], R[i][1] + R[i][3] / 2, R[i][2], s, R[i][3] / 2]] : []));
  for (const [i, s] of FLEET.entries()) {
    const q = S3.state(s),
      r = R[i],
      on =
        r &&
        (q.rf || q.sar) &&
        r[0] < W - 20 &&
        r[0] + r[2] > 20 &&
        r[1] < H - under() - 6 &&
        r[1] + r[3] > 0 &&
        (!S3.focused || S3.focused == s);
    s.el.style.display = on ? '' : 'none';
    if (!on) continue;
    s.el.className = q.id ? (s.ais ? 'ok' : 'bad') : q.sar ? 'sar' : 'rf';
    s.el.style.transform = `translate(${r[0].toFixed(1)}px,${r[1].toFixed(1)}px)`;
    s.el.style.width = r[2].toFixed(1) + 'px';
    s.el.style.height = r[3].toFixed(1) + 'px';
    const a = q.id ? (s.ais ? 'AIS or VMS match' : 'No match') : q.sar ? `Radar echo, ${s.len} m` : 'Radio signal';
    if (s.el.firstChild.textContent != a) s.el.firstChild.textContent = a;
    const w = a.length * 7.2 + 6,
      x = Math.max(4, Math.min(W - w - 4, r[0])),
      y = r[1] + r[3] + 14,
      hit = used.some(u => x < u[0] + u[2] && x + w > u[0] && u[3] != s && Math.abs(y - u[1]) < (u[4] ? u[4] + 9 : 20));
    if (!hit) used.push([x, y, w]);
    s.el.firstChild.style.visibility = hit ? 'hidden' : 'visible';
    s.el.firstChild.style.left = (x - r[0]).toFixed(1) + 'px';
  }
}
{
  let d = null;
  cv.addEventListener('pointerdown', e => {
    if (st.mode == 'sea') d = [e.clientX, e.clientY];
  });
  addEventListener('pointermove', e => {
    if (!d || !S3) return;
    S3.drag(e.clientX - d[0], e.clientY - d[1]);
    d = [e.clientX, e.clientY];
    if (still || !st.run) frame(performance.now(), 1);
  });
  addEventListener('pointerup', () => (d = null));
  addEventListener('pointercancel', () => (d = null));
}
export const scan = {
  set(t) {
    if (S3) {
      S3.set(t);
      frame(performance.now(), 1);
    }
  },
  focus(s) {
    S3 && S3.focus(s);
    if (still) frame(performance.now(), 1);
  },
  get api() {
    return S3;
  },
  FLEET,
  DUR,
};
export const ready = models.then(m => {
  S3 = makeSea(cv, m, sc.environment, still);
  bay.put(m);
  mode(st.mode);
  return S3;
});
function pickShip(e) {
  const b = cv.getBoundingClientRect(),
    x = e.clientX - b.left,
    y = e.clientY - b.top;
  let m = 16,
    h = null;
  for (const s of sim.ships) {
    const p = ll(s.la, s.lo, 1.0014).project(cam),
      q = Math.hypot(((p.x + 1) / 2) * b.width - x, ((1 - p.y) / 2) * b.height - y);
    if (q < m) {
      m = q;
      h = s;
    }
  }
  if (h && st.pick) st.pick(h);
}
