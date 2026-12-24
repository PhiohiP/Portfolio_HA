import * as THREE from 'three';
export { THREE };
const U = 16, loader = new THREE.TextureLoader(), cache = {}, jobs = [];
export const loaded = () => Promise.all(jobs);
export function tex(n) {
  if (cache[n]) return cache[n];
  let ok; jobs.push(new Promise(r => ok = r));
  const t = cache[n] = loader.load(`game/art/${n}.png`, ok, undefined, ok);
  t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestMipmapLinearFilter; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; return t;
}
// A sprite standing in the world: one cell of a sheet on an upright plane that catches light and casts a shadow.
export class Sprite extends THREE.Mesh {
  constructor(name, w, h, cols = 1, rows = 1, { px = U, tilt = -.22, shadow = true } = {}) {
    const g = new THREE.PlaneGeometry(w / px, h / px); g.translate(0, h / px / 2, 0);
    const n = g.attributes.normal; for (let i = 0; i < 4; i++) n.setXYZ(i, -.25, .55, .8);
    const map = tex(name).clone(); map.repeat.set(1 / cols, 1 / rows); map.minFilter = THREE.NearestFilter; map.generateMipmaps = false;
    super(g, new THREE.MeshLambertMaterial({ map, color: 0xd6d2d8, alphaTest: .5, side: THREE.DoubleSide })); this.cols = cols; this.rows = rows; this.rotation.x = tilt; this.castShadow = shadow; this.cell(0, 0);
    jobs.push(new Promise(r => { const wait = () => tex(name).image ? (map.image = tex(name).image, map.needsUpdate = true, r()) : setTimeout(wait, 20); wait(); }));
  }
  cell(c, r, flip = false) { const m = this.material.map; m.repeat.x = (flip ? -1 : 1) / this.cols; m.offset.set((c + (flip ? 1 : 0)) / this.cols, 1 - (r + 1) / this.rows); return this; }
  at(x, y, z) { this.position.set(x, y, z); return this; }
}
const lam = (n, rx = 1, ry = 1, o = {}) => { const m = tex(n).clone(); m.repeat.set(rx, ry); const mat = new THREE.MeshLambertMaterial({ map: m, ...o }); jobs.push(new Promise(r => { const w = () => tex(n).image ? (m.image = tex(n).image, m.needsUpdate = true, r()) : setTimeout(w, 20); w(); })); return mat; };
const box = (w, h, d, m, x, y, z) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; return b; };
function roof(len, D, H, flare, n = 'roof') { // curved roof whose ridge lifts at both ends
  const nx = 24, nt = 8, P = [], T = [], I = [], prof = t => [D * (1 - t), H * Math.pow(t, 1.55)];
  for (const s of [1, -1]) { const b = P.length / 3; for (let i = 0; i <= nx; i++) for (let j = 0; j <= nt; j++) { const u = i / nx * 2 - 1, t = j / nt, [z, y] = prof(t); P.push(u * (len / 2) * (1 + .1 * t * u * u), y + flare * Math.pow(Math.abs(u), 3) * (.25 + .75 * t), s * z); T.push(u * len / 8, t * Math.hypot(D, H) / 4); } for (let i = 0; i < nx; i++) for (let j = 0; j < nt; j++) { const a = b + i * (nt + 1) + j, c = a + nt + 1; s > 0 ? I.push(a, c, a + 1, c, c + 1, a + 1) : I.push(a, a + 1, c, c, a + 1, c + 1); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); g.setIndex(I); g.computeVertexNormals();
  const m = new THREE.Mesh(g, lam(n, 1, 1, { side: THREE.DoubleSide })); m.castShadow = m.receiveShadow = true; return m;
}
export const waterMat = () => new THREE.ShaderMaterial({ uniforms: { t: { value: 0 } }, vertexShader: 'varying vec3 p;void main(){p=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}', fragmentShader: `varying vec3 p;uniform float t;float h(vec2 q){return fract(sin(dot(q,vec2(41.3,289.1)))*43758.5);}
float n(vec2 q){vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
void main(){vec2 q=floor(p.xz*16.)/16.;float a=n(q*vec2(.9,2.6)+vec2(t*.25,t*.12)),b=n(q*vec2(2.,6.)-vec2(t*.3,0.));float v=floor((a*.65+b*.35)*6.)/6.;vec3 c=mix(vec3(.03,.16,.24),vec3(.16,.47,.56),v);c+=step(.79,b*.6+a*.42)*vec3(.75,.7,.55);gl_FragColor=vec4(c,1.);}` });
// Light, sky and foliage for each year.
export const THEME = {
  23: { sky: ['#5f97d8', '#a9cdea', '#ffe9c9', '#ffd9ad'], fog: 0xf0dcc4, sun: 0xffdcaa, power: 2.75, from: [-14, 21, 11], hemi: [0xcfdcff, 0x7d8a5e, 2.15], far: 0x5b9445, leaf: 0xffffff, petal: 0xc6b0f4, ground: 'ground', hill: 0xf4eee6 },
  24: { sky: ['#3d4d93', '#b7688c', '#ffa468', '#ffd28c'], fog: 0xe9a57c, sun: 0xffb273, power: 2.9, from: [-20, 14, 10], hemi: [0xc9bcf0, 0x9a8460, 2.6], far: 0x7f8a3a, leaf: 0xffcf9a, petal: 0xffc070, ground: 'ground24', hill: 0xe6a59c },
  25: { sky: ['#62bfe6', '#b2e3f1', '#fff1f3', '#ffe0ea'], fog: 0xf6e4ea, sun: 0xfff0d4, power: 2.7, from: [13, 22, 10], hemi: [0xe2f3ff, 0x86b878, 2.2], far: 0x59ab68, leaf: 0xf4fff4, petal: 0xffb7d0, ground: 'ground25', hill: 0xfdf3f8 },
  26: { sky: ['#18204a', '#3d4888', '#a274a4', '#ffb08e'], fog: 0x8f7fa6, sun: 0xf2dcf0, power: 1.9, from: [-12, 20, 9], hemi: [0xe2dcff, 0x8a8494, 2.2], far: 0x2b5d62, leaf: 0xc9cdf0, petal: 0xffe08a, ground: 'ground26', hill: 0x7a76ac } };
export function lights(scene, th = THEME[23]) {
  scene.add(new THREE.HemisphereLight(...th.hemi)); const sun = new THREE.DirectionalLight(th.sun, th.power); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  const c = sun.shadow.camera; c.left = c.bottom = -20; c.right = c.top = 20; c.near = 1; c.far = 70; sun.shadow.bias = -.0012; sun.shadow.normalBias = .05; scene.add(sun, sun.target); return sun;
}
const grad = cols => { const c = document.createElement('canvas'); c.width = 4; c.height = 64; const x = c.getContext('2d'), g = x.createLinearGradient(0, 0, 0, 64); [0, .5, .78, 1].forEach((q, i) => g.addColorStop(q, cols[i])); x.fillStyle = g; x.fillRect(0, 0, 4, 64);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
// The sun comes up: call with 0..1.
export const dawn = (scene, sun, k, h = scene.children.find(o => o.isHemisphereLight)) => { sun.color.lerpColors(new THREE.Color(0xf2dcf0), new THREE.Color(0xffc487), k); sun.intensity = 1.9 + 1.5 * k; h.intensity = 2.2 + .5 * k; h.color.lerpColors(new THREE.Color(0xe2dcff), new THREE.Color(0xfff0e4), k); scene.fog.color.lerpColors(new THREE.Color(0x8f7fa6), new THREE.Color(0xffd0ac), k); if (k == 1) scene.background = grad(['#6fa6dc', '#c9d6ea', '#ffd9b4', '#ffb884']); };
export function sky(scene, z = -46, k = .16, th = THEME[23]) {
  scene.background = grad(th.sky); scene.fog = new THREE.Fog(th.fog, 34, 95);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(640 * k, 150 * k), new THREE.MeshBasicMaterial({ map: tex('mount'), alphaTest: .4, fog: false, color: th.hill })); m.position.set(0, 150 * k / 2 - 6, z); scene.add(m); return m;
}
const glowTex = () => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), q = x.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, 'rgba(255,226,150,.8)'); q.addColorStop(1, 'rgba(255,200,110,0)'); x.fillStyle = q; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); };
export function buildWorld(year) {
  const th = THEME[year], scene = new THREE.Scene(), sun = lights(scene, th), solids = [], anim = [], veil = [], fades = [], rnd = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(year * 7 + 11); sky(scene, -46, .16, th);
  const rect = (x, z, w, d) => solids.push([x - w / 2, x + w / 2, z - d / 2, z + d / 2]), stone = lam('stone', 5, 1), wood = lam('wood', 1, 1), glow = glowTex(); let pond = null;
  const g = new THREE.Mesh(new THREE.PlaneGeometry(40, 48), lam(th.ground, 1, 1, { alphaTest: .5 })); g.rotation.x = -Math.PI / 2; g.position.set(0, 0, -2); g.receiveShadow = true; scene.add(g);
  const far = new THREE.Mesh(new THREE.PlaneGeometry(200, year == 26 ? 60 : 120), new THREE.MeshLambertMaterial({ color: th.far })); far.rotation.x = -Math.PI / 2; far.position.set(0, -.6, year == 26 ? 21.4 : -10); scene.add(far);
  const put = (n, w, h, x, z, o = {}, solid) => { const s = new Sprite(n, w, h, o.cols || 1, o.rows || 1, o).at(x, o.y || 0, z); scene.add(s); if (solid) rect(x, z, ...solid); return s; };
  const lampAt = (x, z, k = 3) => { put('lamp', 24, 64, x, z, {}, [.7, .5]); const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glow, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); s.scale.setScalar(k); s.position.set(x, 3, z); scene.add(s); };
  const tree = (k, x, z, sc = 1) => { const t = new Sprite('trees', 80, 112, 4, 1, { tilt: -.12 }).cell(k, 0).at(x, -.05, z); t.scale.setScalar(sc); t.material.color.multiply(new THREE.Color(th.leaf)); scene.add(t); veil.push([t, 3.2 * sc, 8]); rect(x, z, .9, .7); anim.push(q => t.rotation.z = Math.sin(q * .8 + x) * .012); };
  const bushes = L => L.forEach(([x, z], i) => put('bush', 40, 30, x, z, { cols: 3 }, [1.7, .7]).cell(i % 3, 0).material.color.multiply(new THREE.Color(th.leaf)));
  const pavilion = (cx, cz, w, d, n = 'roof', hgt = 3.6) => { for (const x of [cx - w / 2, cx + w / 2]) for (const z of [cz - d / 2, cz + d / 2]) { scene.add(box(.42, hgt, .42, wood, x, hgt / 2, z), box(.8, .4, .8, stone, x, .2, z)); rect(x, z, .8, .7); } for (const z of [cz - d / 2, cz + d / 2]) scene.add(box(w + .6, .35, .35, wood, cx, hgt, z)); for (const x of [cx - w / 2, cx + w / 2]) scene.add(box(.35, .35, d + .4, wood, x, hgt, cz)); const r = roof(w + 2, d / 2 + 1.1, 3.1, .9, n); r.position.set(cx, hgt, cz); r.material.transparent = true; scene.add(r); fades.push([r.material, cx - w / 2 - 1.4, cx + w / 2 + 1.4, cz - d / 2 - .8, cz + d / 2 + 1.4]); };
  const hall = () => {
  const H = new THREE.Group(); H.position.set(0, 0, -17.4);
  const fac = new THREE.Mesh(new THREE.PlaneGeometry(20, 6.5), lam('hall')); fac.position.set(0, 3.25 + .5, 2.52); fac.receiveShadow = true; H.add(box(20, 7, 5, lam('stone', 5, 1.6), 0, 3.5, 0), fac, box(22, .5, 7, stone, 0, .25, .4), box(5, .25, 1.4, stone, 0, .125, 4.4));
  const r1 = roof(23.5, 5, 4.6, 1.5); r1.position.y = 6.6; const r2 = roof(15, 2.7, 3.2, 1.8); r2.position.y = 9.6; H.add(box(14, 2.6, 2.4, wood, 0, 9.2, 0), r1, r2); scene.add(H); rect(0, -17.4, 22, 7);
  };
  const edge = () => { for (let i = 0; i < 26; i++) { const x = -34 + i * 2.7 + rnd(), k = rnd() < .7 ? 3 : year == 25 ? 2 : 0; const t = new Sprite('trees', 80, 112, 4, 1, { shadow: false }).cell(k, 0).at(x, -.6, -24 - rnd() * 5); t.scale.setScalar(1.3 + rnd() * .6); t.material.color.multiply(new THREE.Color(th.leaf)); scene.add(t); } };
  if (year != 26) edge();
  if (year == 23) {
    const wm = waterMat(), wt = new THREE.Mesh(new THREE.PlaneGeometry(10, 7), wm); wt.rotation.x = -Math.PI / 2; wt.position.set(12, -.32, 1); scene.add(wt); anim.push(t => wm.uniforms.t.value = t);
  const bowl = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, .6, 40, 1, true), lam('stone', 8, .6, { side: THREE.BackSide })); bowl.scale.set(4.62, 1, 3.32); bowl.position.set(12, -.3, 1); scene.add(bowl);
  for (const [x, z] of [[10, .2], [13.6, 2.2], [14.4, -.3], [11.4, 2.8]]) { const l = new Sprite('lotus', 28, 20, 1, 1).at(x, -.3, z); scene.add(l); anim.push(t => l.position.y = -.3 + Math.sin(t * 1.2 + x) * .04); }
    pond = [12, 1, 5.5, 4]; hall(); pavilion(-11.5, -.8, 7, 6);
    put('bench', 64, 44, -12.9, -1.6, {}, [4, .9]); scene.add(box(1.1, 1.1, 1.1, wood, -9.2, .55, -2.6), box(.8, .8, .8, wood, -9.1, 1.5, -2.6)); rect(-9.2, -2.6, 1.2, 1);
      for (const s of [-1, 1]) { for (const z of [8.6, 12, 15.4, 18.8]) { for (const x of [3.5, 6.6]) { scene.add(box(.75, 3.3, .75, lam('stone', .3, 1), s * x, 1.65, z)); rect(s * x, z, .9, .8); } scene.add(box(4.4, .3, .3, wood, s * 5.05, 3.4, z)); }
    for (const x of [3.5, 6.6]) scene.add(box(.3, .3, 11.6, wood, s * x, 3.6, 13.7)); for (let z = 8.2; z < 19.6; z += 1.15) { const v = new Sprite('vine', 128, 40, 1, 1, { px: 26 }).at(s * 5.05 + (rnd() - .5) * .5, 2.75 + rnd() * .2, z); scene.add(v); veil.push([v, 3, 6.5]); } }
    [[2, -7.6, -8.4, 1.15], [0, -12, -9.6, 1.25], [1, 8.2, -7.6, 1.2], [2, 13.2, -8, 1.3], [0, 17.2, -4.4, 1.2], [3, -17.4, -5.6, 1.3], [0, -18, 4.4, 1.1], [1, -8.6, 8.6, 1.1], [2, -14.6, 11.4, 1.2], [0, -17, 14.4, 1.2], [0, 10.6, 10.4, 1.1], [2, 14.6, 11, 1.2], [1, 17.6, 7, 1.2], [3, 12.4, 16.4, 1.25], [3, 17.4, 16, 1.3], [3, -11.4, 17, 1.2], [3, -14.6, -13.4, 1.4], [3, 14.6, -13.6, 1.4], [3, 18.6, -11, 1.4], [3, -18.8, -11, 1.5]].forEach(a => tree(...a));
    bushes([[-3.2, 6.9], [3.2, 7], [-6.6, -5.4], [6.8, -5], [8.4, 5.2], [15.6, 4.6], [-7.4, 4.8], [-15.6, 4], [4.2, -11], [-4.2, -11], [9.4, -13.2], [-9.4, -13.2]]); [[-2.9, 5.6], [2.9, 5.6], [-3, -8.4], [3, -8.4]].forEach(a => lampAt(...a)); put('board', 64, 56, 5.6, -4.6, {}, [3.6, .7]);
  }
  if (year == 24) { // the forum: a podcast stage on one side, a wind tunnel on the other
    hall(); const st = lam('stripe', 2.4, 1);
    scene.add(box(9, .4, 5, wood, -12.6, .2, -3), box(9, 4.4, .3, st, -12.6, 2.6, -5.3), box(9.6, .3, 1.8, st, -12.6, 4.9, -4.6)); rect(-12.6, -3, 9, 5); for (const x of [-16.8, -8.4]) scene.add(box(.3, 4.8, .3, wood, x, 2.4, -3.9)); put('podcast', 80, 52, -12.6, -2.9, { y: .4 }); for (const [x, z] of [[-15.6, -1.6], [-9.6, -1.6]]) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glow, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); s.scale.setScalar(4); s.position.set(x, 4.2, z); scene.add(s); }
    const steel = new THREE.MeshLambertMaterial({ color: 0x8c9ab0 }), dark = new THREE.MeshLambertMaterial({ color: 0x39435a }), cone = (a, b, l, x) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(a, b, l, 18, 1, false), steel); m.rotation.z = Math.PI / 2; m.position.set(x, 1.9, -3); m.castShadow = m.receiveShadow = true; scene.add(m); };
    cone(1, 1.75, 2, 9.4); scene.add(box(3.6, .2, 2.1, steel, 12.2, .85, -3), box(3.6, .2, 2.1, steel, 12.2, 2.95, -3), box(3.6, 2, .15, dark, 12.2, 1.9, -4)); cone(1.6, 1, 2.2, 15.1); for (const x of [9.4, 12.2, 15]) scene.add(box(.4, .9, 1.4, dark, x, .4, -3)); rect(12.4, -3, 8.4, 3); put('foil', 64, 28, 12.2, -2.9, { y: 1.15, px: 26, tilt: 0 }); const fan = put('fan', 64, 64, 15.4, -1.35, { cols: 4, y: .5, px: 24, tilt: 0 }); anim.push(t => fan.cell(Math.floor(t * 14) % 4, 0));
    const sm = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .8 }), puffs = [...Array(15)].map((_, i) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(.34, .06), sm); scene.add(m); return [m, i % 5, i / 15]; }); anim.push(t => puffs.forEach(([m, r, o]) => { const k = (t * .55 + o) % 1, x = -1.8 + k * 3.6, y = (r - 2) * .34, b = Math.exp(-x * x * 1.1) * .26 * (y >= 0 ? 1 : -.6); m.position.set(12.2 + x, 1.88 + y + b, -2.7); }));
    put('surveybox', 48, 52, -4.8, -1, {}, [2.4, .8]); put('board', 64, 56, 7.2, 5, {}, [3.6, .7]);
    [[0, -7.8, -9.4, 1.2], [1, 8.4, -9.6, 1.2], [0, -17.6, 3.6, 1.2], [1, 17.6, 4, 1.2], [0, -11.4, 9.6, 1.1], [1, 12.6, 10.4, 1.15], [0, -15, 11, 1.25], [1, 15.4, 12.6, 1.25], [3, -8, 16, 1.2], [3, 8, 16.6, 1.2], [3, -17, 17, 1.3], [3, 17.4, 17.6, 1.3], [3, -15.6, -12, 1.4], [3, 15.6, -12.4, 1.4]].forEach(a => tree(...a)); bushes([[-3.3, 7.4], [3.3, 7.4], [-3.3, 11.4], [3.3, 11.4], [-3.3, 15.4], [3.3, 15.4], [-8.8, 4.6], [9.6, 2.6], [-4.4, -11], [4.4, -11]]);
    [[-2.9, 5.8], [2.9, 5.8], [-6.9, -6.4], [6.9, -6.4], [-3, -10], [3, -10], [-2.9, 13.4], [2.9, 13.4]].forEach(a => lampAt(...a, 2.6));
  }
  if (year == 25) { // the garden: Ruang Metamorfosis
    pavilion(-11.5, 3.8, 6, 5, 'stripe'); put('bench', 64, 44, -11.5, 3, {}, [4, .9]); const bz = 9.4, bx = 1.7; for (const s of [-1, 1]) { scene.add(box(.4, 5.4, .4, wood, bx + s * 3.7, 2.7, bz)); rect(bx + s * 3.7, bz, .8, .7); } scene.add(box(8, .3, .3, wood, bx, 5.3, bz)); const ban = put('banner25', 200, 48, bx, bz + .1, { y: 3.45, px: 28, tilt: -.1 }); veil.push([ban, 4.2, 8]);
    for (const s of [-1, 1]) { scene.add(box(1, 5, 1, lam('stone', .4, 1.4), 1.6 + s * 3, 2.5, -14.6), box(1.4, .5, 1.4, stone, 1.6 + s * 3, 5.2, -14.6)); rect(1.6 + s * 3, -14.6, 1.3, 1); } scene.add(box(8, .6, .8, wood, 1.6, 5.8, -14.6)); for (let i = 0; i < 4; i++) put('vine', 128, 40, 1.6 + (i - 1.5) * 1.9, -14.2, { y: 4.3 + (i % 2) * .2, px: 40 }); const portal = new THREE.Mesh(new THREE.PlaneGeometry(5, 5), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u;uniform float t;void main(){vec2 p=floor(u*40.)/40.;float w=sin(p.y*18.+t*1.6+sin(p.x*9.+t)*2.)*.5+.5;gl_FragColor=vec4(mix(vec3(.45,.85,.9),vec3(1.,.92,.7),w),.45+.3*w);}' })); portal.position.set(1.6, 2.5, -14.6); scene.add(portal); anim.push(t => portal.material.uniforms.t.value = t);
    [[2, -8, -8.6, 1.2], [2, 8.4, 7.2, 1.2], [2, -17, -2.6, 1.3], [2, 17.4, 1.4, 1.25], [0, -15.6, -9.4, 1.2], [2, 13.4, 11.8, 1.25], [0, 9.8, 15.4, 1.2], [2, -9.6, 12.4, 1.2], [0, -16.6, 12, 1.25], [2, -11, 18, 1.25], [0, 17.4, 16.6, 1.3], [0, 10.2, -12.6, 1.3], [2, 17.6, -11.4, 1.35]].forEach(a => tree(...a)); bushes([[-5, 8.6], [5.6, 6.6], [-6.6, 14.6], [3, 14.8], [-7.4, -4.8], [6.6, 1.8], [-3.6, -11], [6.4, -11.4], [-16, 6.6], [16, -2]]);
    put('board', 64, 56, -5.8, -9, {}, [3.6, .7]); [[-5.6, 2.8], [6.2, -1.2], [-1.6, -10.6], [4.9, -10.2]].forEach(a => lampAt(...a, 2.4));
    const crowd = [[-3.2, -5], [-1.8, -5.8], [-.2, -6.2], [1.4, -5.9], [2.9, -5.1], [-4.2, -3.6], [4, -3.7], [-13.4, 5.6], [-9.8, 5.7], [9.2, -8.4], [13.8, -8.2]]; crowd.forEach(([x, z], i) => { const s = put('npc' + i % 5, 32, 42, x, z, { cols: 4, rows: 3 }, [.9, .5]); anim.push(t => { s.position.y = Math.max(0, Math.sin(t * 3.2 + i * 1.9)) ** 6 * .3; }); });
    const fl = [...Array(24)].map((_, i) => { const s = put('flutter', 18, 14, 0, 0, { cols: 8, px: 22, shadow: false }); const a = [rnd() * 30 - 15, 1 + rnd() * 3.4, rnd() * 30 - 13, rnd() * 9, i % 4]; anim.push(t => { s.cell(a[4] * 2 + (Math.floor(t * 9 + a[3]) % 2), 0); s.position.set(a[0] + Math.sin(t * .5 + a[3]) * 2.2, a[1] + Math.sin(t * 1.7 + a[3]) * .5, a[2] + Math.cos(t * .4 + a[3] * 2) * 2); }); return s; });
  }
  const boats = [];
  if (year == 26) { // the coast: seven problems on land, one at sea
    const wm = waterMat(), sea = new THREE.Mesh(new THREE.PlaneGeometry(200, 70), wm); sea.rotation.x = -Math.PI / 2; sea.position.set(0, -.55, -43.5); scene.add(sea); anim.push(t => wm.uniforms.t.value = t);
    for (let z = -9; z > -15.6; z -= .62) scene.add(box(4.4, .16, .54, wood, 0, -.02, z)); for (const x of [-2.1, 2.1]) for (const z of [-9.4, -12.2, -15]) { scene.add(box(.34, 2.2, .34, wood, x, .1, z)); }
    for (const [x, z] of [[-9, -17], [8, -15.5], [13.5, -20], [-15, -22], [3.5, -23], [-4.5, -20]]) { const b = put('boat', 56, 44, x, z, { cols: 2, y: -.75, px: 20 }); boats.push(b); anim.push(t => { b.position.y = -.78 + Math.sin(t * 1.1 + x) * .08; b.rotation.z = Math.sin(t * .9 + x) * .03; }); }
    put('dish', 72, 80, 5.2, -6.6, {}, [2.6, .9]); put('bench', 64, 44, -11, -6.2, {}, [4, .9]); put('board', 64, 56, 13.4, 5.6, {}, [3.6, .7]);
    const roll = (x, y, z, c) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(.5, .5, 2.6, 12), new THREE.MeshLambertMaterial({ color: c })); m.rotation.z = Math.PI / 2; m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; scene.add(m); }; roll(10, .5, -6, 0xd67a8c); roll(12.8, .5, -6, 0x3aa89f); roll(11.4, 1.35, -6, 0xe5b648); rect(11.4, -6, 5.6, 1);
    const dome = new THREE.Mesh(new THREE.SphereGeometry(1.7, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshLambertMaterial({ color: 0x2f7d78, flatShading: true })); dome.position.set(-14, .4, 5.6); dome.castShadow = true; scene.add(dome, box(3.8, .5, 3.8, stone, -14, .25, 5.6)); rect(-14, 5.6, 3.8, 3.8); anim.push(t => dome.scale.y = 1 + Math.sin(t * 1.4) * .05);
    [[0, -17.4, -6.6, 1.2], [0, 17.4, -6.8, 1.2], [3, -17.2, 1.4, 1.3], [3, 17.4, 1.6, 1.3], [2, -6.4, 9.2, 1.15], [2, 6.8, 11.6, 1.15], [0, -16.6, 13.6, 1.3], [0, 16.6, 14, 1.3], [3, -9.6, 17.4, 1.3], [3, 10.4, 18, 1.3]].forEach(a => tree(...a)); bushes([[-3.2, 9.2], [3.2, 9.2], [-3.2, 13.8], [3.2, 13.8], [-6.6, -6.2], [16, 11], [-16, 10.4]]);
    [[-2.9, 6.6], [2.9, 6.6], [-6.2, -.2], [6.2, -.2], [-2.9, -7.4], [2.9, -7.4], [-7.4, 7.2], [7.4, 7.2], [-2.7, 16], [2.7, 16]].forEach(a => lampAt(...a, 2.8));
  }
  // light shafts and falling petals
  for (let i = 0; i < (year == 26 ? 0 : 6); i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.6 + rnd() * 2, 22), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u;void main(){float a=smoothstep(0.,.5,u.x)*smoothstep(1.,.5,u.x)*smoothstep(0.,.35,u.y)*(1.-u.y*.5);gl_FragColor=vec4(1.,.86,.6,a*.1);}' })); m.position.set(-12 + i * 5, 8, -6 + rnd() * 12); m.rotation.z = -.55; scene.add(m); }
  const N = 90, pg = new THREE.BufferGeometry(), pp = new Float32Array(N * 3), ps = [...Array(N)].map(() => [rnd() * 36 - 18, rnd() * 9, rnd() * 34 - 15, rnd() * 6]); pg.setAttribute('position', new THREE.BufferAttribute(pp, 3)); const pt = new THREE.Points(pg, new THREE.PointsMaterial({ color: th.petal, size: .13 })); pt.frustumCulled = false; scene.add(pt);
  anim.push(t => { ps.forEach((p, i) => { const y = 9 - ((9 - p[1] + t * .55) % 9); pp[i * 3] = p[0] + Math.sin(t * .8 + p[3]) * .7 + (9 - y) * .3; pp[i * 3 + 1] = y; pp[i * 3 + 2] = p[2] + Math.cos(t * .6 + p[3]) * .4; }); pg.attributes.position.needsUpdate = true; });
  const wet = year == 26, south = 19.6, north = year == 25 ? -13.4 : year == 26 ? -14.3 : -13.6, blocked = (x, z) => (wet && z < -8.4 && Math.abs(x) > 1.75) || x < -17.4 || x > 17.4 || z > south || z < north || (pond && ((x - pond[0]) / pond[2]) ** 2 + ((z - pond[1]) / pond[3]) ** 2 < 1) || solids.some(s => x > s[0] - .35 && x < s[1] + .35 && z > s[2] - .2 && z < s[3] + .3);
  // anything leafy between the camera and the visitor thins out, and roofs open when you step under them
  const clear = (p, k) => { for (const [M, a, b, c, d] of fades) { const under = p.x > a && p.x < b && p.z > c && p.z < d; M.opacity += ((under ? .12 : 1) - M.opacity) * k; M.depthWrite = M.opacity > .9; } for (const [m, w, d] of veil) { const hit = m.position.z > p.z && m.position.z < p.z + d && Math.abs(m.position.x - p.x) < w, M = m.material, o = M.opacity + ((hit ? .22 : 1) - M.opacity) * k; M.opacity = o; const t = o < .98; if (M.transparent != t) { M.transparent = t; M.depthWrite = !t; M.alphaTest = t ? .1 : .5; M.needsUpdate = true; } } };
  return { scene, sun, boats, from: th.from, anim, blocked, solids, clear };
}
// One pass: tilt-shift blur, soft bloom from the mip chain, warm grade.
export class Post {
  constructor(r) {
    this.r = r; this.rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 2, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.scene = new THREE.Scene(); this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.m = new THREE.ShaderMaterial({ uniforms: { t: { value: this.rt.texture }, s: { value: new THREE.Vector2() }, focus: { value: .47 }, fade: { value: 0 }, wipe: { value: 0 } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `varying vec2 u;uniform sampler2D t;uniform vec2 s;uniform float focus,fade,wipe;
void main(){float k=smoothstep(.17,.6,abs(u.y-focus));float R=k*s.y*.0052,L=max(0.,log2(max(R,1.))-.6);vec3 c=vec3(0);float w=0.;for(int i=0;i<13;i++){float a=float(i)*2.399,q=sqrt(float(i)/13.);vec3 e=textureLod(t,u+vec2(cos(a),sin(a))*q*R/s,L).rgb;float b=1.+dot(e,vec3(.4));c+=e*b;w+=b;}c/=w;
vec3 g=vec3(0);for(int i=3;i<7;i++)g+=max(textureLod(t,u,float(i)).rgb-.62,0.);c+=g*.22;
c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,.97);c=mix(c*vec3(.95,.99,1.07),c*vec3(1.05,1.01,.94),smoothstep(.15,.7,l));vec2 v=u-.5;c*=1.-dot(v,v)*.62;
if(wipe>0.)c*=1.-step(1.-wipe,length(v)*1.2);c*=1.-fade;gl_FragColor=vec4(c,1.);
#include <colorspace_fragment>
}` }); this.scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.m));
  }
  size(w, h) { this.rt.setSize(w, h); this.m.uniforms.s.value.set(w, h); }
  render(scene, cam) { this.r.setRenderTarget(this.rt); this.r.render(scene, cam); this.r.setRenderTarget(null); this.r.render(this.scene, this.cam); }
}
