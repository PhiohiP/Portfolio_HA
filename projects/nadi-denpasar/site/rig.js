import { THREE } from './world.js';
// Drag to turn, wheel or pinch to zoom, two fingers or right button to move. Drifts slowly until touched.
export class Rig {
  constructor(cam, el) {
    this.cam = cam; this.el = el; this.c = new THREE.Vector3(0, 0, -300); this.a = 2.6; this.e = .42; this.d = 1500; this.to = { c: this.c.clone(), a: this.a, e: this.e, d: this.d }; this.drift = true; this.on = true; const P = new Map(); let pinch = 0, mid = null, moved = 0; this.tap = null;
    el.addEventListener('pointerdown', e => { P.set(e.pointerId, [e.clientX, e.clientY]); el.setPointerCapture(e.pointerId); moved = 0; if (P.size == 2) { const [a, b] = [...P.values()]; pinch = Math.hypot(a[0] - b[0], a[1] - b[1]); mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; } });
    el.addEventListener('pointermove', e => { const q = P.get(e.pointerId); if (!q) return; const dx = e.clientX - q[0], dy = e.clientY - q[1]; moved += Math.abs(dx) + Math.abs(dy); P.set(e.pointerId, [e.clientX, e.clientY]); if (!this.on || moved < 5) return; this.drift = false; const T = this.to;
      if (P.size == 1 && !(e.buttons & 2)) { T.a -= dx * .005; T.e = Math.min(1.5, Math.max(.09, T.e + dy * .004)); } else if (P.size == 1) this.pan(dx, dy); else { const [a, b] = [...P.values()], n = Math.hypot(a[0] - b[0], a[1] - b[1]), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; T.d = this.lim(T.d * pinch / n); this.pan(m[0] - mid[0], m[1] - mid[1]); pinch = n; mid = m; } });
    const up = e => { if (P.has(e.pointerId) && moved < 6 && P.size == 1 && e.type == 'pointerup') this.tap?.(e); P.delete(e.pointerId); }; el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); el.addEventListener('contextmenu', e => e.preventDefault()); el.addEventListener('wheel', e => { e.preventDefault(); if (!this.on) return; this.drift = false; this.to.d = this.lim(this.to.d * Math.exp(e.deltaY * .0011)); }, { passive: false });
  }
  lim(d) { return Math.min(5200, Math.max(70, d)); }
  pan(dx, dy) { const T = this.to, k = T.d * .0011, s = Math.sin(T.a), c = Math.cos(T.a); T.c.x -= (dx * c + dy * s) * k; T.c.z -= (-dx * s + dy * c) * k; T.c.x = Math.max(-2600, Math.min(2600, T.c.x)); T.c.z = Math.max(-2600, Math.min(2600, T.c.z)); }
  snap() { this.a = this.to.a; this.e = this.to.e; this.d = this.to.d; this.c.copy(this.to.c); }
  go(o) { Object.assign(this.to, o, o.c ? { c: new THREE.Vector3(...o.c) } : {}); }
  tick(dt) { const T = this.to, k = 1 - Math.exp(-dt * 4.5); if (this.drift) T.a += dt * .012; this.a += (T.a - this.a) * k; this.e += (T.e - this.e) * k; this.d += (T.d - this.d) * k; this.c.lerp(T.c, k); if (!this.on) return; const ce = Math.cos(this.e); this.cam.up.set(0, 1, 0); this.cam.position.set(this.c.x + Math.sin(this.a) * ce * this.d * -1, this.c.y + Math.sin(this.e) * this.d, this.c.z + Math.cos(this.a) * ce * this.d * -1); this.cam.lookAt(this.c); }
}
