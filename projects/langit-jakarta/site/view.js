// The stage: terrain, city lights, runways, range rings and a small orbit camera. Units are km; height is drawn 4 times taller.
import * as THREE from 'three';
export { THREE }; export const VE = 4, ICE = new THREE.Color('#dcecf7'), RED = new THREE.Color('#ff3b2f'), DIM = new THREE.Color('#7f909e');
export const RUNWAYS = [[-6.113886, 106.644592, -6.103842, 106.669769], [-6.12106, 106.639, -6.10899, 106.668999], [-6.1426, 106.643997, -6.13032, 106.674004], [-6.27223, 106.878998, -6.26098, 106.903]];
const A = [-6.1256, 106.6559], K = Math.cos(A[0] * Math.PI / 180); export const geo = (la, lo) => [(lo - A[1]) * 111.32 * K, -(la - A[0]) * 110.57];
const img = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
export async function terrain(small) {
  const [im, li] = await Promise.all([img('terrain.png'), img('lights.webp')]), N = im.width, c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); const d = g.getImageData(0, 0, N, N).data, h = new Float32Array(N * N), f = new Uint16Array(N * N * 4);
  for (let i = 0; i < N * N; i++) { h[i] = (d[i * 4] * 256 + d[i * 4 + 1]) / 10000; f[i * 4] = THREE.DataUtils.toHalfFloat(h[i]); f[i * 4 + 1] = THREE.DataUtils.toHalfFloat(d[i * 4 + 2] / 255); f[i * 4 + 3] = 15360; }
  const T = new THREE.DataTexture(f, N, N, THREE.RGBAFormat, THREE.HalfFloatType); T.minFilter = T.magFilter = THREE.LinearFilter; T.needsUpdate = true; const LT = new THREE.Texture(li); LT.flipY = false; LT.needsUpdate = true;
  const S = small ? 256 : 420, geom = new THREE.PlaneGeometry(340, 340, S, S); geom.rotateX(-Math.PI / 2); const p = geom.attributes.position, uv = geom.attributes.uv, at = (x, z) => { const u = (x + 170) / 340 * (N - 1), v = (z + 170) / 340 * (N - 1); if (u < 0 || v < 0 || u > N - 1 || v > N - 1) return 0; return h[Math.round(v) * N + Math.round(u)]; };
  for (let i = 0; i < p.count; i++) { uv.setXY(i, (p.getX(i) + 170) / 340, (p.getZ(i) + 170) / 340); p.setY(i, at(p.getX(i), p.getZ(i)) * VE); }
  const m = new THREE.ShaderMaterial({ uniforms: { H: { value: T }, L: { value: LT }, dim: { value: 1 }, low: { value: 0 }, chart: { value: 0 }, pool: { value: [...Array(6)].map(() => new THREE.Vector4()) } }, vertexShader: 'varying vec2 u;varying vec3 w;void main(){u=uv;w=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec2 u;varying vec3 w;uniform sampler2D H,L;uniform float dim,low,chart;uniform vec4 pool[6];
    float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
    float line(float v,float t){float f=abs(fract(v-.5)-.5)/max(fwidth(v),1e-5);return 1.-smoothstep(t-.5,t+.5,f);}
    void main(){vec2 e=vec2(1./768.,0.);vec4 h=texture2D(H,u);float a=texture2D(H,u-e.xy).r-texture2D(H,u+e.xy).r,b=texture2D(H,u-e.yx).r-texture2D(H,u+e.yx).r;vec3 n=normalize(vec3(a*3.2,.9,b*3.2));
    float s=dot(n,normalize(vec3(-.55,.62,-.5)));float land=smoothstep(.35,.65,h.g);
    vec3 c=mix(vec3(.010,.016,.024),vec3(.026,.036,.048)+vec3(.10,.125,.15)*pow(max(s,0.),3.)*(.35+h.r*1.1),land);
    c+=vec3(.16,.21,.25)*line(h.r*4.,.6)*land*smoothstep(.05,.3,h.r)*.42;
    float coast=1.-smoothstep(0.,1.4,abs(h.g-.5)/max(fwidth(h.g),1e-4));c+=vec3(.22,.31,.38)*coast*(.75+chart*.9);
    // sea: a faint chart grid every 10 km, and every 2 km when flying low
    vec2 gd=abs(fract(w.xz/10.-.5)-.5)/fwidth(w.xz/10.),g2=abs(fract(w.xz/2.-.5)-.5)/fwidth(w.xz/2.);c+=vec3(.10,.15,.19)*((1.-smoothstep(0.,1.1,min(gd.x,gd.y)))*.30+(1.-smoothstep(0.,1.1,min(g2.x,g2.y)))*.16*low)*(1.-land);
    for(int i=0;i<6;i++){float q=length(w.xz-pool[i].xy)/pool[i].z;c+=mix(vec3(.62,.80,.95),vec3(1.,.20,.15),step(0.,-pool[i].w))*abs(pool[i].w)*exp(-q*q*3.)*(.35+land*.65);}
    float l=texture2D(L,u).r;// lit streets: grains that melt into their average when they get smaller than a pixel
    float g=0.;vec2 q=w.xz*2.6;float fw=max(fwidth(q.x),fwidth(q.y)),near=1.-smoothstep(.45,1.5,fw);vec2 id=floor(q),fr=fract(q)-.5-(vec2(hash(id+3.1),hash(id+5.7))-.5)*.5;float on=step(1.-l*.62,hash(id));g=mix(l*.62*.30,on*smoothstep(mix(.24,.075,low),.015,length(fr))*mix(1.8,3.2,low)*(.45+.75*hash(id+7.)),near);
    vec2 q2=w.xz*.8;float fw2=max(fwidth(q2.x),fwidth(q2.y));float k2=step(1.-l*.4,hash(floor(q2)+3.))*smoothstep(mix(.2,.05,low),.01,length(fract(q2)-.5-(vec2(hash(floor(q2)+1.3),hash(floor(q2)+8.9))-.5)*.6))*(1.-smoothstep(.5,1.6,fw2));
    if(low>.01){ // near the ground: street lamps on small crooked grids that bend slowly, always a pixel or two wide
      float px=length(fwidth(w.xz)),r=max(px*.75,.004),s=0.;vec2 b=w.xz+vec2(sin(w.z*1.3+sin(w.x*.7)),sin(w.x*1.1+2.*sin(w.z*.5)))*.16;
      vec2 cell=floor(b/1.7+vec2(hash(floor(vec2(b.y/1.7,3.))),0.)*.6);float a=hash(cell+.37)*3.14;vec2 p=mat2(cos(a),-sin(a),sin(a),cos(a))*b;
      float town=.25+.75*smoothstep(.25,.8,hash(cell+5.13));vec2 c1=vec2(p.x/.05,p.y/(.15+.12*hash(cell+2.71))),c2=vec2(p.y/.05,p.x/(.3+.3*hash(cell+8.2))),i1=floor(c1),i2=floor(c2);
      vec2 d1=(fract(c1)-.5-(vec2(hash(i1+9.1),hash(i1+3.3))-.5)*vec2(.6,.22))*vec2(.05,.2),d2=(fract(c2)-.5-(vec2(hash(i2+4.7),hash(i2+1.9))-.5)*vec2(.6,.10))*vec2(.05,.45);
      s+=step(1.-l*.5*town,hash(i1+2.2))*exp(-dot(d1,d1)/(r*r))*pow(hash(i1+6.4),2.)*1.8;s+=step(1.-l*.75*town,hash(i2+7.6))*exp(-dot(d2,d2)/(r*r))*(.3+1.2*pow(hash(i2+1.1),2.));
      float far_=smoothstep(.02,.10,px);g=mix(g,mix(s*1.9,l*.15,far_),low);}
    c+=vec3(.70,.80,.88)*(g*.55+k2*.42*l*(1.-low)+pow(l,1.6)*.085);
    float r=length(w.xz);c=mix(c,vec3(.022,.040,.058),low*.75*(1.-exp(-length(cameraPosition-w)/38.)));c=mix(c,vec3(.010,.022,.036),smoothstep(112.,165.,r))*dim;gl_FragColor=vec4(c,1.);}` });
  const mesh = new THREE.Mesh(geom, m); return { mesh, at, mat: m };
}
const lineOf = (pts, color, o) => new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color, transparent: true, opacity: o, depthWrite: false }));
// Runway edge and approach lights: points that stay sharp at any distance
function runwayLights() {
  const P = []; for (const [a, b, c, d] of RUNWAYS) { const [x, z] = geo(a, b), [X, Z] = geo(c, d), L = Math.hypot(X - x, Z - z), ux = (X - x) / L, uz = (Z - z) / L; for (let k = 0; k <= L; k += .06) for (const q of [-.045, .045]) P.push(x + ux * k - uz * q, .16, z + uz * k + ux * q); for (let k = .06; k < .9; k += .06) for (const [ox, oz, s] of [[x, z, -1], [X, Z, 1]]) P.push(ox + ux * k * s, .16, oz + uz * k * s); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  const m = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { px: { value: 1 } }, vertexShader: 'uniform float px;varying float k;void main(){vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=clamp(16./-p.z,1.6,7.)*px;k=clamp(9./-p.z,.07,1.);}', fragmentShader: 'varying float k;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vec3(.92,.96,1.)*pow(max(1.-d,0.),1.6)*k*1.5,1.);}' })); m.frustumCulled = false; return m;
}
export function furniture() {
  const g = new THREE.Group(), circles = []; for (const nm of [20, 40, 60]) { const r = nm * 1.852, P = [...Array(181)].map((_, i) => new THREE.Vector3(Math.cos(i / 90 * Math.PI) * r, .15, Math.sin(i / 90 * Math.PI) * r)); const l = lineOf(P, 0x8fb0c8, .14); circles.push(l); g.add(l); }
  const quad = (a, b, w, c, o) => { const d = new THREE.Vector3().subVectors(b, a), n = new THREE.Vector3(-d.z, 0, d.x).normalize().multiplyScalar(w / 2), v = [a.clone().add(n), a.clone().sub(n), b.clone().add(n), b.clone().sub(n)], ge = new THREE.BufferGeometry(); ge.setAttribute('position', new THREE.BufferAttribute(new Float32Array(v.flatMap(q => [q.x, q.y, q.z])), 3)); ge.setIndex([0, 1, 2, 2, 1, 3]); return new THREE.Mesh(ge, new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: o, side: THREE.DoubleSide, depthWrite: false })); };
  for (const [a, b, c, d] of RUNWAYS) { const [x, z] = geo(a, b), [X, Z] = geo(c, d), y = .14; g.add(quad(new THREE.Vector3(x, y, z), new THREE.Vector3(X, y, Z), .07, 0xc9dbe8, .55)); }
  const lights = runwayLights(); g.add(lights); return { g, lights, circles };
}
// A low band of blue on the horizon that lifts a little towards the east at dawn, and a few stars
export function sky() {
  const m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms: { dawn: { value: 0 } }, vertexShader: 'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',
    fragmentShader: `varying vec3 d;uniform float dawn;float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
    void main(){vec3 n=normalize(d);float up=max(n.y,0.),e=exp(-up*9.)*smoothstep(-.34,.0,n.y),east=pow(max(dot(normalize(n.xz),vec2(1.,0.)),0.),2.);
    vec3 c=vec3(.030,.062,.098)*e+vec3(.10,.17,.23)*exp(-up*7.)*smoothstep(-.30,.0,n.y)*dawn*(.25+.75*east);
    vec2 q=vec2(atan(n.z,n.x)*60.,n.y*90.);float s=step(.985,hash(floor(q)))*smoothstep(.22,.0,length(fract(q)-.5));c+=vec3(.7,.8,.9)*s*.35*smoothstep(.06,.3,n.y)*(1.-dawn*.7);gl_FragColor=vec4(c,1.);}` });
  const o = new THREE.Mesh(new THREE.SphereGeometry(10, 32, 24), m); o.frustumCulled = false; o.renderOrder = -10; o.matrixAutoUpdate = false; return { o, dawn: m.uniforms.dawn };
}
// Rings that open around an aircraft when its GPS goes poor (red) or comes back (white). They mark the aircraft, nothing else.
export class Rings {
  constructor(scene) { this.L = [...Array(6)].map(() => { const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, uniforms: { k: { value: 0 }, c: { value: RED } }, vertexShader: 'varying vec2 u;void main(){u=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u;uniform float k;uniform vec3 c;void main(){float r=length(u),w=fwidth(r)*1.3;float a=(1.-smoothstep(w,w*2.,abs(r-.94)))*.95+smoothstep(.3,.94,r)*step(r,.94)*.18;gl_FragColor=vec4(c*a*k,1.);}' })); m.visible = false; scene.add(m); return { m, t: 9 }; }); }
  add(x, y, z, bad, size) { const r = this.L.reduce((a, b) => a.t > b.t ? a : b); if (r.t < .5) return; r.t = 0; r.size = size * (bad ? 1 : .6); r.m.position.set(x, y, z); r.m.material.uniforms.c.value = bad ? RED : ICE; }
  tick(dt, cam) { for (const r of this.L) { r.t += dt; const k = r.t / 1.3; r.m.visible = k < 1; if (k < 1) { r.m.quaternion.copy(cam.quaternion); r.m.scale.setScalar(r.size * (.12 + .88 * (1 - (1 - k) ** 3))); r.m.material.uniforms.k.value = (1 - k) ** 1.5; } } }
}
// Drag to turn, wheel or pinch to zoom, two fingers or right button to move. Drifts slowly until touched.
export class Rig {
  constructor(cam, el) {
    this.cam = cam; this.el = el; this.c = new THREE.Vector3(2, 4, 4); this.a = .35; this.e = .42; this.d = 105; this.to = { c: this.c.clone(), a: this.a, e: this.e, d: this.d }; this.drift = true; this.on = true; const P = new Map(); let pinch = 0, mid = null, moved = 0; this.tap = null;
    el.addEventListener('pointerdown', e => { P.set(e.pointerId, [e.clientX, e.clientY]); el.setPointerCapture(e.pointerId); moved = 0; if (P.size == 2) { const [a, b] = [...P.values()]; pinch = Math.hypot(a[0] - b[0], a[1] - b[1]); mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; } });
    el.addEventListener('pointermove', e => { const q = P.get(e.pointerId); if (!q) return; const dx = e.clientX - q[0], dy = e.clientY - q[1]; moved += Math.abs(dx) + Math.abs(dy); P.set(e.pointerId, [e.clientX, e.clientY]); if (!this.on || moved < 5) return; this.drift = false; const T = this.to;
      if (P.size == 1 && !(e.buttons & 2)) { T.a -= dx * .005; T.e = Math.min(1.5, Math.max(.07, T.e + dy * .004)); } else if (P.size == 1) this.pan(dx, dy); else { const [a, b] = [...P.values()], n = Math.hypot(a[0] - b[0], a[1] - b[1]), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; T.d = this.lim(T.d * pinch / n); this.pan(m[0] - mid[0], m[1] - mid[1]); pinch = n; mid = m; } });
    const up = e => { if (P.has(e.pointerId) && moved < 6 && P.size == 1 && e.type == 'pointerup') this.tap?.(e); P.delete(e.pointerId); }; el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); el.addEventListener('contextmenu', e => e.preventDefault()); el.addEventListener('wheel', e => { e.preventDefault(); if (!this.on) return; this.drift = false; this.to.d = this.lim(this.to.d * Math.exp(e.deltaY * .0011)); }, { passive: false });
  }
  lim(d) { return Math.min(260, Math.max(9, d)); }
  pan(dx, dy) { const T = this.to, k = T.d * .0011, s = Math.sin(T.a), c = Math.cos(T.a); T.c.x -= (dx * c + dy * s) * k; T.c.z -= (-dx * s + dy * c) * k; T.c.x = Math.max(-110, Math.min(110, T.c.x)); T.c.z = Math.max(-110, Math.min(110, T.c.z)); }
  snap() { this.a = this.to.a; this.e = this.to.e; this.d = this.to.d; this.c.copy(this.to.c); }
  go(o) { Object.assign(this.to, o, o.c ? { c: new THREE.Vector3(...o.c) } : {}); }
  tick(dt) { const T = this.to, k = 1 - Math.exp(-dt * 4.5); if (this.drift) T.a += dt * .018; this.a += (T.a - this.a) * k; this.e += (T.e - this.e) * k; this.d += (T.d - this.d) * k; this.c.lerp(T.c, k); if (!this.on) return; const ce = Math.cos(this.e); this.cam.up.set(0, 1, 0); this.cam.position.set(this.c.x + Math.sin(this.a) * ce * this.d * -1, this.c.y + Math.sin(this.e) * this.d, this.c.z + Math.cos(this.a) * ce * this.d * -1); this.cam.lookAt(this.c); }
}
