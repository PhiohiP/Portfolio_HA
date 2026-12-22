// The stage: Ngurah Rai and southern Bali, drawn from open map shapes. Metres; x east, z south, y up.
import * as THREE from 'three';
export { THREE };
const FRAME = [-5600, -6300, 12900, 14100], NEAR = [-1900, -1500, 4000, 2700], LAT = -8.7482 * Math.PI / 180, DEC = -23.44 * Math.PI / 180;
const C = v => new THREE.Color(v), img = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
export const smooth = (a, b, v) => { v = Math.max(0, Math.min(1, (v - a) / (b - a))); return v * v * (3 - 2 * v); };

/* ---- paint the map into two pictures: all of the south, and the airport up close ---- */
function paint(M, [x0, z0, w, h], W, close) {
  const c = document.createElement('canvas'), k = W / w; c.width = W; c.height = Math.round(h * k); const g = c.getContext('2d', { willReadFrequently: false }); g.setTransform(k, 0, 0, k, -x0 * k, -z0 * k); g.lineJoin = g.lineCap = 'round';
  const ring = (r, o = 0) => { g.moveTo(r[o], r[o + 1]); for (let i = o + 2; i < r.length; i += 2) g.lineTo(r[i], r[i + 1]); }, poly = (P, f) => { g.fillStyle = f; for (const p of P) { g.beginPath(); for (const r of p) { ring(r); g.closePath(); } g.fill('evenodd'); } };
  poly(M.land, '#dfe6e4'); poly(M.wet, '#b5cbbb');
  for (const [cls, wide, col] of [[0, close ? 6 : 9, '#eef2f1'], [1, 13, '#f6f8f8'], [2, 22, '#ffffff']]) { g.strokeStyle = col; g.lineWidth = wide; for (const r of M.road) if (r[0] == cls) { g.beginPath(); ring(r, 1); g.stroke(); } }
  // airfield: grass, concrete, taxiways, runway
  g.fillStyle = '#c9d8cd'; g.beginPath(); g.moveTo(-1560, -190); g.lineTo(-960, -205); g.lineTo(-960, -520); g.lineTo(-640, -520); g.lineTo(-640, -300); g.lineTo(1240, -330); g.lineTo(1240, -300); g.lineTo(1520, -140); g.lineTo(1520, 120); g.lineTo(700, 150); g.lineTo(700, 330); g.lineTo(-160, 345); g.lineTo(-160, 190); g.lineTo(-1560, 215); g.closePath(); g.globalCompositeOperation = 'source-atop'; g.fill(); g.globalCompositeOperation = 'source-over';
  poly(M.apron, '#c3ccce'); g.strokeStyle = '#b3bec1'; g.lineWidth = 34; for (const t of M.taxi) { g.beginPath(); ring(t); g.stroke(); }
  const [r] = M.runway; g.lineCap = 'butt'; g.strokeStyle = '#98a5a9'; g.lineWidth = 62; g.beginPath(); ring(r); g.stroke(); g.strokeStyle = '#55646a'; g.lineWidth = 45; g.beginPath(); ring(r); g.stroke();
  if (close) {
    g.strokeStyle = '#e8b93c'; g.lineWidth = .9; for (const t of M.taxi) { g.beginPath(); ring(t); g.stroke(); } g.strokeStyle = '#fff'; g.lineWidth = 1.1; g.setLineDash([30, 22]); g.beginPath(); ring(r); g.stroke(); g.setLineDash([]);
    for (const s of [-1, 1]) for (const [px, pz, d] of [[1424, -33, -1], [-1465, 82, 1]]) for (let q = 0; q < 4; q++) { const z = (4 + q * 5) * s, a = Math.atan2(-115, 2889); g.save(); g.translate(px + d * 12, pz); g.rotate(-a); g.fillStyle = '#fff'; g.fillRect(d > 0 ? 0 : -45, z - 1.5, 45, 3); g.restore(); }
  }
  return c;
}
function shore(M, N) { // how near the coast is, as a soft picture made by shrinking and growing
  const c = paint({ ...M, wet: [], road: [], apron: [], taxi: [], runway: [[0, 0, 0, 0]] }, FRAME, N, false), s = document.createElement('canvas'); s.width = s.height = N; const g = s.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, N, N); let a = .42; g.imageSmoothingQuality = 'high';
  for (const n of [N, N >> 2, N >> 3, N >> 4, N >> 5]) { const t = document.createElement('canvas'); t.width = t.height = n; const q = t.getContext('2d'); q.imageSmoothingQuality = 'high'; q.drawImage(c, 0, 0, n, n); g.globalAlpha = n == N ? 1 : a; g.drawImage(t, 0, 0, N, N); } return s;
}

/* ---- buildings as one mesh, a little darker at the foot like a paper model ---- */
function blocks(L) {
  let n = 0; const T = L.map(b => { const P = []; for (let i = 1; i < b.length; i += 2) P.push(new THREE.Vector2(b[i], b[i + 1])); const cw = THREE.ShapeUtils.area(P) > 0; if (!cw) P.reverse(); const t = P.length > 4 ? THREE.ShapeUtils.triangulateShape(P, []) : P.length == 4 ? [[0, 1, 2], [0, 2, 3]] : [[0, 1, 2]]; n += P.length * 6 + t.length * 3; return [b[0] / 2, P, t]; });
  const p = new Float32Array(n * 3), q = new Int8Array(n * 4), c = new Uint8Array(n * 4); let o = 0; const put = (x, y, z, nx, ny, nz, v, r) => { p.set([x, y, z], o * 3); q.set([nx * 127, ny * 127, nz * 127, 0], o * 4); c.set([v, v, v, r], o * 4); o++; };
  for (const [h, P, t] of T) { const tone = 236 + ((P[0].x * 7 + P[0].y * 13) % 17 + 17) % 17, k = ((P[0].x * 31 + P[0].y * 17) % 200 + 200) % 200; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length], l = Math.hypot(b.x - a.x, b.y - a.y) || 1, nx = (b.y - a.y) / l, nz = -(b.x - a.x) / l, lo = tone * .74; put(a.x, 0, a.y, nx, 0, nz, lo, k); put(b.x, h, b.y, nx, 0, nz, tone, k); put(b.x, 0, b.y, nx, 0, nz, lo, k); put(a.x, 0, a.y, nx, 0, nz, lo, k); put(a.x, h, a.y, nx, 0, nz, tone, k); put(b.x, h, b.y, nx, 0, nz, tone, k); } for (const [i, j, m] of t) for (const e of [i, m, j]) put(P[e].x, h, P[e].y, 0, 1, 0, 255, 0); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(q, 4, true)); g.setAttribute('color', new THREE.BufferAttribute(c, 4, true)); return g;
}

export async function world(small) {
  const [M, hz, him] = await Promise.all([fetch('map.json').then(r => r.json()), fetch('horizon.json').then(r => r.json()), img('height.png')]), g = new THREE.Group(), U = { t: { value: 0 }, night: { value: 0 }, haze: { value: C('#fff') }, sun: { value: new THREE.Vector3(0, 1, 0) }, far: { value: 7000 } };
  const tex = (c, srgb = true) => { const t = new THREE.CanvasTexture(c); t.flipY = false; t.anisotropy = small ? 4 : 12; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.premultiplyAlpha = false; return t; };
  U.A = { value: tex(paint(M, FRAME, small ? 2048 : 4096, false)) }; U.B = { value: tex(paint(M, NEAR, small ? 3072 : 5120, true)) }; U.S = { value: tex(shore(M, 512), false) };
  const hc = document.createElement('canvas'), W = hc.width = him.width, H = hc.height = him.height, hg = hc.getContext('2d'); hg.drawImage(him, 0, 0); const D = hg.getImageData(0, 0, W, H).data, geo = new THREE.PlaneGeometry(FRAME[2], FRAME[3], W - 1, H - 1); geo.rotateX(-Math.PI / 2); geo.translate(FRAME[0] + FRAME[2] / 2, 0, FRAME[1] + FRAME[3] / 2); const P = geo.attributes.position; for (let i = 0; i < P.count; i++) P.setY(i, D[i * 4]); geo.computeVertexNormals();
  const FOG = `float fd=length(vW-cameraPosition),fk=1.-exp(-pow(fd/far,1.7));gl_FragColor.rgb=mix(gl_FragColor.rgb,haze,fk);`, HEAD = 'varying vec3 vW;uniform vec3 haze,sun;uniform float far,night,t;', VW = ['#include <common>', '#include <common>\nvarying vec3 vW;'], VP = ['#include <begin_vertex>', '#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz;'];
  const HASH = 'float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}';
  const gm = new THREE.MeshLambertMaterial(); gm.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace(...VW).replace(...VP);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + HEAD + HASH + 'uniform sampler2D A,B,S;float sea;').replace('#include <map_fragment>', `vec2 ua=(vW.xz-vec2(${FRAME[0]}.,${FRAME[1]}.))/vec2(${FRAME[2]}.,${FRAME[3]}.),ub=(vW.xz-vec2(${NEAR[0]}.,${NEAR[1]}.))/vec2(${NEAR[2]}.,${NEAR[3]}.);
      vec4 m=texture2D(A,ua),n=texture2D(B,ub);vec2 e=min(ub,1.-ub);float in_=smoothstep(0.,.02,min(e.x,e.y));m=mix(m,n,in_);sea=1.-smoothstep(.35,.65,m.a);vec3 land=m.rgb;
      float sh=texture2D(S,ua).r;vec3 deep=vec3(.012,.135,.20),mid=vec3(.03,.30,.36),low=vec3(.20,.62,.62);vec3 w=mix(deep,mid,smoothstep(.0,.35,sh));w=mix(w,low,smoothstep(.35,.95,sh)*.8);
      float swell=vn(vW.xz*vec2(.012,.004)+vec2(t*.12,0.))+.5*vn(vW.xz*vec2(.035,.012)+vec2(t*.2,t*.03));w*=.88+.16*swell;
      float line=sin((sh*34.)+t*.55+vn(vW.xz*.008)*5.);float foam=smoothstep(.86,.99,line)*smoothstep(.50,.80,sh)*vn(vW.xz*.03+t*.05);w=mix(w,vec3(.93,.98,.98),foam*.75);
      diffuseColor.rgb=mix(land,w,sea);`).replace('#include <opaque_fragment>', `#include <opaque_fragment>
      if(sea>.01){vec3 v=normalize(cameraPosition-vW);vec2 r=vec2(vn(vW.xz*.05+t*.3)-.5,vn(vW.xz*.05-t*.27+9.)-.5)+.6*vec2(vn(vW.xz*.17-t*.5)-.5,vn(vW.xz*.17+t*.4+3.)-.5);vec3 nn=normalize(vec3(r.x*.35,1.,r.y*.35));float f=pow(1.-max(dot(nn,v),0.),4.);gl_FragColor.rgb=mix(gl_FragColor.rgb,haze*.96,f*sea*.62);float sp=pow(max(dot(reflect(-sun,nn),v),0.),180.);gl_FragColor.rgb+=vec3(1.,.93,.82)*sp*sea*.8*(1.-night);}
      // lamps along the streets after dark
      gl_FragColor.rgb+=vec3(1.,.72,.40)*night*(1.-sea)*smoothstep(.86,1.,min(m.r,min(m.g,m.b)))*.34;`).replace('#include <dithering_fragment>', '#include <dithering_fragment>\n' + FOG); };
  const ground = new THREE.Mesh(geo, gm); ground.receiveShadow = true; g.add(ground);
  { // the ocean beyond the modelled square
    const m = new THREE.Mesh(new THREE.RingGeometry(1, 60000, 48, 1).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ uniforms: { ...U, base: { value: C('#0a5a72') } }, vertexShader: 'varying vec3 vW;void main(){vW=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}', fragmentShader: HEAD + 'uniform vec3 base;void main(){gl_FragColor=vec4(mix(vec3(.012,.135,.20),vec3(.03,.05,.09),night),1.);' + FOG + '\n#include <colorspace_fragment>\n}' })); m.position.y = -6; g.add(m); }
  const bm = new THREE.MeshLambertMaterial({ vertexColors: true }); bm.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace(...VW).replace(...VP).replace('varying vec3 vW;', 'varying vec3 vW;varying float vK,vS;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvK=color.a;vS=1.-abs(normal.y);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + HEAD + 'varying float vK,vS;' + HASH).replace('#include <color_fragment>', 'diffuseColor.rgb*=vColor.rgb;').replace('#include <dithering_fragment>', `#include <dithering_fragment>
      vec2 q=vec2((vW.x+vW.z)*.22,vW.y*.30);vec2 id=floor(q),fr=abs(fract(q)-.5);float on=step(.62,hash(id+floor(vK*255.)))*step(fr.x,.30)*step(fr.y,.28);float fw=clamp(1.6-fwidth(q.x)*2.,0.,1.);gl_FragColor.rgb+=vec3(1.,.70,.36)*night*vS*mix(.10,on*.75,fw);` + FOG); };
  const near = M.b.filter(b => !small || Math.hypot(b[1], b[2]) < 2300), city = new THREE.Mesh(blocks(near), bm); city.castShadow = city.receiveShadow = true; g.add(city);

  /* the two terminals without a roof, so the people inside can be seen */
  const glass = new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: .20, side: THREE.DoubleSide, depthWrite: false }), edge = new THREE.LineBasicMaterial({ color: '#0f3a48', transparent: true, opacity: .55 }), floor = new THREE.MeshLambertMaterial({ color: '#ffffff', emissive: '#ffe9c9', emissiveIntensity: 0, side: THREE.DoubleSide });
  for (const [k, [r]] of Object.entries(M.term)) { const h = k.includes('Inter') ? 19 : 15, pts = []; for (let i = 0; i < r.length; i += 2) pts.push(new THREE.Vector2(r[i], r[i + 1])); const f = new THREE.ShapeGeometry(new THREE.Shape(pts)); f.rotateX(Math.PI / 2); const fl = new THREE.Mesh(f, floor); fl.position.y = 1.2; fl.receiveShadow = true; g.add(fl);
    const v = [], l = []; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; v.push(a.x, 1, a.y, b.x, 1, b.y, b.x, h, b.y, a.x, 1, a.y, b.x, h, b.y, a.x, h, a.y); l.push(a.x, h, a.y, b.x, h, b.y, a.x, 1.3, a.y, b.x, 1.3, b.y); } const wg = new THREE.BufferGeometry(); wg.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); const wm = new THREE.Mesh(wg, glass); wm.renderOrder = 5; g.add(wm); const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.Float32BufferAttribute(l, 3)); g.add(new THREE.LineSegments(lg, edge)); }

  /* light, sky and the real skyline */
  const sun = new THREE.DirectionalLight('#fff', 3), amb = new THREE.HemisphereLight('#fff', '#9fb4b8', 1.4); sun.castShadow = true; sun.shadow.mapSize.setScalar(small ? 2048 : 4096); sun.shadow.bias = -.0004; sun.shadow.normalBias = 2; const sc = sun.shadow.camera; sc.near = 100; sc.far = 9000; g.add(sun, sun.target, amb);
  const hd = new Float32Array(720 * 4); hz.forEach((b, k) => b.forEach((v, i) => { hd[i * 4 + k] = v; })); const HT = new THREE.DataTexture(hd, 720, 1, THREE.RGBAFormat, THREE.FloatType); HT.wrapS = THREE.RepeatWrapping; HT.needsUpdate = true; HT.minFilter = HT.magFilter = THREE.NearestFilter;
  const S = { top: { value: C('#fff') }, low: { value: C('#fff') }, hill: { value: C('#fff') }, glow: { value: C('#fff') }, H: { value: HT }, night: U.night, sun: U.sun };
  const dome = new THREE.Mesh(new THREE.SphereGeometry(10, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms: S, vertexShader: 'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',
    fragmentShader: `varying vec3 d;uniform vec3 top,low,hill,glow,sun;uniform float night;uniform sampler2D H;${HASH}
    vec3 hz(float a){float u=a/6.2831853*720.-.5;float i=floor(u),f=u-i;return mix(texture2D(H,vec2((i+.5)/720.,.5)).rgb,texture2D(H,vec2((i+1.5)/720.,.5)).rgb,f);}
    void main(){vec3 n=normalize(d);float e=degrees(asin(clamp(n.y,-1.,1.))),a=atan(n.x,-n.z);if(a<0.)a+=6.2831853;vec3 c=mix(low,top,pow(clamp(e/55.,0.,1.),.55));float s=max(dot(n,sun),0.);c+=glow*(pow(s,9.)*.38+pow(s,900.)*1.2);
    float st=step(.9965,hash(floor(vec2(a*220.,e*4.))))*night*smoothstep(3.,20.,e);c+=st*.55;
    vec3 h=hz(a);const float K=1.;float w=max(fwidth(e),.004);vec3 m=vec3(smoothstep(-w,w,h.r*K-e),smoothstep(-w,w,h.g*K-e),smoothstep(-w,w,h.b*K-e));if(e>-.25){c=mix(c,mix(low,hill,.34+.10*clamp(e/2.5,0.,1.)),m.b);c=mix(c,mix(low,hill,.48),m.g);c=mix(c,mix(low,hill,.40),m.r*smoothstep(-.25,.1,h.r));}else c=low;
    gl_FragColor=vec4(c,1.);\n#include <colorspace_fragment>\n}` })); dome.frustumCulled = false; dome.renderOrder = -10; g.add(dome);

  const K = [ // colours by the height of the sun in degrees: sky, horizon, hills, glow, sunlight, then the strength of sun and sky
    [-14, '#081423', '#14283a', '#0a1622', '#000000', '#223a55', .0, .42], [-6, '#16304c', '#46627c', '#142b3d', '#30405a', '#5a7390', .0, .85], [-1, '#4f7da3', '#e2bfae', '#3f6076', '#ff9a5c', '#ffb48a', .6, 1.3], [7, '#6fa9cf', '#ecdccf', '#6d93a6', '#ffcf9a', '#ffd9b0', 2.1, 1.3], [22, '#4f9ccd', '#d3e6ee', '#7fa9bb', '#ffffff', '#fff0da', 2.5, 1.15], [75, '#3f93c8', '#cbe2ec', '#7aa8bd', '#ffffff', '#fffaf2', 2.4, 1.15]].map(r => [r[0], ...r.slice(1, 6).map(C), r[6], r[7]]);
  const out = { g, U, M, sun, floor, edge, hour: -1, night: 0,
    light(h) { // h in local hours; solar noon on this date is near 12:20
      if (Math.abs(h - out.hour) < .02) return false; out.hour = h; const w = (h - 12.33) * Math.PI / 12, sa = Math.sin(LAT) * Math.sin(DEC) + Math.cos(LAT) * Math.cos(DEC) * Math.cos(w), al = Math.asin(sa) * 180 / Math.PI, east = -Math.cos(DEC) * Math.sin(w), north = Math.sin(DEC) * Math.cos(LAT) - Math.cos(DEC) * Math.sin(LAT) * Math.cos(w); U.sun.value.set(east, Math.max(sa, -.3), -north).normalize();
      let i = 1; while (i < K.length - 1 && K[i][0] < al) i++; const a = K[i - 1], b = K[i], k = Math.max(0, Math.min(1, (al - a[0]) / (b[0] - a[0]))), m = j => a[j].clone().lerp(b[j], k); S.top.value.copy(m(1)); S.low.value.copy(m(2)); S.hill.value.copy(m(3)); S.glow.value.copy(m(4)); sun.color.copy(m(5)); sun.intensity = a[6] + (b[6] - a[6]) * k; amb.intensity = a[7] + (b[7] - a[7]) * k; amb.color.copy(m(2)).lerp(C('#dfeaf0'), .72); amb.groundColor.copy(m(3)); U.haze.value.copy(m(2)); out.night = U.night.value = 1 - smooth(-5, 3, al); floor.emissiveIntensity = out.night * .62; edge.color.set(out.night > .5 ? '#ffd9a4' : '#0f3a48'); return true; },
    shade(c, d) { const s = Math.max(500, Math.min(2600, d * 1.05)); sc.left = -s; sc.right = s; sc.top = s; sc.bottom = -s; sc.updateProjectionMatrix(); const v = U.sun.value.clone(); v.y = Math.max(v.y, .16); v.normalize(); sun.target.position.copy(c); sun.position.copy(c).addScaledVector(v, 4000); sun.target.updateMatrixWorld(); } };
  return out;
}
