// Northern Sipora from real terrain, at first light. Sky, sea and land share one sky function, so haze always matches.
import * as T from 'three';
export const PX = 24459.8486 / 1024, SUN = new T.Vector3(.93, .15, -.34).normalize();
export const at = (px, py) => new T.Vector3((px - 512) * PX, 0, (py - 512) * PX);
const SKY = `
uniform vec3 sun; uniform float time;
float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*vn(p);p=mat2(1.62,1.22,-1.22,1.62)*p+17.1;a*=.5;}return s;}
vec3 sky(vec3 d){float y=max(d.y,0.);float s=max(dot(normalize(vec3(d.x,0.,d.z)+1e-4),normalize(vec3(sun.x,0.,sun.z))),0.);
 vec3 hor=mix(vec3(.40,.50,.56),vec3(1.05,.55,.28),pow(s,1.8)*.95+.04);vec3 mid=mix(vec3(.20,.38,.47),vec3(.74,.50,.44),pow(s,2.6)*.8);vec3 top=vec3(.035,.135,.22);
 vec3 c=mix(hor,mid,smoothstep(0.,.20,y));c=mix(c,top,smoothstep(.12,.66,y));float m=max(dot(d,sun),0.);c+=vec3(1.,.62,.32)*(pow(m,14.)*.32+pow(m,260.)*.5);return c;}
vec3 haze(vec3 c,vec3 d,float r){float k=smoothstep(.25,.75,-d.y);float f=(1.-exp(-pow(r/7600.,1.25)))*(1.-.75*k);return mix(c,mix(sky(normalize(vec3(d.x,max(d.y,0.)*.4+.012,d.z))),vec3(.30,.46,.52),k),f);}`;
const U = { sun: { value: SUN }, time: { value: 0 } };
const HEAD = `varying vec3 vW;`;
function skyDome() {
  const m = new T.Mesh(new T.SphereGeometry(30000, 48, 24), new T.ShaderMaterial({ uniforms: U, side: T.BackSide, depthWrite: false, fog: false,
    vertexShader: HEAD + `void main(){vW=(modelMatrix*vec4(position,1.)).xyz-cameraPosition;gl_Position=projectionMatrix*viewMatrix*vec4(vW+cameraPosition,1.);}`,
    fragmentShader: HEAD + SKY + `void main(){vec3 d=normalize(vW);vec3 c=sky(d);if(d.y>.015){vec2 p=d.xz/(d.y+.11);float n=fbm(p*1.15+vec2(time*.004,0.)+fbm(p*.55)*1.3);float k=smoothstep(.44,.74,n)*smoothstep(.015,.13,d.y)*(1.-smoothstep(.65,1.,d.y)*.5);float n2=fbm((p+normalize(sun.xz)*.22)*1.15+vec2(time*.004,0.)+fbm(p*.55)*1.3);float lit=clamp((n-n2)*3.2+.45,0.,1.);float s=max(dot(d,sun),0.);
      vec3 cc=mix(vec3(.16,.23,.30),vec3(1.1,.62,.40),lit*(.25+.75*pow(s,1.2)));c=mix(c,cc,k*.82);}
      gl_FragColor=vec4(c+pow(max(dot(d,sun),0.),4200.)*vec3(3.,2.3,1.5),1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` }));
  m.renderOrder = -10; m.frustumCulled = false; m.onBeforeRender = (r, s, c) => { m.position.copy(c.position); m.updateMatrixWorld(); }; return m;
}
function sea(tex) {
  return new T.Mesh(new T.PlaneGeometry(64000, 64000).rotateX(-Math.PI / 2), new T.ShaderMaterial({ uniforms: { ...U, map: { value: tex } },
    vertexShader: HEAD + `void main(){vW=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`,
    fragmentShader: HEAD + SKY + `uniform sampler2D map;
    float w(vec2 p){return vn(p+vec2(time*.55,time*.2))*.6+vn(p*2.3-vec2(time*.5,time*.8))*.28+vn(p*5.1+time*1.1)*.12;}
    void main(){vec3 v=vW-cameraPosition;float r=length(v);vec3 d=v/r;vec2 uv=vec2(vW.x,-vW.z)/${(PX * 1024).toFixed(2)}+.5;float g=0.;if(uv.x>0.&&uv.x<1.&&uv.y>0.&&uv.y<1.)g=texture2D(map,uv).g;
     float q=r*.0022;vec2 p=vW.xz*.21;float e=.22+q;float a=w(p),b=w(p+vec2(e,0.)),c=w(p+vec2(0.,e));float sw=fbm(vW.xz*.004+time*.02);float k=.30*exp(-r/1500.)+.045;
     vec3 n=normalize(vec3((a-b)/e*k,1.,(a-c)/e*k));vec3 R=reflect(d,n);R.y=abs(R.y);float f=.02+.98*pow(1.-max(dot(-d,n),0.),5.);
     float sh=smoothstep(.12,.98,g+(fbm(vW.xz*.0045)-.5)*.34);vec3 deep=vec3(.010,.105,.135)*(0.85+sw*.4),mid=vec3(.02,.27,.29),lag=vec3(.20,.60,.52);vec3 W=mix(deep,mid,smoothstep(0.,.5,sh));W=mix(W,lag,smoothstep(.45,1.,sh));W*=.74+.42*fbm(vW.xz*.011);
     vec3 col=mix(W,sky(normalize(R)),clamp(f,0.,1.)*.85);float gl=pow(max(dot(normalize(R),sun),0.),260.);col+=vec3(1.,.72,.45)*gl*2.2;
     float fo=smoothstep(.972,.998,g+(fbm(vW.xz*.035+time*.05)-.5)*.06);col=mix(col,vec3(.93,.92,.87),fo*.8);
     float wc=smoothstep(.80,.92,vn(vW.xz*.03+time*.06)*.6+vn(vW.xz*.14-time*.1)*.45)*exp(-r/1800.);col=mix(col,vec3(.9),wc*.10);
     gl_FragColor=vec4(haze(col,d,r),1.);
     #include <tonemapping_fragment>
     #include <colorspace_fragment>
    }` }));
}
export async function buildWorld(scene, small) {
  const img = await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = 'data/mentawai.png'; });
  const cv = document.createElement('canvas'); cv.width = cv.height = 1024; const cx = cv.getContext('2d', { willReadFrequently: true }); cx.drawImage(img, 0, 0); const px = cx.getImageData(0, 0, 1024, 1024).data;
  const tex = new T.CanvasTexture(cv); tex.colorSpace = T.NoColorSpace; tex.anisotropy = 4;
  const hAt = (x, z) => { const u = x / PX + 512 - .5, v = z / PX + 512 - .5, i = Math.max(0, Math.min(1022, Math.floor(u))), j = Math.max(0, Math.min(1022, Math.floor(v))), a = Math.max(0, Math.min(1, u - i)), b = Math.max(0, Math.min(1, v - j)), g = (i, j) => px[(j * 1024 + i) * 4]; return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b; };
  scene.add(skyDome(), sea(tex));
  const N = small ? 380 : 620, geo = new T.PlaneGeometry(PX * 1024, PX * 1024, N, N).rotateX(-Math.PI / 2), P = geo.attributes.position;
  for (let i = 0; i < P.count; i++) { const h = hAt(P.getX(i), P.getZ(i)); P.setY(i, h < .35 ? -30 : h); } geo.computeVertexNormals();
  scene.add(new T.Mesh(geo, new T.ShaderMaterial({ uniforms: { ...U, map: { value: tex } }, vertexShader: HEAD + `varying vec3 vN;void main(){vN=normal;vW=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`,
    fragmentShader: HEAD + SKY + `varying vec3 vN;uniform sampler2D map;void main(){vec3 v=vW-cameraPosition;float r=length(v);vec3 d=v/r;float n=fbm(vW.xz*.009),m=vn(vW.xz*.085)*.6+vn(vW.xz*.21)*.4;vec3 N=normalize(vN+vec3(m-.5,0.,vn(vW.zx*.09)-.5)*.75*exp(-r/6000.));
     vec3 c=mix(vec3(.030,.080,.050),vec3(.085,.150,.062),n);c*=.62+m*.75;c=mix(c,vec3(.62,.53,.40),smoothstep(3.3,1.6,vW.y+(m-.5)*1.2));
     float l=max(dot(N,sun),0.);vec3 a=mix(vec3(.30,.40,.44),vec3(.55,.66,.74),N.y*.5+.5);c=c*(a*1.05+vec3(1.,.66,.42)*l*3.1);
     gl_FragColor=vec4(haze(c,d,r),1.);
     #include <tonemapping_fragment>
     #include <colorspace_fragment>
    }` })));
  // forest, palms, houses
  let s = 9; const R = () => (s = (s * 16807) % 2147483647) / 2147483647, M = new T.Matrix4(), Q = new T.Quaternion(), E = new T.Euler(), V = new T.Vector3(), C = new T.Color();
  const near = [[470, 405], [625, 395], [430, 150], [235, 560], [690, 440], [580, 500]], hz = m => { m.onBeforeCompile = o => { Object.assign(o.uniforms, U); o.vertexShader = o.vertexShader.replace('#include <common>', '#include <common>\n' + HEAD).replace('#include <project_vertex>', '#include <project_vertex>\nvec4 wp=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nwp=instanceMatrix*wp;\n#endif\nvW=(modelMatrix*wp).xyz;'); o.fragmentShader = o.fragmentShader.replace('#include <common>', '#include <common>\n' + HEAD + SKY).replace('#include <tonemapping_fragment>', 'vec3 hv=vW-cameraPosition;gl_FragColor.rgb=haze(gl_FragColor.rgb,normalize(hv),length(hv));\n#include <tonemapping_fragment>'); }; return m; };
  const put = (geo, mat, n, ok, size, col) => { const I = new T.InstancedMesh(geo, mat, n); let k = 0; for (let t = 0; t < n * 40 && k < n; t++) { const c = near[t % near.length], a = R() * 6.283, d = Math.sqrt(R()) * 118, x = (c[0] + Math.cos(a) * d - 512) * PX, z = (c[1] + Math.sin(a) * d - 512) * PX, h = hAt(x, z); if (!ok(h, x, z)) continue; const q = size(); E.set(0, R() * 6.283, 0); Q.setFromEuler(E); M.compose(V.set(x, h, z), Q, q); I.setMatrixAt(k, M); I.setColorAt(k, col(C)); k++; } I.count = k; I.frustumCulled = false; scene.add(I); };
  const blob = new T.IcosahedronGeometry(1, 1), bp = blob.attributes.position; for (let i = 0; i < bp.count; i++) { const f = .82 + .3 * Math.abs(Math.sin(bp.getX(i) * 7 + bp.getY(i) * 5 + bp.getZ(i) * 9)); bp.setXYZ(i, bp.getX(i) * f, bp.getY(i) * f * .8 + .35, bp.getZ(i) * f); } blob.computeVertexNormals();
  put(blob, hz(new T.MeshLambertMaterial({ flatShading: true })), small ? 11000 : 36000, h => h > 3.2, () => { const a = 7 + R() * 9; return new T.Vector3(a, a * (.7 + R() * .6), a); }, c => c.setHSL(.27 + R() * .09, .42, .10 + R() * .10));
  const palm = palmGeo(); put(palm, hz(new T.MeshLambertMaterial({ vertexColors: true, side: T.DoubleSide })), small ? 900 : 3000, h => h > 1 && h < 3.4, () => { const a = .8 + R() * .6; return new T.Vector3(a, a, a); }, c => c.setScalar(.8 + R() * .4));
  const house = houseGeo(), hc = ['#b9573f', '#7f8f94', '#c8b89a', '#4f7f86', '#a4703f']; near.splice(0, 9, [572, 492], [610, 503], [590, 512]); put(house, hz(new T.MeshLambertMaterial({ vertexColors: true })), 130, (h, x, z) => h > 1.8 && h < 9 && Math.hypot(x / PX + 512 - 590, z / PX + 512 - 503) < 36, () => { const a = .8 + R() * .6; return new T.Vector3(a, a, a * (1 + R() * .5)); }, c => c.set(hc[Math.floor(R() * 5)]).lerp(new T.Color('#fff'), .25));
  return { hAt, haze: hz, tick: t => { U.time.value = t; } };
}
function merge(list) { const p = [], c = [], n = []; for (const [g, col] of list) { const q = g.index ? g.toNonIndexed() : g, a = q.attributes.position; if (!q.attributes.normal) q.computeVertexNormals(); const k = new T.Color(col); for (let i = 0; i < a.count; i++) { p.push(a.getX(i), a.getY(i), a.getZ(i)); n.push(q.attributes.normal.getX(i), q.attributes.normal.getY(i), q.attributes.normal.getZ(i)); c.push(k.r, k.g, k.b); } } const o = new T.BufferGeometry(); o.setAttribute('position', new T.Float32BufferAttribute(p, 3)); o.setAttribute('normal', new T.Float32BufferAttribute(n, 3)); o.setAttribute('color', new T.Float32BufferAttribute(c, 3)); return o; }
function palmGeo() { const L = [], t = new T.CylinderGeometry(.16, .3, 11, 5, 4); const p = t.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i) + 5.5; p.setXYZ(i, p.getX(i) + y * y * .014, y, p.getZ(i)); } t.computeVertexNormals(); L.push([t, '#6b5a48']);
  for (let k = 0; k < 9; k++) { const a = k / 9 * 6.283, v = []; for (let j = 0; j < 4; j++) { const f = u => { const r = u * 4.6, y = 11 + Math.sin(u * 2.5) * 1.5 - u * u * 3; return [1.7 + Math.cos(a) * r, y, Math.sin(a) * r]; }, w = u => Math.sin(Math.min(1, u * 1.1 + .1) * 3.0) * .62 + .05, A = f(j / 4), B = f((j + 1) / 4), sx = -Math.sin(a), sz = Math.cos(a), wa = w(j / 4), wb = w((j + 1) / 4); const q = [[A[0] + sx * wa, A[1], A[2] + sz * wa], [A[0] - sx * wa, A[1], A[2] - sz * wa], [B[0] + sx * wb, B[1], B[2] + sz * wb], [B[0] - sx * wb, B[1], B[2] - sz * wb]]; v.push(...q[0], ...q[1], ...q[2], ...q[1], ...q[3], ...q[2]); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(v, 3)); g.computeVertexNormals(); L.push([g, '#4d7a3c']); } return merge(L); }
function houseGeo() { const b = new T.BoxGeometry(8, 3.2, 6).translate(0, 1.9, 0), r = new T.BufferGeometry(), w = 4.7, d = 3.7, e = 3.3, t = 5.6; const q = [[-w, e, d], [w, e, d], [w, t, 0], [-w, t, 0], [-w, e, -d], [w, e, -d]]; const f = [0, 1, 2, 0, 2, 3, 5, 4, 3, 5, 3, 2, 4, 0, 3, 1, 5, 2]; r.setAttribute('position', new T.Float32BufferAttribute(f.flatMap(i => q[i]), 3)); r.computeVertexNormals(); return merge([[b, '#efe6d4'], [r, '#ffffff']]); }
