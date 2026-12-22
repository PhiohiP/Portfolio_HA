import { THREE, Sprite, lights, sky, tex, THEME, waterMat } from './world.js';
import { $, say, choose, hush, wait, tween, sfx } from './ui.js';
export const ease = k => k * k * (3 - 2 * k);
// The arena every fight shares: a creature of ours on the left, a problem on the right.
export class Arena {
  constructor(year, bot, foe, text, sea) {
    const s = this.scene = new THREE.Scene(), th = THEME[year]; this.year = year; this.text = text; this.me = `Heart, 20${year}`; this.sun = lights(s, th); this.sun.position.set(-12, 16, 12); sky(s, -34, .13, th);
    const flat = year == 26, src = tex(flat ? 'field26' : th.ground), m = src.clone(), w = () => src.image ? (m.image = src.image, m.needsUpdate = true) : setTimeout(w, 20); w(); m.repeat.set(1.5, flat ? 1 : .22); m.offset.set(0, flat ? 0 : .775);
    const g = new THREE.Mesh(new THREE.PlaneGeometry(60, 32), new THREE.MeshLambertMaterial({ map: m })); g.rotation.x = -Math.PI / 2; g.position.z = -6; g.receiveShadow = true; const g2 = g.clone(); g2.scale.y = -1; g2.material = g.material.clone(); g2.material.side = THREE.DoubleSide; g2.position.z = 26; this.extra = []; if (sea) { const wm = waterMat(), w = new THREE.Mesh(new THREE.PlaneGeometry(90, 90), wm); w.rotation.x = -Math.PI / 2; w.position.z = 10; s.add(w); this.extra.push(t => wm.uniforms.t.value = t); } else s.add(g, g2);
    const tint = new THREE.Color(th.leaf), kinds = { 23: [0, 3, 2, 3, 1], 24: [0, 1, 3, 1, 0], 25: [2, 0, 2, 3, 2], 26: [3, 0, 3, 2, 3] }[year];
    if (!sea) for (let i = 0; i < 15; i++) { const t = new Sprite('trees', 80, 112, 4, 1).cell(kinds[i % 5], 0).at(-19 + i * 2.8, -.1, -9 - (i * 7 % 5)); t.scale.setScalar(1.05 + (i * 3 % 4) * .13); t.material.color.multiply(tint); s.add(t); }
    if (!sea) for (let i = 0; i < 9; i++) { const b = new Sprite('bush', 40, 30, 3, 1).cell(i % 3, 0).at(-13 + i * 3.3, 0, -6.4 + (i % 2) * .7); b.material.color.multiply(tint); s.add(b); }
    this.bot = new Sprite(...bot); this.foe = new Sprite(...foe); this.cat = [new Sprite('ideya', 72, 72, 5, 1, { px: 24 }), new Sprite('nyata', 88, 60, 5, 1, { px: 24 })]; this.cat.forEach(c => { c.visible = false; s.add(c); }); s.add(this.bot, this.foe);
    this.cam = new THREE.PerspectiveCamera(32, 1, .1, 200); this.mess = 1; this.shake = 0; this.look = new THREE.Vector3(0, 1.9, 0); this.zoom = 0; this.glee = false; this.balls = []; this.fy = 0;
  }
  async open(...lines) { const f = document.querySelector('.foe'), [b, sub, small] = this.text; f.hidden = false; f.querySelector('b').textContent = b; f.querySelector('span').textContent = sub; f.querySelector('small').textContent = small; this.bar(1); this.balls.forEach(b => b.removeFromParent()); this.balls = []; this.glee = false; this.dx = -9; $('battle').hidden = false; await tween(700, k => this.dx = -9 * (1 - ease(k))); for (const l of lines) await say(...l); }
  // Three moves with one real order. Anything else gets a joke and another try.
  async moves(ask, opts, right, wrong) { let step = 0; while (step < right.length) { say('', ask[step], null, 0, true); const k = await choose(opts); hush(); if (k == step) { sfx('ok'); await right[step](); step++; } else { sfx('no'); await say('', wrong[step][k]); } } }
  async pick(ask, ideal, truth) { await say(this.me, ask, 'heart', 2); say('', 'There is no wrong answer here.', null, 0, true); const p = await choose([['Ideal', ideal, 'ideal'], ['Truth', truth, 'truth']]); hush(); return p; }
  async catIn(p, at = 0) { const c = this.cat[p]; c.visible = true; c.position.set(this.bx + (this.dx || 0) + (this.tall ? 1.9 : 3.1) + at, 0, this.bz + 1.4 + at * .12); await tween(400, k => { c.scale.setScalar(ease(k)); this.zoom = Math.max(this.zoom, ease(k) * .55); }); return c; }
  catOut(c) { tween(350, k => { c.scale.setScalar(1 - ease(k)); if (k == 1) c.visible = false; }); }
  layout(a) { this.tall = a < .85; const t = this.tall; this.k = t ? .82 : 1; this.bot.scale.setScalar(this.k); this.bx = t ? -1.5 : -3.7; this.fx = t ? 1.55 + (this.foe.cols == 4 && this.by ? .55 : 0) : 3.7; this.fz = t ? -3.2 : -1.6; this.bz = t ? 2.2 : 1.4; this.dist = t ? 27 : Math.max(14.5, 23 / a); // squarer windows step back so nobody is cut off
    this.cam.aspect = a; this.cam.updateProjectionMatrix(); }
  tick(t) {
    const z = this.zoom; this.bot.position.set(this.bx + (this.dx || 0), 0, this.bz); this.foe.position.set(this.fx + Math.sin(t * 60) * this.shake, this.fy, this.fz); this.foe.scale.setScalar((.45 + .55 * this.mess) * (this.tall ? .85 : 1)); this.bot.cell(this.glee ? 4 : [0, 1, 2, 1, 0, 0, 3, 0][Math.floor(t * 4) % 8], 0); this.foe.cell(Math.floor(t * 5) % 4, 0); this.cat[0].cell(Math.floor(t * 4) % 4, 0); this.cat[1].cell(Math.floor(t * 2.4) % 4, 0);
    this.cam.position.set(THREE.MathUtils.lerp(Math.sin(t * .2) * .5, this.bx, z), THREE.MathUtils.lerp(4.4, 3.4, z), THREE.MathUtils.lerp(this.dist, this.bz + (this.tall ? 15 : 10.5), z)); this.look.set(THREE.MathUtils.lerp(0, this.bx, z), THREE.MathUtils.lerp(this.tall ? -1.4 : .55, this.tall ? .2 : 1.5, z), 0); if (this.bot.cols == 1) { this.bot.scale.y = this.k * (1 + Math.sin(t * 3.4) * .025); this.bot.position.y = (this.by || 0) + (this.glee ? Math.abs(Math.sin(t * 7)) * .4 : 0); } this.cam.lookAt(this.look); this.extra.forEach(f => f(t));
  }
  ball(c, big) { const b = new Sprite('balls', 26, 26, 12, 1, { px: 24, tilt: 0 }).cell(c * 2 + (big ? 0 : 1), 0); b.userData.big = big; this.scene.add(b); this.balls.push(b); return b; }
  arc(b, x0, y0, z0, x1, y1, z1, h, ms) { return tween(ms, k => b.position.set(x0 + (x1 - x0) * k, y0 + (y1 - y0) * k + h * 4 * k * (1 - k), z0 + (z1 - z0) * k)); }
  bar(v) { this.mess = v; document.querySelector('.foe .bar i').style.width = v * 100 + '%'; }
  async hit(v) { sfx('hit'); const m0 = this.mess; tween(420, k => this.shake = (1 - k) * .22); document.querySelector('.foe .bar i').style.width = v * 100 + '%'; await tween(420, k => this.mess = m0 + (v - m0) * ease(k)); }
}
export class Fight23 extends Arena {
  constructor() { super(23, ['sortie', 96, 96, 5, 1, { px: 24, tilt: -.08 }], ['jamble', 104, 96, 4, 1, { px: 19, tilt: -.08 }], ['Jamble', 'Everything, all at once', 'Mess left']); }
  async run() {
    const me = this.me; await this.open(['', 'Jamble rolled in. It brought every ball it knows.'], [me, 'This is Sortie, my first engineering project. It has wheels, a trigger and one gate.', 'heart', 1]);
    let step = 0; // the real machine works in this order: drive, trigger, sort
    while (step < 2) {
      say('', step ? 'Sortie is in position. The balls are still up there.' : 'What should Sortie do?', null, 0, true); const k = await choose([['Drive', 'Roll up to the balls'], ['Trigger', 'Knock the release open'], ['Tilt gate', 'Send balls left or right']]); hush();
      if (k == 0 && step == 0) { sfx('ok'); await tween(500, q => this.dx = Math.sin(q * Math.PI / 2) * (this.tall ? .7 : 2.2)); await this.hit(.88); step = 1; await say('', 'Sortie drove up and bumped into the problem. A classic first step.'); await say('', 'Jamble used Everything At Once. Sortie has one gate. Sortie blinked.'); }
      else if (k == 0) { sfx('no'); await say('', 'Already there. Any closer and it becomes a hug.'); }
      else if (k == 1 && step == 0) { sfx('no'); await say('', 'The trigger is over there. Sortie is over here.'); }
      else if (k == 1) { await this.rain(); await this.hit(.74); step = 2; }
      else { sfx('no'); await say('', step ? 'The gate tilted beautifully. Nothing was on it yet.' : 'Nothing to sort yet. The gate tilted out of politeness.'); }
    }
    await say(me, 'They are falling. All sizes, all colours. So what do we promise people?', 'heart', 2);
    say('', 'There is no wrong answer here.', null, 0, true); const pick = await choose([['Ideal', 'Sort everything. Every size, every colour.', 'ideal'], ['Truth', 'Two bins. Big goes left, small goes right.', 'truth']]); hush(); await this.path(pick);
    await this.sort(); await this.win(); $('battle').hidden = true; return pick;
  }
  async rain() { sfx('hit'); const x = this.bx + (this.dx || 0); await Promise.all([...Array(9)].map(async (_, i) => { await wait(i * 90); const b = this.ball(i % 6, i % 2 == 0); await this.arc(b, this.fx - .5, 3 * this.mess + 1, this.fz + 1, x + (i % 3 - 1) * .25, 3.9 * this.k, this.bz + .1, 1.6, 620); b.visible = false; sfx('talk'); })); await say('', 'Click. The balls let go.'); }
  async path(p) {
    const c = this.cat[p], x = this.bx + (this.dx || 0); c.visible = true; c.position.set(x + (this.tall ? 1.9 : 3.1), 0, this.bz + 1.4); await tween(400, k => { c.scale.setScalar(ease(k)); this.zoom = ease(k) * .55; });
    if (p == 0) {
      await say('Ideya', 'Ideya sat up very straight. She approves of the word "everything".', 'ideya');
      let a = 0; await tween(1500, k => { this.bot.rotation.z = Math.sin(k * 40) * .13 * Math.sin(k * Math.PI); if (k > a) { sfx('talk'); a += .12; } }); this.bot.rotation.z = 0; sfx('no');
      await say('', 'Sortie looked for the seventh direction. The gate has two.');
      await say('Heart, 2023', 'Okay. We keep the dream. We also keep the gate.', 'heart', 0);
    } else {
      await say('Nyata', 'Nyata did not wake up. From him, that is a standing ovation.', 'nyata');
      await say('Heart, 2023', 'Two bins. It is not the dream, but it fits on a table.', 'heart', 0);
    }
    await say('Heart, 2023', 'You run the gate. Big left, small right.', 'heart', 1); tween(350, k => { c.scale.setScalar(1 - ease(k)); if (k == 1) c.visible = false; });
  }
  async sort() {
    const z0 = this.zoom; await tween(500, k => this.zoom = z0 + (1 - z0) * ease(k)); const cnt = $('count'), dx = this.dx || 0; tween(300, k => this.dx = dx * (1 - k)); const seq = [1, 0, 0, 1, 0, 1]; let ok = 0; cnt.hidden = false; $('bins').hidden = false; $('battle').querySelector('.foe').hidden = true; let slot = [0, 0]; const m0 = this.mess;
    for (let i = 0; i < seq.length; i++) {
      cnt.textContent = `${i} of ${seq.length} sorted`; const big = !!seq[i], b = this.ball((i * 5 + 1) % 6, big); b.scale.setScalar(this.k); await this.arc(b, this.bx, 6.6, this.bz + .4, this.bx, 3.75 * this.k, this.bz + .4, 0, 320); sfx('talk');
      for (; ;) { const k = await this.gate(), want = big ? 0 : 1, s = k ? 1 : -1; tween(260, q => this.bot.rotation.z = -s * .05 * Math.sin(q * Math.PI)); if (k == want) { sfx('ok'); const n = slot[k]++; await this.arc(b, this.bx, 3.75 * this.k, this.bz + .4, this.bx + s * (1.33 + (n - 1) * .3) * this.k, .92 * this.k, this.bz - .1 - n * .02, .7, 380); break; } sfx('no'); await this.arc(b, this.bx, 3.75 * this.k, this.bz + .4, this.bx, 3.75 * this.k, this.bz + .4, .8, 300); }
      this.bar(m0 * (1 - (i + 1) / seq.length * .9)); if (++ok == 6) cnt.textContent = '6 of 6 sorted';
    }
    $('bins').hidden = true; this.glee = true; sfx('win'); await wait(900); cnt.hidden = true; $('battle').querySelector('.foe').hidden = false; await tween(600, k => this.zoom = 1 - ease(k));
  }
  gate() { return new Promise(r => { const B = [...$('bins').children], done = k => { removeEventListener('keydown', key, true); B.forEach(b => b.onclick = null); r(k); }, key = e => { const k = { ArrowLeft: 0, a: 0, ArrowRight: 1, d: 1 }[e.key]; if (k == null || e.repeat) return; e.preventDefault(); done(k); }; B.forEach((b, i) => b.onclick = () => done(i)); addEventListener('keydown', key, true); }); }
  async win() {
    const q = this.tall ? .72 : 1, at = [], x = this.fx + (this.tall ? .5 : 0), z = this.fz; for (const s of [-1, 1]) for (let r = 0; r < 3; r++) for (let i = 0; i < 3 - r; i++) at.push([s, x + (s < 0 ? -1.2 : 1.1) * q + (i - (2 - r) / 2) * (s < 0 ? .92 : .52) * q, r * (s < 0 ? .78 : .44) * q]);
    document.querySelector('.foe .bar i').style.width = 0; sfx('hit'); await Promise.all([tween(500, k => this.mess = .1 - .55 * k), ...at.map(async ([s, px, py], i) => { await wait(i * 45); const b = this.ball(i % 6, s < 0); b.scale.setScalar(q); b.renderOrder = i; await this.arc(b, x, 1, z, px, py - .06, z + .4 + i * .01, 1.7, 560); })]); this.foe.visible = false;
    await say('', 'Jamble calmed down into two tidy piles. It says thank you. It says it one ball at a time.'); this.foe.visible = true;
  }
}
