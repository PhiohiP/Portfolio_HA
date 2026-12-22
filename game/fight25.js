import { Sprite, THREE } from './world.js';
import { Arena, ease } from './battle.js';
import { $, say, choose, hush, wait, tween, sfx } from './ui.js';
const FEAR = [
  ['"Everyone expects me to be good at this already."', ['Sort out which expectations are yours', 'Move to another city', 'Expect it back, louder'], 0],
  ['"Someone corrected me. In front of people."', ['Never speak again', 'Read it as information, not a verdict', 'Correct their grammar'], 1],
  ['"I am just not a presentation person."', ['Get a doctor\'s note', 'Buy a nicer pointer', 'Add one word: yet'], 2],
  ['"Everybody else looks ready."', ['Ask them. They are also guessing', 'Look ready harder', 'Stand behind a tall friend'], 0],
  ['"So what am I even for?"', ['Check the manual', 'You decide. Only frying pans come with an answer', 'Ask the frying pan'], 1]];
export class Fight25 extends Arena {
  constructor() {
    super(25, ['ulatih', 104, 80, 5, 1, { px: 24, tilt: -.08 }], ['cocoont', 88, 112, 4, 1, { px: 20, tilt: -.08 }], ["Cocoon't", "Would like to change. Couldn't.", 'Shell left']);
    this.big = new Sprite('metamoria', 136, 104, 4, 1, { px: 24, tilt: -.08 }); this.big.visible = false; this.scene.add(this.big); this.grown = false;
    this.fly = [...Array(78)].map((_, i) => { const s = new Sprite('flutter', 18, 14, 8, 1, { px: 20, tilt: 0, shadow: false }); s.visible = false; this.scene.add(s); return s; });
    this.extra.push(t => { if (this.grown) { this.bot.visible = false; this.big.visible = true; this.big.position.set(this.bx, .5 + Math.sin(t * 2.4) * .18, this.bz); this.big.scale.setScalar(this.tall ? .68 : .82); this.big.cell(Math.floor(t * 7) % 4, 0); } this.fly.forEach((s, i) => { if (s.visible) s.cell((i % 4) * 2 + Math.floor(t * 9 + i) % 2, 0); }); });
  }
  async run() {
    const me = this.me; this.grown = false; this.bot.visible = this.foe.visible = true; this.big.visible = false; this.fly.forEach(s => s.visible = false);
    await this.open(['', "Cocoon't is hanging around. It would like to change. It couldn't."], [me, 'This is Ulatih. It carries the whole curriculum, 338 pages. Its back is fine. Do not ask about its back.', 'heart', 1]);
    await this.moves(['Where does a change start?', 'They know why now. They are still standing in the doorway.', 'There is room. Somebody is already sitting on the floor.'], [['Explain why', 'Say what this is for'], ['Make room', 'A place to be unfinished'], ['Play a game', 'Learn it with your hands']], [
      async () => { await this.hit(.85); await say('', "Ulatih explained the why before the what. Cocoon't opened one eye."); },
      async () => { await this.hit(.7); await say(me, 'Ruang Metamorfosis. A room where not being finished is the whole point.', 'heart', 1); },
      async () => { await tween(700, k => this.bot.rotation.z = Math.sin(k * 25) * .1 * (1 - k)); await this.hit(.55); await say('', 'They played. Then they sat down and talked about why it was hard. That second part was the lesson.'); }
    ], [[0, 'You made room. Nobody knows what it is for. Someone parked a motorbike in it.', 'Great fun. Nobody knows why it happened. That is called a party.'], ['You explained it again. Now it is a lecture.', 0, 'There is no space to play. Someone is standing on the rope.'], ['They got it the first time.', 'So much room now. There is an echo.', 0]]);
    const pick = await this.pick('Two ways to run ten days. Which one?', 'The programme exactly as we dreamed it.', 'The programme that survives a rainy Tuesday.');
    const a = await this.catIn(pick, this.tall ? 0 : -.8), other = await this.catIn(1 - pick, this.tall ? -1.9 : 1.7); await say('', 'You picked one. Both cats came. They sat down next to each other. Nobody move.');
    await say(me, 'Yes. This was the strange year. What we wrote down and what happened turned out to be the same thing.', 'heart', 1); this.catOut(a); this.catOut(other); tween(400, k => this.zoom *= 1 - k);
    await this.shell(); await this.win(); $('battle').hidden = true; return pick;
  }
  async shell() {
    const m0 = this.mess, cnt = $('count'); await say('', 'The shell is made of five worries. Answer them and it opens.');
    for (let i = 0; i < FEAR.length; i++) { const [f, o, right] = FEAR[i]; for (; ;) { say("Cocoon't", f, 'cocoont', i % 4, true); const k = await choose(o.map(x => [x])); hush(); if (k == right) break; sfx('no'); await say('', ['Tempting. The shell got a little thicker.', "Cocoon't wrote that down. It should not have.", 'Creative. Not helpful, but creative.'][(i + k) % 3]); } await this.hit(m0 * (1 - (i + 1) / FEAR.length * .85)); }
  }
  async win() {
    const x = this.fx, z = this.fz; await say('', 'Something is happening to Ulatih.'); sfx('ok');
    await tween(1300, k => { const s = this.k * (1 + Math.sin(k * 60) * .1 * k); this.bot.scale.set(s, this.k * 2 - s, 1); this.bot.material.emissive.setScalar(k * .9); this.zoom = ease(k) * .4; }); this.bot.material.emissive.setScalar(0); this.bot.scale.setScalar(this.k); this.grown = true; sfx('win'); await wait(500); await say('', 'Ulatih became Metamoria. The curriculum has wings now. The page count did not change.'); tween(500, k => this.zoom = .4 * (1 - k));
    document.querySelector('.foe .bar i').style.width = 0; sfx('hit'); const w = this.tall ? 3.4 : 8.5, y0 = this.tall ? -.6 : .8, hy = this.tall ? 7.5 : 5.2; this.foe.visible = false; document.querySelector('.foe').hidden = true;
    await Promise.all(this.fly.map(async (s, i) => { await wait(i * 22); s.visible = true; const c = i % 13, r = Math.floor(i / 13), X = (c / 12 * 2 - 1) * w + (r % 2 ? .25 : -.15), Y = y0 + 1.4 + r / 5 * (hy - y0 - 1.4) + Math.sin(c * 1.7) * .25; await tween(1000, k => { const e = ease(k); s.position.set(x + (X - x) * e, 1.2 + (Y - 1.2) * e + Math.sin(k * 14 + i) * .3 * (1 - k), z + (-2.4 - z) * e); }); }));
    await say('', "Cocoon't opened. 78 students came out. It will be needing a new name.");
  }
}
