// The opening: about twenty seconds from the first good signal to the finding. Any touch or key skips it.
import { POOR, GOOD } from './traffic.js';
const END = 27600; // 11:10, when the poor reports stop

export class Story {
  constructor(s) {
    this.s = s; this.k = -1; this.t = 0; const { A } = s;
    // one aircraft near the airport whose GPS turns poor after a quiet spell, so the change is easy to see
    let best = null; for (const f of A.F) for (let k = 1; k < f.n - 1; k++) { if (f.s[k] != POOR || f.s[k - 1] != GOOD) continue; const t = f.t[k], d = Math.hypot(f.x[k], f.z[k]); if (t < 5400 || t > 12000 || d > 75 || d < 12 || t - f.t[0] < 240 || f.t[f.n - 1] - t < 60) continue; let red = 0, near = 0; for (const g of A.F) for (let j = 0; j < g.n - 1; j++) if (g.t[j + 1] > t - 480 && g.t[j] < t + 20) { if (g.s[j] == POOR && g.t[j] < t) red += Math.min(g.t[j + 1], t) - Math.max(g.t[j], t - 480); } let keep = 0; for (let j = k; j < f.n - 1 && f.s[j] == POOR; j++) keep += f.t[j + 1] - f.t[j]; const q = red + d * 4 - Math.min(keep, 120) * 2; if (!best || q < best.q) best = { q, t, x: f.x[k], y: f.y[k], z: f.z[k] }; }
    this.e = best || { t: 7200, x: 20, y: 6, z: 0 }; document.body.classList.add('story'); s.setCmp(false); s.setPlay(true); s.$('cap').hidden = false; s.T = this.e.t - 330; A.u.mute.value = this.e.t - 2; A.u.from.value = s.T - 420;
    const a = Math.atan2(this.e.x, this.e.z) + Math.PI + .5; this.from = { c: [this.e.x * .8, this.e.y * .7, this.e.z * .8], a, e: .2, d: 46 }; this.home = { ...s.HOME() }; while (this.home.a - a > Math.PI) this.home.a -= 2 * Math.PI; while (this.home.a - a < -Math.PI) this.home.a += 2 * Math.PI; this.shot(0); this.next();
  }
  say(h, extra = '') { this.s.$('line').innerHTML = h; this.s.$('capb').innerHTML = extra || '<button id="skip">Skip</button>'; const e = this.s.$('line'); e.classList.remove('in'); void e.offsetWidth; e.classList.add('in'); }
  shot(k, push = 0) { const f = this.from, h = this.home, m = (a, b) => a + (b - a) * k; this.s.rig.go({ c: f.c.map((v, i) => m(v, h.c[i])), a: m(f.a, h.a) + push * .05, e: m(f.e, h.e), d: m(f.d, h.d) * (1 - push * .12) }); this.s.rig.snap(); this.s.rig.drift = false; }
  next() {
    this.k++; this.t = 0; const { s } = this;
    if (this.k == 0) this.say('8 April 2026, before sunrise. Every line is a real airliner over Jakarta.');
    if (this.k == 1) { this.say('One after another since the early hours, they turn <em>red</em>. Their GPS can no longer vouch for their position.'); }
    if (this.k == 2) { this.T0 = s.T; this.say('<span id="live"></span>'); }
    if (this.k == 3) { const [a, b] = s.B.count(END); s.setCmp(true); this.say(`One week earlier, by the same hour: <b>${a}</b>&nbsp;of&nbsp;${b}. It is the one with the red line.`); }
    if (this.k == 4) { s.setCmp(false); this.say('Controllers used radar and older procedures. Across 17 days like this, landings took about as long as usual.', '<button class="big" id="follow">Follow one down, 17 August</button><button id="skip">Look around</button>'); }
    if (this.k == 5) this.end();
  }
  tick(dt) {
    this.t += dt; const { s } = this, t = this.t;
    if (this.k == 0) { s.T += dt * 60; this.shot(0, t / 9.7); if (s.T >= this.e.t) this.next(); }
    else if (this.k == 1) { s.T += dt * 12; this.shot(0, 5.5 / 9.7 + t / 9.7); if (t > 4.2) this.next(); }
    else if (this.k == 2) { const k = Math.min(1, t / 9), q = s.smooth(0, 1, k); s.T = this.T0 + (END - this.T0) * q; if (k > .02) s.A.u.from.value = s.A.u.mute.value = -1; s.$('time').textContent = s.clock(s.D.start + s.T); this.shot(s.smooth(0, .75, k), 1 * (1 - k)); const [a, b] = s.A.count(s.T); s.$('live').innerHTML = `By ${s.clock(s.D.start + s.T)}, <b>${a}</b> of ${b} had reported poor GPS.`; if (t > 11.2) this.next(); }
    else if (this.k == 3) { if (t > 5) this.next(); }
    else { s.T += dt * 60; s.rig.drift = true; s.rig.tick(0); if (t > 14) this.next(); }
  }
  end(quiet) { const { s } = this; document.body.classList.remove('story'); s.$('cap').hidden = true; s.A.u.from.value = s.A.u.mute.value = -1; if (this.k < 4) s.setCmp(false); s.veil(); s.T = 18000; s.rig.a += Math.round((s.HOME().a - s.rig.a) / 2 / Math.PI) * 2 * Math.PI; s.rig.go(s.HOME()); s.rig.drift = !quiet; s.over(); }
}
