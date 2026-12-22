// People. Eighteen bodies built from the MakeHuman base mesh (CC0), dressed for Bali, moved by recorded human motion (CMU).
// Every loop is turned into bone matrices once per body and kept in a texture, so that thousands can move at the same time.
import * as THREE from 'three';
const PI = Math.PI, S = Math.sin, C = Math.cos;
export const ALL = ['manager', 'bali_m1', 'bali_m2', 'bali_f1', 'bali_f2', 'staff_m', 'staff_f', 't_m1', 't_m2', 't_m3', 't_m4', 't_m5', 't_m6', 't_f1', 't_f2', 't_f3', 't_f4', 't_f5'], TOUR = ALL.filter(n => n[0] == 't');
export const CLIP = Object.fromEntries(['walk', 'stroll', 'run', 'stand', 'wait', 'wait2', 'talk', 'argue', 'phone', 'type', 'pull', 'carry', 'offer', 'sembah', 'wave', 'sit'].map((k, i) => [k, i]));
/* metres covered by one cycle of each walk, so that feet do not slide */
export const STEP = { walk: 1.55, stroll: 1.47, run: 2.53 };
export const F = { bit: (...k) => k.reduce((s, q) => s + 2 ** WEAR[q], 0) }; export const WEAR = { pack: 6, case: 7, offering: 13, phone: 15, laptop: 17 };
const STRIDE = 24, half = (b, o, n) => new Int16Array(b, o, n);

/* ---- files ---- */
export async function loadPeople(small, tick = () => { }) {
  const [cj, cb] = await Promise.all([fetch('fig/clips.json').then(r => r.json()), fetch('fig/clips.bin').then(r => r.arrayBuffer())]), n = cj.rows, nb = cj.bones.length, Q = half(cb, 0, n * nb * 4), P = half(cb, n * nb * 8, n * 3), tl = new THREE.TextureLoader(); let k = 0;
  const tex = async (f, c) => { const t = await tl.loadAsync(f); t.flipY = false; if (c) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = small ? 2 : 6; return t; };
  const figs = await Promise.all(ALL.map(async name => { const [b, map, nrm] = await Promise.all([fetch(`fig/${name}.bin`).then(r => r.arrayBuffer()), tex(`fig/${name}${small ? '_s' : ''}.webp`, 1), small ? null : tex(`fig/${name}_n.webp`)]); tick(++k / ALL.length); return figure(name, b, map, nrm, cj, Q, P); })); return { figs, clips: Object.keys(CLIP).map(k => cj.clips[k]), rows: n, nb };
}
function figure(name, b, map, nrm, cj, Q, P) {
  const hl = new DataView(b).getUint32(0, true), m = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, hl))); let o = 4 + hl; const lods = m.lods.map(([v, x]) => { const g = new THREE.InstancedBufferGeometry(), i16 = new THREE.InterleavedBuffer(new Int16Array(b, o, v * STRIDE / 2), STRIDE / 2), i8 = new THREE.InterleavedBuffer(new Int8Array(b, o, v * STRIDE), STRIDE), u16 = new THREE.InterleavedBuffer(new Uint16Array(b, o, v * STRIDE / 2), STRIDE / 2), u8 = new THREE.InterleavedBuffer(new Uint8Array(b, o, v * STRIDE), STRIDE), A = (k, buf, n, at, nm) => g.setAttribute(k, new THREE.InterleavedBufferAttribute(buf, n, at, nm));
    A('position', i16, 3, 0, true); A('kind', i16, 1, 3, false); A('normal', i8, 3, 8, true); A('uv', u16, 2, 6, true); A('bi', u8, 4, 16, false); A('bw', u8, 4, 20, true); g.setIndex(new THREE.BufferAttribute(new Uint16Array(b, o + v * STRIDE, x), 1)); const z = v * STRIDE + x * 2; o += z + (4 - z % 4) % 4; return g; });
  // forward kinematics for every stored frame: rotation from the clip, joints from this body
  const nb = cj.bones.length, par = cj.parents, J = m.J, W = nb * 3, D = new Float32Array(W * cj.rows * 4), X = new Float32Array(nb * 3), R = new Float32Array(nb * 9), hip = J[0][1] / .957;
  for (let y = 0; y < cj.rows; y++) for (let k = 0; k < nb; k++) {
    const q = (y * nb + k) * 4, a = Q[q] / 32767, c = Q[q + 1] / 32767, e = Q[q + 2] / 32767, w = Q[q + 3] / 32767, r = k * 9; R[r] = 1 - 2 * (c * c + e * e); R[r + 1] = 2 * (a * c - e * w); R[r + 2] = 2 * (a * e + c * w); R[r + 3] = 2 * (a * c + e * w); R[r + 4] = 1 - 2 * (a * a + e * e); R[r + 5] = 2 * (c * e - a * w); R[r + 6] = 2 * (a * e - c * w); R[r + 7] = 2 * (c * e + a * w); R[r + 8] = 1 - 2 * (a * a + c * c);
    const p = par[k]; for (let i = 0; i < 3; i++) { if (p < 0) X[k * 3 + i] = J[k][i] + (k ? 0 : P[y * 3 + i] / 32767 * 1.5 * hip); else { const s = p * 9 + i * 3; X[k * 3 + i] = X[p * 3 + i] + R[s] * (J[k][0] - J[p][0]) + R[s + 1] * (J[k][1] - J[p][1]) + R[s + 2] * (J[k][2] - J[p][2]); } }
    for (let i = 0; i < 3; i++) { const d = (y * W + k * 3 + i) * 4, s = r + i * 3; D[d] = R[s]; D[d + 1] = R[s + 1]; D[d + 2] = R[s + 2]; D[d + 3] = X[k * 3 + i] - (R[s] * J[k][0] + R[s + 1] * J[k][1] + R[s + 2] * J[k][2]); }
  }
  const t = new THREE.DataTexture(D, W, cj.rows, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return { name, m, lods, map, nrm, bones: t, D, W, J };
}

/* ---- drawing ---- */
const HEAD = `attribute float kind;attribute vec4 bi,bw,iP,iQ,iD,iC;uniform highp sampler2D bones;varying float vKind;varying vec4 vTint;
  mat4 bm(int b,int y){vec4 r0=texelFetch(bones,ivec2(b*3,y),0),r1=texelFetch(bones,ivec2(b*3+1,y),0),r2=texelFetch(bones,ivec2(b*3+2,y),0);return mat4(r0.x,r1.x,r2.x,0.,r0.y,r1.y,r2.y,0.,r0.z,r1.z,r2.z,0.,r0.w,r1.w,r2.w,1.);}
  mat4 full(int b){mat4 a=bm(b,int(iQ.x+.5))*(1.-iQ.z)+bm(b,int(iQ.y+.5))*iQ.z;if(iD.w>.003)a=a*(1.-iD.w)+(bm(b,int(iD.x+.5))*(1.-iD.z)+bm(b,int(iD.y+.5))*iD.z)*iD.w;return a;}
  mat4 pose(){mat4 m=full(int(bi.x))*bw.x;if(bw.y>.01)m+=full(int(bi.y))*bw.y;if(bw.z>.01)m+=full(int(bi.z))*bw.z;return m/m[3][3];}
  vec3 yaw(vec3 p){float c=cos(iP.w),s=sin(iP.w);return vec3(p.x*c+p.z*s,p.y,-p.x*s+p.z*c);}
  vec3 place(mat4 M){return yaw((M*vec4(position*2.4,1.)).xyz*iQ.w)+iP.xyz;}`;
function material(f, U) {
  const mat = new THREE.MeshStandardMaterial({ map: f.map, roughness: .85, metalness: 0, side: THREE.DoubleSide, alphaTest: .4, alphaToCoverage: true, envMapIntensity: .9 });
  mat.onBeforeCompile = s => {
    s.uniforms.bones = { value: f.bones }; s.uniforms.nm = { value: f.nrm }; Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + HEAD).replace('#include <beginnormal_vertex>', 'mat4 M_=pose();vec3 objectNormal=yaw(mat3(M_)*normal);').replace('#include <begin_vertex>', 'vec3 transformed=place(M_);vKind=kind;vTint=iC;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying float vKind;varying vec4 vTint;uniform sampler2D nm;uniform vec3 sunV,sunC;
      vec3 hue(vec3 c,float a){vec3 k=vec3(.57735);float cs=cos(a);return c*cs+cross(k,c)*sin(a)+k*dot(k,c)*(1.-cs);}`)
      .replace('#include <map_fragment>', `#include <map_fragment>
      int kd=int(vKind+.5);if(kd==1){vec3 q=max(hue(diffuseColor.rgb,vTint.x),0.);diffuseColor.rgb=mix(vec3(dot(q,vec3(.3,.55,.15))),q,vTint.w)*vTint.y;}else if(kd==2)diffuseColor.rgb*=vTint.z;else if(kd==0)diffuseColor.rgb=pow(diffuseColor.rgb,vec3(.92))*vec3(1.04,.99,.97);`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=kd==0?.52:kd==5?.08:kd==3?.42:kd==4?.5:.88;')
      .replace('#include <normal_fragment_maps>', f.nrm ? `if(kd==1||kd==2){vec3 mn=texture2D(nm,vMapUv*vec2(1.,2.)).xyz*2.-1.;mn.xy*=1.1;vec3 q0=dFdx(-vViewPosition),q1=dFdy(-vViewPosition);vec2 s0=dFdx(vMapUv),s1=dFdy(vMapUv);vec3 a=cross(q1,normal),b=cross(normal,q0);vec3 T=a*s0.x+b*s1.x,B=a*s0.y+b*s1.y;float dt=max(dot(T,T),dot(B,B));float sc=dt==0.?0.:inversesqrt(dt);normal=normalize(T*(mn.x*sc)+B*(-mn.y*sc)+normal*mn.z);}` : '')
      // light that travels under the skin, and the bright edge against a low sun
      .replace('#include <opaque_fragment>', `vec3 vd=normalize(vViewPosition);float nl=dot(normal,sunV),ed=pow(1.-max(dot(normal,vd),0.),3.);if(kd==0){outgoingLight+=diffuseColor.rgb*vec3(1.,.28,.12)*sunC*.10*smoothstep(-.45,.15,nl)*smoothstep(.55,.05,nl);}float back=max(dot(-vd,sunV),0.);outgoingLight+=diffuseColor.rgb*sunC*ed*(kd==3?.10:.22)*(.25+back*1.6)*smoothstep(-.5,.4,nl);\n#include <opaque_fragment>`); };
  mat.customProgramCacheKey = () => 'people' + (f.nrm ? 1 : 0);
  const dm = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); dm.onBeforeCompile = s => { s.uniforms.bones = { value: f.bones }; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + HEAD).replace('#include <begin_vertex>', 'mat4 M_=pose();vec3 transformed=place(M_);vKind=kind;vTint=iC;'); }; dm.customProgramCacheKey = () => 'peopled'; return [mat, dm];
}

export class People {
  /* data from loadPeople; caps: most people per body at each level of detail */
  constructor(scene, data, caps, U = {}) {
    this.d = data; this.U = U; this.G = data.figs.map(f => { const [mat, dm] = material(f, U); return f.lods.map((g, L) => { const cap = f.name == 'manager' ? 4 : caps[L], A = {}; for (const k of ['iP', 'iQ', 'iD', 'iC']) { A[k] = new Float32Array(cap * 4); g.setAttribute(k, new THREE.InstancedBufferAttribute(A[k], 4).setUsage(THREE.DynamicDrawUsage)); } g.instanceCount = 0; const m = new THREE.Mesh(g, mat); m.customDepthMaterial = dm; m.frustumCulled = false; m.castShadow = L < 2; m.receiveShadow = true; m.visible = false; scene.add(m); return { g, m, A, cap, n: 0 }; }); });
    const tot = caps.reduce((a, b) => a + b, 0) * data.figs.length, bg = new THREE.InstancedBufferGeometry(), pl = new THREE.PlaneGeometry(1, 1).rotateX(-PI / 2); bg.index = pl.index; bg.setAttribute('position', pl.attributes.position); bg.setAttribute('uv', pl.attributes.uv); this.bcap = Math.min(tot, 4200); this.bA = new Float32Array(this.bcap * 4); bg.setAttribute('iP', new THREE.InstancedBufferAttribute(this.bA, 4).setUsage(THREE.DynamicDrawUsage));
    this.blob = new THREE.Mesh(bg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, vertexShader: 'attribute vec4 iP;varying vec2 u;void main(){u=uv*2.-1.;gl_Position=projectionMatrix*viewMatrix*vec4(position*vec3(.92,1.,.92)+iP.xyz+vec3(0.,.012,0.),1.);}', fragmentShader: 'varying vec2 u;void main(){float r=length(u);gl_FragColor=vec4(.02,.01,.03,.46*pow(max(1.-r,0.),1.5));}' })); this.blob.frustumCulled = false; this.blob.renderOrder = 1; scene.add(this.blob);
    this.K = {}; for (const [k, g, c, mt] of props(caps[0] > 12)) { const m = new THREE.InstancedMesh(g, mt, c); m.frustumCulled = false; m.castShadow = k != 'caseLo'; m.receiveShadow = true; m.count = 0; if (k != 'phone' && k != 'laptop' && k != 'gebogan') m.setColorAt(0, new THREE.Color()); scene.add(m); this.K[k] = m; }
  }
  begin() { for (const f of this.G) for (const l of f) l.n = 0; for (const k in this.K) this.K[k].count = 0; this.nb = 0; }
  row(c, ph, o, k) { const [r, n] = this.d.clips[c], f = (ph - Math.floor(ph)) * n, i = Math.min(n - 1, f | 0); o[k] = r + i; o[k + 1] = r + (i + 1) % n; o[k + 2] = f - i; }
  /* p: { x, y, z, a, clip, ph, clip2, ph2, mix, look, flags } */
  add(L, p) {
    const lk = p.look, f = this.G[lk.fig]; while (L < 3 && f[L].n >= f[L].cap) L++; const l = f[L]; if (l.n >= l.cap) return; const i = l.n++ * 4, { iP, iQ, iD, iC } = l.A; iP[i] = p.x; iP[i + 1] = p.y; iP[i + 2] = p.z; iP[i + 3] = p.a; this.row(p.clip, p.ph, iQ, i); iQ[i + 3] = lk.size; if (p.mix) { this.row(p.clip2, p.ph2 ?? p.ph, iD, i); iD[i + 3] = p.mix; } else iD[i + 3] = 0; iC[i] = lk.hue; iC[i + 1] = lk.val; iC[i + 2] = lk.low; iC[i + 3] = lk.sat; if (this.nb < this.bcap) { const b = this.nb++ * 4; this.bA[b] = p.x; this.bA[b + 1] = p.y; this.bA[b + 2] = p.z; }
    const fl = p.flags ?? lk.flags; if (fl) this.hold(L, p, lk, fl, p.mix > .5 ? iD[i] : iQ[i]);
  }
  hold(L, p, k, fl, row) {
    const has = b => (fl >> b) & 1, M = this.M ||= new THREE.Matrix4(), O = this.O ||= new THREE.Matrix4(), put = (n, col) => { const m = this.K[n]; if (m.count >= m.instanceMatrix.count) return; m.setMatrixAt(m.count, M); if (col) m.setColorAt(m.count, col); m.count++; }, f = this.d.figs[k.fig], base = () => M.makeRotationY(p.a).scale(V.set(k.size, k.size, k.size)).setPosition(p.x, p.y, p.z), bone = b => { const D = f.D, o = (row * f.W + b * 3) * 4; O.set(D[o], D[o + 1], D[o + 2], D[o + 3], D[o + 4], D[o + 5], D[o + 6], D[o + 7], D[o + 8], D[o + 9], D[o + 10], D[o + 11], 0, 0, 0, 1); return base().multiply(O); };
    if (has(7)) { base(); if (p.clip == CLIP.pull) M.multiply(O.makeRotationX(-.52).setPosition(-.23, .02, -.72)); else M.multiply(O.makeRotationY(k.rnd * 2 - 1).setPosition(-.42, 0, -.06 + k.rnd * .2)); put(L < 2 ? 'case' : 'caseLo', k.bag); }
    if (L > 2) { if (has(13)) { bone(4); M.multiply(O.makeTranslation(0, f.m.h - .02, f.J[4][2])); put('gebogan'); } return; }
    if (has(6)) { bone(2); M.multiply(O.makeTranslation(0, f.J[3][1] - .30, f.J[2][2] - .135)); put('pack', k.bag2); } if (has(13)) { bone(4); M.multiply(O.makeTranslation(0, f.m.h - .02, f.J[4][2])); put('gebogan'); }
    if (has(15) && L < 2) { base(); M.multiply(O.makeRotationX(-.55).setPosition(-.012, f.J[2][1] + .115, .335)); put('phone'); } if (has(17)) { base(); M.multiply(O.makeTranslation(0, f.J[2][1] - .19, .37)); put('laptop'); }
  }
  end() { for (const f of this.G) for (const l of f) { l.m.visible = l.n > 0; l.g.instanceCount = l.n; if (l.n) for (const k in l.A) { const a = l.g.attributes[k]; a.clearUpdateRanges(); a.addUpdateRange(0, l.n * 4); a.needsUpdate = true; } } for (const k in this.K) { const m = this.K[k]; m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; } const a = this.blob.geometry.attributes.iP; this.blob.geometry.instanceCount = this.nb; a.clearUpdateRanges(); a.addUpdateRange(0, this.nb * 4); a.needsUpdate = true; }
}
const V = new THREE.Vector3();

/* ---- things people carry ---- */
function rbox(w, h, d, r, n = 4, fn) { const g = new THREE.BoxGeometry(w, h, d, n * 2 + 4, n * 2 + 6, n * 2), p = g.attributes.position, q = new THREE.Vector3(), c = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { q.fromBufferAttribute(p, i); c.set(Math.max(-w / 2 + r, Math.min(w / 2 - r, q.x)), Math.max(-h / 2 + r, Math.min(h / 2 - r, q.y)), Math.max(-d / 2 + r, Math.min(d / 2 - r, q.z))); q.sub(c); if (q.lengthSq() > 1e-9) q.setLength(r); q.add(c); fn?.(q); p.setXYZ(i, q.x, q.y, q.z); } g.computeVertexNormals(); return g; }
function join(L) { const P = [], N = [], K = [], I = []; for (const [g0, c, m] of L) { const g = g0.clone(); if (m) g.applyMatrix4(m); const o = P.length / 3, p = g.attributes.position.array, n = g.attributes.normal.array, k = new THREE.Color(c); for (let i = 0; i < p.length; i += 3) { P.push(p[i], p[i + 1], p[i + 2]); N.push(n[i], n[i + 1], n[i + 2]); K.push(k.r, k.g, k.b); } const x = g.index ? g.index.array : [...Array(p.length / 3).keys()]; for (const i of x) I.push(i + o); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); g.setIndex(I); return g; }
const at = (x, y, z, rx = 0, ry = 0, rz = 0) => new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rx, ry, rz)).setPosition(x, y, z);
function props(big) {
  const std = o => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .5, metalness: .05, ...o }), cyl = (a, b, h, n = 10) => new THREE.CylinderGeometry(a, b, h, n), W = '#ffffff', D = '#17181b';
  const rib = q => { if (Math.abs(q.z) > .115) q.z += Math.sign(q.z) * .006 * Math.cos(q.x * 90); };
  const cs = join([[rbox(.42, .60, .25, .045, 7, rib), W, at(0, .36, 0)], ...[-.17, .17].flatMap(x => [-.09, .09].map(z => [cyl(.028, .028, .022, 12), D, at(x, .028, z, 0, 0, PI / 2)])), ...[-.07, .07].map(x => [cyl(.008, .008, .34, 6), '#a9adb2', at(x, .82, -.09)]), [rbox(.18, .028, .03, .012, 2), D, at(0, .99, -.09)], [new THREE.TorusGeometry(.04, .009, 6, 10, PI), D, at(0, .66, .02)], [rbox(.425, .02, .255, .009, 2), D, at(0, .36, 0)]]);
  const lo = join([[rbox(.42, .60, .25, .04, 1), W, at(0, .36, 0)], [cyl(.012, .012, .34, 3), '#888888', at(0, .82, -.09)]]);
  const pk = join([[rbox(.30, .44, .17, .07, 5, q => { if (q.z < 0) q.z -= .02 * Math.cos(q.y * 5); }), W, at(0, .02, -.03)], [rbox(.22, .20, .07, .03, 4), W, at(0, -.07, -.135)], [rbox(.23, .012, .012, .005, 1), D, at(0, .04, -.165)], ...[-.10, .10].map(x => [new THREE.TorusGeometry(.145, .018, 6, 14, PI), D, at(x, .08, .04, 0, PI / 2, 0)])]);
  const ph = join([[rbox(.074, .152, .009, .004, 2), D], [new THREE.PlaneGeometry(.066, .14).rotateY(PI), '#9fd6ff', at(0, 0, -.0052)]]), lp = join([[rbox(.33, .014, .23, .006, 2), '#b9bdc2'], [rbox(.33, .22, .010, .005, 2), '#b9bdc2', at(0, .11, .13, .22)], [new THREE.PlaneGeometry(.31, .195).rotateY(PI), '#ffe2a8', at(0, .112, .122, .22)]]);
  // gebogan: fruit, cakes and flowers built up on a silver dish
  const G = [[cyl(.16, .10, .05, 20), '#d8b25a', at(0, .03, 0)], [cyl(.045, .11, .52, 10), '#7f9a3c', at(0, .30, 0)]], sph = new THREE.SphereGeometry(1, big ? 9 : 6, big ? 7 : 5), cols = ['#c8371f', '#e8a51f', '#8fb02f', '#d9772a', '#f1d9a6', '#b52a4a']; let y = .09, R = .13; for (let t = 0; t < 7; t++) { const r = .036 - t * .0022, n = Math.max(4, Math.floor(PI * R / r)); for (let i = 0; i < n; i++) { const a = i / n * 2 * PI + t * .4, m = at(C(a) * R, y, S(a) * R); m.scale(new THREE.Vector3(r, r * .92, r)); G.push([sph, cols[t % 6], m]); } y += r * 1.72; R -= .0135; } for (let i = 0; i < 7; i++) { const a = i / 7 * 2 * PI, m = at(C(a) * .035, y + .05, S(a) * .035, S(a) * .5, 0, -C(a) * .5); m.scale(new THREE.Vector3(.012, .085, .022)); G.push([sph, i % 2 ? '#f6ecc0' : '#e9c94a', m]); } const top = at(0, y + .13, 0); top.scale(new THREE.Vector3(.022, .06, .022)); G.push([sph, '#c8371f', top]);
  const hard = std({ roughness: .32, metalness: .1 }); return [['case', cs, big ? 420 : 120, hard], ['caseLo', lo, big ? 1600 : 500, hard], ['pack', pk, big ? 260 : 60, std({ roughness: .85 })], ['phone', ph, big ? 160 : 40, std({ roughness: .3, emissive: '#223344', emissiveIntensity: .5 })], ['laptop', lp, 40, std({ roughness: .4, metalness: .4 })], ['gebogan', join(G), 60, std({ roughness: .55 })]];
}

/* ---- who is who ---- */
const BAG = ['#1b2a3d', '#a8322a', '#d9a02b', '#1f6f68', '#c9ccd0', '#2a2b2f', '#7a4a86', '#e4ddd0', '#3f6ea8', '#c7683c'].map(c => new THREE.Color(c)), id = n => ALL.indexOf(n), some = (r, a) => a[Math.floor(r() * a.length)];
const base = (r, fig, o = {}) => ({ fig, size: .985 + (r() - .5) * .06, hue: 0, val: 1, low: 1, sat: 1, bag: some(r, BAG), bag2: BAG[[0, 1, 3, 5, 8, 9][Math.floor(r() * 6)]], flags: 0, rnd: r(), ...o });
export function tourist(r) { const n = some(r, TOUR), suit = n == 't_m5', l = base(r, id(n), suit ? { val: .8 + r() * 1.6, low: 1 } : { hue: r() * 2 * PI, val: .72 + r() * .45, low: .55 + r() * .6, sat: r() < .3 ? .12 : .35 + r() * .4 }); if (!suit && r() < .3) l.flags += 2 ** 6; return l; }
export const balinese = (r, o = {}) => base(r, id((o.w ?? r() < .5) ? some(r, ['bali_f1', 'bali_f2']) : some(r, ['bali_m1', 'bali_m2'])), { hue: (r() - .5) * .5 });
export const staff = r => base(r, id(r() < .5 ? 'staff_m' : 'staff_f'));
export const manager = () => base(() => .5, 0, { size: 1 });
