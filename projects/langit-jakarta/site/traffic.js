// Real flights, no identities. Each point holds a time, a position, a height and what the aircraft said about its GPS.
import { THREE, VE, ICE, RED, DIM } from './view.js';

export const GOOD = 0, POOR = 1, SILENT = 2, UNKNOWN = 3; // silent: nothing received for over 30 s. unknown: received, without a quality value

export async function load(name) {
  const r = await fetch('flights/' + name + '.bin'); if (!r.ok) throw Error(name);
  const b = await r.arrayBuffer(), v = new DataView(b), n = v.getUint16(4, true), F = []; let o = 14;
  for (let i = 0; i < n; i++) {
    const cls = v.getUint8(o), id = v.getUint16(o + 1, true), m = v.getUint16(o + 3, true); o += 5; // id only counts aircraft inside this file
    const f = { cls, id, n: m, t: new Float32Array(m), x: new Float32Array(m), y: new Float32Array(m), z: new Float32Array(m), s: new Uint8Array(m), i: 0 };
    for (let k = 0; k < m; k++, o += 8) {
      const a = v.getUint16(o + 6, true);
      f.t[k] = v.getUint16(o, true); f.x[k] = v.getInt16(o + 2, true) / 100; f.z[k] = -v.getInt16(o + 4, true) / 100;
      f.y[k] = (a >> 2) * 10 * .0003048 * VE; f.s[k] = a & 3;
    }
    F.push(f);
  }
  return F;
}

// Position at time T, or null when the flight is not in view. Between two points it is a straight line; .s says how far to trust it.
export function pos(f, T, out) {
  if (T < f.t[0] || T > f.t[f.n - 1]) return null;
  let i = f.t[f.i] > T ? 0 : f.i; while (i < f.n - 2 && f.t[i + 1] <= T) i++; f.i = i;
  const k = (T - f.t[i]) / Math.max(1e-3, f.t[i + 1] - f.t[i]), mix = a => a[i] + (a[i + 1] - a[i]) * k;
  out.set(mix(f.x), mix(f.y), mix(f.z)); out.s = f.s[i]; return out;
}

function planeGeometry() { // one unit long, nose at -z
  const P = [], tri = (...v) => v.forEach(p => P.push(...p)), quad = (a, b, c, d) => { tri(a, b, c); tri(c, b, d); };
  const tube = (S, n, ox = 0) => { const R = S.map(([z, r, y]) => [...Array(n)].map((_, i) => [Math.cos(i / n * 6.2832) * r + ox, Math.sin(i / n * 6.2832) * r + y, z])); for (let k = 0; k < R.length - 1; k++) for (let i = 0; i < n; i++) { const j = (i + 1) % n; quad(R[k][i], R[k + 1][i], R[k][j], R[k + 1][j]); } };
  tube([[-.5, .003, -.012], [-.485, .02, -.008], [-.45, .038, -.003], [-.4, .05, 0], [.2, .052, 0], [.33, .042, .009], [.44, .022, .022], [.5, .006, .03]], 14);
  const slab = (r, t, h) => { const [a, b] = r, [c, d] = t, up = (p, s) => [p[0], p[1] + s, p[2]]; quad(up(a, h), up(b, h), up(c, h * .4), up(d, h * .4)); quad(up(a, -h), up(b, -h), up(c, -h * .4), up(d, -h * .4)); quad(up(a, h), up(a, -h), up(c, h * .4), up(c, -h * .4)); quad(up(b, h), up(b, -h), up(d, h * .4), up(d, -h * .4)); };
  for (const q of [-1, 1]) {
    slab([[q * .04, -.022, -.14], [q * .04, -.022, .07]], [[q * .46, .022, .09], [q * .46, .022, .135]], .008);
    slab([[q * .46, .022, .092], [q * .46, .022, .135]], [[q * .475, .062, .13], [q * .475, .062, .15]], .003);
    slab([[q * .02, .02, .37], [q * .02, .02, .46]], [[q * .165, .03, .455], [q * .165, .03, .49]], .004);
    tube([[-.115, .017, -.05], [-.105, .024, -.05], [-.04, .024, -.05], [-.005, .014, -.048]], 10, q * .155);
  }
  const fin = (a, b, c, d) => { const s = (p, x) => [x, p[1], p[2]]; for (const x of [-.004, .004]) quad(s(a, x), s(b, x), s(c, x * .4), s(d, x * .4)); }; fin([0, .035, .33], [0, .03, .47], [0, .185, .455], [0, .185, .505]);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); return g;
}
export const PLANE = planeGeometry();
export function planeMat() { // flat faces, light from above, a cold rim, lit cabin windows
  const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { color: { value: ICE.clone() } },
    vertexShader: `uniform vec3 color;varying vec3 W,L,C;void main(){L=position;mat4 M=modelMatrix;C=color;
      #ifdef USE_INSTANCING
      M=M*instanceMatrix;
      #endif
      #ifdef USE_INSTANCING_COLOR
      C=instanceColor;
      #endif
      vec4 w=M*vec4(position,1.);W=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader: `varying vec3 W,L,C;void main(){vec3 V=normalize(cameraPosition-W),n=normalize(cross(dFdx(W),dFdy(W)));if(dot(n,V)<0.)n=-n;
      float key=max(dot(n,normalize(vec3(.35,.9,.25))),0.),rim=pow(1.-max(dot(n,V),0.),2.2);vec3 c=C*(.17+.62*key)+mix(C,vec3(.62,.82,1.),.6)*rim*.55;
      float w=step(.045,abs(L.x))*step(abs(L.y-.014),.006)*step(-.4,L.z)*step(L.z,.26)*step(.45,fract(L.z*46.))*step(abs(L.x),.056);c=mix(c,vec3(1.,.97,.9),w*.85);gl_FragColor=vec4(c,1.);}` });
  m.color = m.uniforms.color.value; return m;
}

const RIBBON_V = `attribute vec4 A,B;attribute float S,D;uniform float T,from,mute,trail,floor_,w,cut;uniform vec2 res;uniform float soft;varying float v,al,s,km,al2,ln;
  void main(){v=position.y;s=S;gl_Position=vec4(2.,2.,2.,1.);if(A.w>T||B.w<from)return;
  float k=clamp((T-A.w)/max(B.w-A.w,.01),0.,1.);vec3 q=mix(A.xyz,B.xyz,k);float t=mix(A.w,min(B.w,T),position.x);
  vec4 a=projectionMatrix*modelViewMatrix*vec4(A.xyz,1.),b=projectionMatrix*modelViewMatrix*vec4(q,1.);if(a.w<.05||b.w<.05)return;
  vec2 d=(b.xy/b.w-a.xy/a.w)*res;float l=length(d);d=l>1e-4?d/l:vec2(1.,0.);vec4 p=mix(a,b,position.x);float age=T-t;km=D+position.x*distance(A.xyz,q);
  al=max(exp(-age/trail)*(1.+1.2*exp(-age/60.)),floor_*(1.+step(abs(S-1.),.1)*1.6))*(1.-smoothstep(cut*.5,cut,age));if(S>1.5)al*=.55;if(S>.5&&S<1.5&&A.w<mute)al*=mix(.25,0.,soft);
  float wd=(S>1.5?3.4:S>.5?7.5:5.)*w,cap=mix(.15,wd,soft);ln=l*.5/wd;al2=(position.x*2.-1.)*(ln+cap/wd);p.xy+=(vec2(-d.y,d.x)*position.y*wd+d*(position.x*2.-1.)*cap)/res*2.*p.w;gl_Position=p;}`;
const RIBBON_F = `varying float v,al,s,km,al2,ln;uniform vec3 ice,red,dim;uniform float gain,soft;void main(){float d=mix(abs(v),length(vec2(max(abs(al2)-ln,0.),v)),soft);if(d>1.)discard;float c=mix(smoothstep(.34,.12,d)+.30*pow(1.-d,2.2),pow(1.-d,2.4),soft);
  if(s>1.5&&s<2.5)c*=step(.5,fract(km/2.4))*(1.-soft);vec3 k=s>1.5?dim:s>.5?red*1.15:ice*.62;gl_FragColor=vec4(k*c*al*gain,1.);}`;

// A glow that keeps its size on screen: navigation lights, strobes
class Glow {
  constructor(max) {
    const g = new THREE.BufferGeometry(); this.p = new Float32Array(max * 3); this.c = new Float32Array(max * 3); this.z = new Float32Array(max); this.max = max; this.n = 0;
    g.setAttribute('position', new THREE.BufferAttribute(this.p, 3)); g.setAttribute('c', new THREE.BufferAttribute(this.c, 3)); g.setAttribute('z', new THREE.BufferAttribute(this.z, 1));
    this.mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { px: { value: 1 } }, vertexShader: 'attribute vec3 c;attribute float z;uniform float px;varying vec3 k;void main(){k=c;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_PointSize=z*px;}', fragmentShader: 'varying vec3 k;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(k*(pow(max(1.-d,0.),2.6)*.8+smoothstep(.2,.04,d)),1.);}' });
    this.o = new THREE.Points(g, this.mat); this.o.frustumCulled = false;
  }
  add(x, y, z, col, k, size) { if (this.n >= this.max) return; const i = this.n++; this.p.set([x, y, z], i * 3); this.c.set([col.r * k, col.g * k, col.b * k], i * 3); this.z[i] = size; }
  end() { const g = this.o.geometry; g.setDrawRange(0, this.n); for (const a of Object.values(g.attributes)) a.needsUpdate = true; this.n = 0; }
}

export class Traffic {
  constructor(F, len, [heard, poor]) {
    this.F = F; this.len = len; this.g = new THREE.Group(); this.vis = []; this.max = 160; this.last = 0;
    const n = F.reduce((s, f) => s + f.n - 1, 0), a = new Float32Array(n * 4), b = new Float32Array(n * 4), s = new Float32Array(n), D = new Float32Array(n); let i = 0;
    for (const f of F) { let d = 0; for (let k = 0; k < f.n - 1; k++, i++) { a.set([f.x[k], f.y[k], f.z[k], f.t[k]], i * 4); b.set([f.x[k + 1], f.y[k + 1], f.z[k + 1], f.t[k + 1]], i * 4); s[i] = f.s[k]; D[i] = d; d += Math.hypot(f.x[k + 1] - f.x[k], f.y[k + 1] - f.y[k], f.z[k + 1] - f.z[k]); } }
    const g = this.geo = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, -1, 0, 1, -1, 0, 0, 1, 0, 1, 1, 0], 3)); g.setIndex([0, 1, 2, 2, 1, 3]);
    for (const [k, v, z] of [['A', a, 4], ['B', b, 4], ['S', s, 1], ['D', D, 1]]) g.setAttribute(k, new THREE.InstancedBufferAttribute(v, z)); g.instanceCount = n;
    this.u = { T: { value: 0 }, from: { value: -1 }, mute: { value: -1 }, trail: { value: 900 }, floor_: { value: .05 }, res: { value: new THREE.Vector2(1, 1) }, ice: { value: ICE }, red: { value: RED }, dim: { value: DIM } };
    const ribbon = own => { const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { ...this.u, ...own }, vertexShader: RIBBON_V, fragmentShader: RIBBON_F })); m.frustumCulled = false; this.g.add(m); return m; };
    this.w = { value: 1 }; this.wide = { value: 6 };
    this.lines = ribbon({ w: this.w, gain: { value: 1 }, soft: { value: 0 }, cut: { value: 1e9 } }); this.halo = ribbon({ w: this.wide, gain: { value: .13 }, soft: { value: 1 }, cut: { value: 420 } });
    this.im = new THREE.InstancedMesh(PLANE, planeMat(), this.max); this.im.frustumCulled = false; this.im.setColorAt(0, ICE); this.glow = new Glow(this.max * 4); this.g.add(this.im, this.glow.o);
    this.p = new THREE.Vector3(); this.q = new THREE.Vector3(); this.v = new THREE.Vector3(); this.m = new THREE.Matrix4(); this.sc = new THREE.Vector3(); this.qt = new THREE.Quaternion(); this.eu = new THREE.Euler(0, 0, 0, 'YXZ'); this.col = new THREE.Color();
    this.heard = heard; this.poor = poor; // when each aircraft was first heard, and when it first reported poor GPS: from every raw report, so a little more than the lines show
  }
  count(T) { const c = L => { let a = 0, b = L.length; while (a < b) { const m = a + b >> 1; if (L[m] <= T) a = m + 1; else b = m; } return a; }; return [c(this.poor), c(this.heard)]; }
  pose(f, T, o) {
    const t0 = Math.max(f.t[0], T - 12), t1 = Math.min(f.t[f.n - 1], T + 12), a = pos(f, t0, this.p), b = pos(f, t1, this.q), dx = b.x - a.x, dz = b.z - a.z, h = Math.hypot(dx, dz);
    if (h > .05) { o.hdg = Math.atan2(-dx, -dz); o.pit = Math.atan2((b.y - a.y) / VE * 2, h); } o.kmh = h / Math.max(1, t1 - t0) * 3600; return o;
  }
  // only: the flight being ridden, drawn at size `big`. turn: called when an aircraft's GPS goes poor or recovers.
  tick(T, cam, { only, big = 1, now = 0, turn, fade = 0 } = {}) {
    this.u.T.value = T; const step = T - this.last; this.last = T; let n = 0; this.vis.length = 0; const v = this.v;
    for (const f of this.F) {
      const p = pos(f, T, v); if (!p) { f.was = null; continue; } if (p.y / VE < .03 && f != only) continue; if (n >= this.max) break;
      const { x, y, z, s } = p, d = cam.position.distanceTo(v), size = f == only ? big : Math.min(5, Math.max(.24, d * .031)) * (f.cls == 2 ? 1.25 : f.cls == 1 ? .8 : 1);
      if (s < 2) { if (turn && f.was != null && f.was != s && step > 0 && step < 90) turn(f, x, y, z, s == POOR); f.was = s; }
      const o = f.o ??= { hdg: 0, pit: 0, kmh: 0, ph: Math.random() }; this.pose(f, T, o); this.eu.set(o.pit, o.hdg, o.bank || 0); this.qt.setFromEuler(this.eu); this.m.compose(v.set(x, y, z), this.qt, this.sc.setScalar(size)); this.im.setMatrixAt(n, this.m);
      const lamp = s == POOR ? RED : s == GOOD ? ICE : DIM; this.im.setColorAt(n, this.col.copy(ICE).lerp(lamp, f == only ? 0 : .7).multiplyScalar(f == only ? 1 - fade * .72 : 1)); this.vis.push({ f, x, y, z, s, d }); n++;
      const strobe = ((now * .9 + o.ph) % 1) < .09 ? 1 : 0;
      if (f == only) { for (const q of [-1, 1]) { this.q.set(q * .475, .06, .14).applyMatrix4(this.m); this.glow.add(this.q.x, this.q.y, this.q.z, lamp, (.9 + strobe) * (1 - fade), 26 + strobe * 26); } this.q.set(0, .03, .5).applyMatrix4(this.m); this.glow.add(this.q.x, this.q.y, this.q.z, lamp, .7 * (1 - fade), 20); }
      else this.glow.add(x, y, z, lamp, s > 1 ? .35 : .55 + strobe * .7, (s == POOR ? 30 : 22) + strobe * 12);
    }
    this.im.count = n; this.im.instanceMatrix.needsUpdate = true; this.im.instanceColor.needsUpdate = true; this.glow.end();
  }
  dispose() { this.geo.dispose(); this.lines.material.dispose(); this.halo.material.dispose(); this.im.material.dispose(); this.im.dispose(); this.glow.o.geometry.dispose(); this.glow.mat.dispose(); this.g.removeFromParent(); }
}
