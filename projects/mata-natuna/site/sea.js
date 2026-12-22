// Sea-surface scan: what one radio pass, one radar pass and an AIS check look like. 1 unit = 10 m.
import * as THREE from 'three';
export const DUR = 30;
// type, name, x, z, heading, transmits radio, has tracker (AIS/VMS), length m
export const FLEET = [
  ['trawler', 'Trawler A', -4.4, 8.2, 0.25, 1, 0, 24],
  ['trawler', 'Trawler B', -1.0, 10.4, 0.2, 1, 0, 24],
  ['trawler', 'Trawler C', 4.9, 4.2, 2.75, 0, 0, 24],
  ['local', 'Local boat A', 0.4, 1.2, -0.5, 1, 1, 15],
  ['local', 'Local boat B', -7.2, -3.5, 0.9, 1, 1, 15],
  ['local', 'Local boat C', 4.3, 10.6, -0.35, 1, 0, 15],
  ['cargo', 'Cargo ship', 1.5, -27, 0.06, 1, 1, 130],
].map(([k, n, x, z, h, loud, ais, len]) => ({ k, n, x, z, h, loud, ais, len }));
const W = [
  [0.8, 0.6, 0.55, 0.05, 0.9],
  [-0.5, 0.87, 0.9, 0.03, 1.2],
  [0.98, -0.2, 1.6, 0.016, 1.7],
  [0.2, -0.98, 2.7, 0.009, 2.3],
];
const wave = (x, z, t) => W.reduce((s, [a, b, k, h, w]) => s + h * Math.sin((a * x + b * z) * k + w * t), 0);
export function makeSea(cv, mod, env, still) {
  const sc = new THREE.Scene(),
    cam = new THREE.PerspectiveCamera(34, 1, 0.1, 900);
  sc.environment = env;
  sc.environmentIntensity = 0.35;
  const HZ = new THREE.Color('#2c3c46');
  sc.fog = new THREE.Fog(HZ, 45, 210);
  const key = new THREE.DirectionalLight('#ffd9b0', 2.1);
  key.position.set(-30, 16, 18);
  sc.add(key, new THREE.HemisphereLight('#7d9aad', '#0b1a20', 1.15));
  sc.add(
    new THREE.Mesh(
      new THREE.SphereGeometry(600, 32, 20),
      new THREE.ShaderMaterial({
        side: THREE.BackSide,
        depthWrite: false,
        fog: false,
        vertexShader:
          'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
        fragmentShader: `varying vec3 p;float h(vec3 a){return fract(sin(dot(floor(a*260.),vec3(12.9,78.2,37.7)))*43758.5);}
 void main(){float y=max(p.y,0.);vec3 c=mix(vec3(.026,.046,.062),vec3(.004,.008,.014),smoothstep(0.,.45,y));c+=vec3(.16,.075,.03)*exp(-y*9.)*pow(max(dot(normalize(p.xz),normalize(vec2(-.85,-.5))),0.),3.);c+=step(.9985,h(p))*smoothstep(.12,.4,y)*.35;gl_FragColor=vec4(c,1.);
 #include <colorspace_fragment>
 }`,
      }),
    ),
  );
  const U = { t: { value: 0 }, scan: { value: -99 }, on: { value: 0 }, sun: { value: key.position.clone().normalize() } };
  const gl = W.map(
    ([a, b, k, h, w]) =>
      `h+=${h}*sin(dot(p,vec2(${a.toFixed(2)},${b.toFixed(2)}))*${k.toFixed(2)}+t*${w.toFixed(2)});g+=${(h * k).toFixed(4)}*cos(dot(p,vec2(${a.toFixed(2)},${b.toFixed(2)}))*${k.toFixed(2)}+t*${w.toFixed(2)})*vec2(${a.toFixed(2)},${b.toFixed(2)});`,
  ).join('');
  const sea = new THREE.Mesh(
    new THREE.PlaneGeometry(500, 500, 220, 220).rotateX(-Math.PI / 2),
    new THREE.ShaderMaterial({
      uniforms: U,
      vertexShader: `uniform float t;varying vec3 w;void main(){vec3 q=position;q.xz=sign(q.xz)*pow(abs(q.xz)/250.,vec2(1.8))*250.;vec2 p=q.xz,g=vec2(0.);float h=0.;${gl}q.y=h;w=q;gl_Position=projectionMatrix*modelViewMatrix*vec4(q,1.);}`,
      fragmentShader: `uniform float t,scan,on;uniform vec3 sun;varying vec3 w;
 float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);vec4 a=fract(sin(vec4(dot(i,vec2(127.1,311.7)),dot(i+vec2(1,0),vec2(127.1,311.7)),dot(i+vec2(0,1),vec2(127.1,311.7)),dot(i+vec2(1,1),vec2(127.1,311.7))))*43758.5);return mix(mix(a.x,a.y,f.x),mix(a.z,a.w,f.x),f.y);}
 float fb(vec2 p){return n2(p*1.3+t*.25)*.6+n2(p*2.9-t*.4)*.28+n2(p*6.1+t*.7)*.12;}
 void main(){vec2 p=w.xz,g=vec2(0.);float h=0.;${gl}float d=length(cameraPosition-w),fade=exp(-d*.022);float e=.05;float a=fb(p);g+=vec2(fb(p+vec2(e,0.))-a,fb(p+vec2(0.,e))-a)/e*.13*fade;
 vec3 n=normalize(vec3(-g.x,1.,-g.y)),v=normalize(cameraPosition-w),r=reflect(-v,n);float f=.02+.98*pow(1.-max(dot(n,v),0.),5.);
 vec3 sky=mix(vec3(.028,.05,.068),vec3(.006,.011,.018),smoothstep(0.,.5,max(r.y,0.)));sky+=vec3(.17,.08,.032)*exp(-max(r.y,0.)*7.)*pow(max(dot(normalize(r.xz),normalize(vec2(-.85,-.5))),0.),3.);
 vec3 c=mix(vec3(.0035,.013,.018)+vec3(.002,.012,.014)*max(h*6.,0.),sky,min(f*1.15,1.));c+=vec3(1.,.72,.45)*pow(max(dot(r,sun),0.),180.)*.35;
 float s=w.x-scan;c+=on*vec3(1.,.55,.12)*(exp(-s*s*9.)*.55+step(s,0.)*exp(s*.55)*.07);c=mix(c,vec3(.0255,.0445,.0605),smoothstep(45.,210.,d));gl_FragColor=vec4(c,1.);
 #include <colorspace_fragment>
 }`,
    }),
  );
  sc.add(sea);
  const glow = (() => {
    const c = document.createElement('canvas');
    c.width = c.height = 64;
    const x = c.getContext('2d'),
      g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    g.addColorStop(0, 'rgba(255,225,170,.9)');
    g.addColorStop(0.25, 'rgba(255,200,130,.28)');
    g.addColorStop(1, 'rgba(255,190,120,0)');
    x.fillStyle = g;
    x.fillRect(0, 0, 64, 64);
    return new THREE.CanvasTexture(c);
  })();
  const box = new THREE.Box3(),
    TOP = { trawler: 8.6, local: 3.2, cargo: 37 };
  for (const s of FLEET) {
    const g = new THREE.Group(),
      m = mod[s.k].clone();
    m.scale.setScalar(0.1);
    g.add(m);
    g.position.set(s.x, 0, s.z);
    g.rotation.y = s.h;
    const l = new THREE.Sprite(
      new THREE.SpriteMaterial({ map: glow, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }),
    );
    l.position.set(s.k == 'cargo' ? -4.7 : s.k == 'trawler' ? 0.16 : 0.16, TOP[s.k] * 0.1, 0);
    l.scale.setScalar(s.k == 'cargo' ? 3 : 1.1);
    g.add(l);
    sc.add(g);
    s.g = g;
    box.setFromObject(m);
    s.half = [s.len * 0.05, TOP[s.k] * 0.05, s.len * 0.014];
    s.ring = [0, 1].map(() => {
      const r = new THREE.Mesh(
        new THREE.RingGeometry(0.96, 1, 72).rotateX(-Math.PI / 2),
        new THREE.MeshBasicMaterial({ color: '#59d0e6', transparent: true, depthWrite: false, side: THREE.DoubleSide }),
      );
      sc.add(r);
      return r;
    });
    s.line = new THREE.LineSegments(
      new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(18), 3)),
      new THREE.LineBasicMaterial({ color: '#59d0e6', transparent: true, depthWrite: false }),
    );
    s.line.frustumCulled = false;
    sc.add(s.line);
  }
  const rf = [
      [0, 0],
      [-5, 3.4],
      [4.6, 4.2],
    ].map(([a, b]) => {
      const m = mod.rf.clone();
      m.scale.setScalar(1.7);
      m.rotation.set(0.25, 0.5, 0);
      m.userData = [a, b];
      sc.add(m);
      return m;
    }),
    sar = mod.sar.clone();
  sar.scale.setScalar(1.15);
  sar.rotation.set(0.35, 0, 0);
  sc.add(sar);
  const bg = new THREE.BufferGeometry();
  bg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3));
  const beam = new THREE.Mesh(
    bg,
    new THREE.MeshBasicMaterial({
      color: '#ffb43a',
      transparent: true,
      opacity: 0.13,
      side: THREE.DoubleSide,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
    }),
  );
  beam.frustumCulled = false;
  sc.add(beam);
  const edge = new THREE.Line(
    new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3)),
    new THREE.LineBasicMaterial({ color: '#ffb43a', transparent: true, opacity: 0.6 }),
  );
  edge.frustumCulled = false;
  sc.add(edge);
  const X0 = 13,
    rx = t => -X0 - 3 + (2 * X0 + 6) * (t / 10),
    order = [...FLEET].sort((a, b) => a.x - b.x);
  const when = (s, k) => {
    const t = ((s.x + X0 + 3) / (2 * X0 + 6)) * 10;
    return k == 'rf' ? t : k == 'sar' ? 10 + t : 20.6 + order.indexOf(s) * 1.05;
  };
  let T = still ? DUR : 0,
    clock = 0,
    yaw = 0,
    pit = 0,
    foc = null,
    k = 0,
    from = null;
  const tgt = new THREE.Vector3(),
    pos = new THREE.Vector3(),
    V = new THREE.Vector3();
  // ---- radar image, drawn from the same ship positions ----
  const IW = 560,
    IH = 360,
    img = document.createElement('canvas');
  img.width = IW;
  img.height = IH;
  {
    const x = img.getContext('2d'),
      C = 9;
    let q = 11;
    const r = () => (q = (q * 1664525 + 1013904223) >>> 0) / 4294967296,
      cell = (i, j, v) => {
        x.fillStyle = `rgb(${v},${v},${v})`;
        x.fillRect(i * C, j * C, C + 0.5, C + 0.5);
      };
    // one cell is one 6 m radar pixel: speckle everywhere, a 24 m boat fills about four
    for (let j = 0; j < IH / C; j++)
      for (let i = 0; i < IW / C; i++) cell(i, j, Math.min(105, (10 - Math.log(1 - r() * 0.9999) * 17) | 0));
    for (const s of FLEET) {
      const [a, b] = ixy(s),
        n = Math.max(1, Math.round(s.len / 6)),
        i0 = Math.round(a / C - n / 2),
        j = Math.floor(b / C);
      for (let i = 0; i < n; i++)
        cell(i0 + i, j, s.k == 'cargo' ? (225 + r() * 30) | 0 : s.k == 'trawler' ? (200 + r() * 40) | 0 : (165 + r() * 40) | 0);
      if (s.k == 'cargo') for (let i = 0; i < n; i++) cell(i0 + i, j + 1, (120 + r() * 70) | 0);
    }
  }
  function ixy(s) {
    return [((s.x + 10) / 19) * IW, s.k == 'cargo' ? 48 : 95 + ((s.z + 5) / 18.5) * (IH - 125)];
  }
  function image(c) {
    const w = c.clientWidth,
      h = Math.round((w * IH) / IW),
      d = Math.min(2, devicePixelRatio || 1);
    if (c.width != Math.round(w * d)) {
      c.width = Math.round(w * d);
      c.height = Math.round(h * d);
    }
    const x = c.getContext('2d'),
      e = c.width / IW,
      sx = T < 10 ? 0 : T > 20 ? IW : Math.max(0, Math.min(IW, ((rx(T - 10) + 10) / 19) * IW));
    x.setTransform(e, 0, 0, e, 0, 0);
    x.fillStyle = '#0a0a0a';
    x.fillRect(0, 0, IW, IH);
    x.strokeStyle = '#1f1f1f';
    x.lineWidth = 1;
    for (let i = 70; i < IW; i += 70) {
      x.beginPath();
      x.moveTo(i, 0);
      x.lineTo(i, IH);
      x.stroke();
    }
    for (let i = 60; i < IH; i += 60) {
      x.beginPath();
      x.moveTo(0, i);
      x.lineTo(IW, i);
      x.stroke();
    }
    if (sx > 0) x.drawImage(img, 0, 0, sx, IH, 0, 0, sx, IH);
    if (T > 10 && T < 20 && sx < IW) {
      x.fillStyle = '#ffb43a';
      x.fillRect(sx - 1.5, 0, 3, IH);
    }
    for (const s of FLEET) {
      const q = state(s);
      if (!q.sar) continue;
      const [a, b] = ixy(s),
        L = s.k == 'cargo' ? 108 : 28;
      x.strokeStyle = q.id ? (s.ais ? '#5fd38a' : '#ff4f3f') : '#ffb43a';
      x.lineWidth = 2.5;
      x.strokeRect(a - L, b - 20, L * 2, 40);
    }
  }
  const state = s => ({ rf: !!s.loud && T >= when(s, 'rf'), sar: T >= when(s, 'sar'), id: T >= when(s, 'id') });
  function camera(W, H, dt) {
    const a = (W - (innerWidth > 900 ? 352 : 0)) / H,
      z = Math.max(1, 1.02 / a);
    const q = innerWidth > 900 ? z * 1.13 : z,
      home = [
        new THREE.Vector3(0, 3.1, 2),
        new THREE.Vector3(Math.sin(yaw) * 30 * q, 6.3 * q + pit * 14, 3 + Math.cos(yaw) * 27 * q),
      ];
    let [g, p] = home;
    if (foc) {
      const r = foc.len * 0.1 * 1.9 * Math.max(1, 0.95 / a) + 1.2;
      g = foc.g.position.clone().setY(foc.half[1] * 0.75);
      p = g.clone().add(new THREE.Vector3(Math.sin(foc.h + 1.05 + yaw) * r, r * 0.3 + pit * r, Math.cos(foc.h + 1.05 + yaw) * r));
    }
    if (from) {
      k = Math.min(1, k + dt / 1100);
      const e = k * k * (3 - 2 * k);
      tgt.lerpVectors(from[0], g, e);
      pos.lerpVectors(from[1], p, e);
      if (k == 1) from = null;
    } else {
      tgt.copy(g);
      pos.copy(p);
    }
    pos.y = Math.max(pos.y, 0.7);
    cam.position.copy(pos);
    cam.lookAt(tgt);
  }
  let dn = null;
  const api = {
    sc,
    cam,
    active: false,
    focus(s) {
      from = still ? null : [tgt.clone(), pos.clone()];
      k = 0;
      foc = s;
      yaw = pit = 0;
    },
    get focused() {
      return foc;
    },
    get T() {
      return T;
    },
    set(t) {
      T = t;
    },
    state,
    image,
    drag(a, b) {
      yaw -= a * 0.005;
      pit = Math.max(-0.18, Math.min(0.9, pit + b * 0.003));
    },
    update(dt, run, W, H) {
      clock += still ? 0 : dt / 1000;
      if (run) T = (T + dt / 1000) % (DUR + 4);
      const t = Math.min(T, DUR);
      cam.aspect = W / H;
      cam.updateProjectionMatrix();
      U.t.value = clock;
      for (const s of FLEET) {
        const l = s.len * 0.035,
          c = Math.cos(s.h),
          q = Math.sin(s.h),
          y = wave(s.x, s.z, clock),
          f = wave(s.x + c * l, s.z - q * l, clock),
          b = wave(s.x - c * l, s.z + q * l, clock),
          p = wave(s.x + q * 0.4, s.z + c * 0.4, clock),
          o = wave(s.x - q * 0.4, s.z - c * 0.4, clock),
          big = s.k == 'cargo' ? 0.25 : 1;
        s.g.position.y = y * big;
        s.g.rotation.set(0, s.h, 0);
        s.g.rotateZ(Math.atan2(f - b, 2 * l) * big);
        s.g.rotateX(Math.atan2(o - p, 0.8) * 0.7 * big);
      }
      const R = t < 10,
        S = t >= 10 && t < 20,
        x = rx(R ? t : t - 10);
      for (const m of rf) {
        m.visible = R;
        m.position.set(x + m.userData[0], 10.6 + m.userData[1], -34);
      }
      for (const s of FLEET) {
        const on = R && s.loud;
        s.ring.forEach((r, i) => {
          r.visible = !!on;
          const p = ((still ? 0.55 : clock * 0.42) + i * 0.5) % 1;
          r.position.set(s.x, s.g.position.y + 0.12, s.z);
          r.scale.setScalar(0.6 + p * (s.k == 'cargo' ? 11 : 3.6));
          r.material.opacity = (1 - p) * 0.75;
        });
        const a = t - when(s, 'rf'),
          v = on && a > 0 && a < 1.5;
        s.line.visible = v;
        if (v) {
          const p = s.line.geometry.attributes.position;
          rf.forEach((m, i) => {
            p.setXYZ(i * 2, s.x, s.half[1] * 2, s.z);
            p.setXYZ(i * 2 + 1, m.position.x, m.position.y, m.position.z);
          });
          p.needsUpdate = true;
          s.line.material.opacity = 0.85 * (1 - a / 1.5);
        }
      }
      sar.visible = beam.visible = edge.visible = S;
      U.on.value = S ? 1 : 0;
      U.scan.value = x;
      if (S) {
        sar.position.set(x, 14.2, -36);
        for (const g of [beam, edge]) {
          const p = g.geometry.attributes.position;
          p.setXYZ(0, x, 0.05, -30);
          p.setXYZ(1, x, 13.7, -36);
          p.setXYZ(2, x, 0.05, 17);
          p.needsUpdate = true;
        }
      }
      camera(W, H, dt);
    },
    // screen rectangle of a ship
    rect(s, W, H) {
      const [a, b, c] = s.half;
      let x0 = 1e9,
        y0 = 1e9,
        x1 = -1e9,
        y1 = -1e9;
      for (let i = 0; i < 8; i++) {
        V.set(i & 1 ? a : -a, i & 2 ? b * 2 : -0.05, i & 4 ? c : -c)
          .applyMatrix4(s.g.matrixWorld)
          .project(cam);
        if (V.z > 1) return null;
        const x = ((V.x + 1) / 2) * W,
          y = ((1 - V.y) / 2) * H;
        x0 = Math.min(x0, x);
        x1 = Math.max(x1, x);
        y0 = Math.min(y0, y);
        y1 = Math.max(y1, y);
      }
      return [x0 - 7, y0 - 7, x1 - x0 + 14, y1 - y0 + 14];
    },
  };
  return api;
}
