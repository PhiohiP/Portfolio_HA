import { Sprite, THREE } from './world.js';
import { Arena, ease } from './battle.js';
import { $, say, wait, tween, sfx } from './ui.js';
const WANT = ['Listens', 'Keeps promises', 'Backs research', 'Runs things well'], CAND = [['Candidate A', [9, 5, 6, 4]], ['Candidate B', [5, 9, 5, 7]], ['Candidate C', [4, 5, 9, 8]]], TALK = ['More labs', 'Faster wifi', 'Open meetings', 'Shorter forms', 'Better buses', 'Longer library hours'];
const rank = w => CAND.map(([n, s]) => [n, s.reduce((a, v, i) => a + v * w[i], 0) / 10]).sort((a, b) => b[1] - a[1]);
const lead = w => { const r = rank(w); return r[0][1] - r[1][1] < 1e-9 ? 'tie' : r[0][0]; };
// How many points have to move before somebody else is in front?
export function flips(w) { const top = lead(w); for (let n = 1; n <= 10; n++) for (let a = 0; a < 4; a++) for (let b = 0; b < 4; b++) if (a != b && w[a] >= n) { const q = [...w]; q[a] -= n; q[b] += n; if (lead(q) != top) return n; } return 0; }
export class Fight24 extends Arena {
  constructor() {
    super(24, ['timbangi', 104, 96, 5, 1, { px: 24, tilt: -.08 }], ['balonji', 104, 112, 4, 1, { px: 22, tilt: -.08 }], ['Balonji', 'Full of promises', 'Hot air left']);
    this.mic = new Sprite('podcast', 80, 52, 1, 1, { px: 22 }); this.mic.visible = false; this.scene.add(this.mic); this.high = 1; this.extra.push(t => { this.fy = this.high * (.35 + Math.sin(t * 1.5) * .2); });
  }
  async run() {
    const me = this.me; this.high = 1; this.mic.visible = false;
    await this.open(['', 'Balonji floated in. It is full of promises.'], [me, 'This is Timbangi, my study kit. A survey, a set of weights, and a lot of patience.', 'heart', 1]);
    await this.moves(['What should Timbangi do?', 'The answers are in a pile. A very democratic pile.', 'We know what students want. Now the people who have to live with it.'], [['Survey', 'Ask students what they want'], ['Weigh', 'Turn answers into points'], ['Interview', 'Sit down with stakeholders']], [
      async () => { await this.slips(); await this.hit(.86); await say('', 'The answers came in. Everybody wants everything, in different handwriting.'); await say('', 'Balonji used I Will Do It All. It got rounder.'); },
      async () => { const w = await this.weigh(), n = flips(w), r = rank(w), tie = lead(w) == 'tie'; await this.hit(.7); await say(me, tie ? 'A tie. The method did its job. It told us the argument is not over.' : `${r[0][0]} is in front. ${n == 1 ? 'Move one point and that changes.' : n ? `Move ${n} points and that changes.` : 'No single trade changes that.'} So the weights cannot come from me. They came from the survey.`, 'heart', 0); },
      async () => { await say('Stakeholder', 'A rector must be firm.', 'npc2'); await say('Another stakeholder', 'A rector must be flexible.', 'npc4'); await say('A third stakeholder', 'Both. By Friday.', 'npc3'); await this.hit(.55); await say(me, 'This was the hardest part. Everyone had their own rector in mind, and everyone was right, separately.', 'heart', 2); }
    ], [[0, 'Timbangi weighed nothing. It came out perfectly balanced.', 'A great question, asked to an empty chair. Find out what matters first.'], ['They already answered. One of them drew a horse.', 0, 'Interview them about what? The answers are still a pile.'], ['Asking again will not make it shorter.', 'The weights have not moved. That is the good thing about weights.', 0]]);
    const pick = await this.pick('Now we write the profile. Which rector do we describe?', 'The perfect one. Every quality, no compromise.', 'One we can check. Every line has to be testable.');
    const c = await this.catIn(pick);
    if (pick == 0) { await say('Ideya', 'Ideya started a list. She is on page four and has not reached "kind" yet.', 'ideya'); sfx('no'); await tween(700, k => this.mess = .55 + Math.sin(k * Math.PI) * .4); await say('', 'Balonji read the list and said yes to all of it.'); await say(me, 'Keep the list. But make them say it into a microphone.', 'heart', 1); }
    else { await say('Nyata', 'Nyata put one paw on the word "later". He would like a date.', 'nyata'); await say(me, 'He is right. Making a promise is easy. Holding someone to it is not. So we record it.', 'heart', 1); }
    this.catOut(c); await this.record(); await this.win(); $('battle').hidden = true; return pick;
  }
  async slips() { await Promise.all([...Array(9)].map(async (_, i) => { await wait(i * 80); const b = new Sprite('slip', 26, 30, 1, 1, { px: 26, tilt: 0 }); this.scene.add(b); await this.arc(b, -11, 3 + (i % 3) * .8, this.bz + 1, this.bx + (i % 2 ? .9 : -.9), 1.9 * this.k, this.bz + .3, .8, 620); b.removeFromParent(); sfx('talk'); })); }
  weigh() { // ten points, four criteria, three invented candidates
    const L = $('lab'), w = [0, 0, 0, 0]; L.innerHTML = `<article><h2>You have <b id="left">10</b> points. What matters most?</h2><div class="weigh"><div id="crit">${WANT.map((n, i) => `<div><span>${n}</span><button data-i="${i}" data-d="-1" aria-label="Less: ${n}">−</button><b>0</b><button data-i="${i}" data-d="1" aria-label="More: ${n}">+</button></div>`).join('')}</div><div id="race">${CAND.map(([n]) => `<div data-n="${n}"><span>${n}</span><i><u></u></i><b>0.0</b></div>`).join('')}</div></div><p>The candidates are invented and the weights are yours. In the real study, the weights came from the student survey.</p><div class="btns"><button class="btn" disabled>Lock the weights</button></div></article>`; L.hidden = false;
    const go = L.querySelector('.btn'), upd = () => { const left = 10 - w.reduce((a, b) => a + b); $('left').textContent = left; [...$('crit').children].forEach((d, i) => { d.querySelector('b').textContent = w[i]; const [a, b] = d.querySelectorAll('button'); a.disabled = !w[i]; b.disabled = !left; }); const r = rank(w); r.forEach(([n, v], i) => { const d = L.querySelector(`[data-n="${n}"]`); d.style.setProperty('--y', i - CAND.findIndex(c => c[0] == n)); d.querySelector('u').style.width = v * 10 + '%'; d.querySelector('b').textContent = v.toFixed(1); d.classList.toggle('top', !left && v > r[1][1]); }); go.disabled = left > 0; }; upd();
    return new Promise(r => { L.onclick = e => { const b = e.target.closest('button'); if (!b || b.disabled) return; if (b == go) { L.hidden = true; L.onclick = null; r(w); return; } w[b.dataset.i] += +b.dataset.d; sfx('talk'); upd(); }; });
  }
  async record() {
    const m = this.mic, cnt = $('count'), air = $('air'), foe = document.querySelector('.foe'); m.position.set(this.bx + (this.tall ? 2.7 : 3.4), 0, this.bz + 2.4); m.visible = true; await tween(400, k => { m.scale.setScalar(ease(k) * (this.tall ? .7 : .85)); this.zoom *= 1 - k; }); await say(this.me, 'Welcome to the podcast. Catch each promise before it floats away.', 'heart', 1);
    cnt.hidden = air.hidden = false; $('battle').classList.add('up'); const N = TALK.length, m0 = this.mess; let got = 0; const queue = TALK.map((t, i) => [t, i]), live = [], show = t => cnt.textContent = t; show(`0 of ${N} on the record`); air.innerHTML = '';
    await new Promise(done => {
      let next = 0, stop = false, last = performance.now(); const still = matchMedia('(prefers-reduced-motion:reduce)').matches;
      const take = o => { if (stop || o.gone) return; o.gone = true; o.el.remove(); live.splice(live.indexOf(o), 1); got++; sfx('ok'); show(`${got} of ${N} on the record`); this.bar(m0 * (1 - got / N * .7)); if (got == N) { stop = true; removeEventListener('keydown', key, true); done(); } };
      const key = e => { if (![' ', 'Enter'].includes(e.key) || e.repeat) return; e.preventDefault(); e.stopPropagation(); const o = [...live].sort((a, b) => a.y - b.y)[0]; if (o) take(o); }; addEventListener('keydown', key, true);
      const f = t => { if (stop) return; const dt = Math.min(.05, (t - last) / 1000); last = t; next -= dt; if (next <= 0 && queue.length && live.length < 3) { next = 1; const [n, i] = queue.shift(), el = document.createElement('button'); el.innerHTML = `<i style="--i:${i}"></i>${n}`; const o = { el, n, i, x: [.2, .5, .8][i % 3], y: 1 }; el.onclick = () => take(o); air.append(el); live.push(o); }
        for (const o of [...live]) { o.y -= dt * (still ? .07 : .2); o.el.style.transform = `translate(calc(${(o.x + (still ? 0 : Math.sin(t / 600 + o.i) * .03)) * air.clientWidth}px - 50%),${o.y * air.clientHeight - 60}px)`; if (o.y < -.05) { o.el.remove(); live.splice(live.indexOf(o), 1); queue.push([o.n, o.i]); sfx('no'); show('That one got away. It will be back.'); } } requestAnimationFrame(f); }; requestAnimationFrame(f);
    }); air.hidden = true; await wait(500); $('battle').classList.remove('up'); cnt.hidden = true; foe.hidden = false;
  }
  async win() { this.glee = true; sfx('win'); const h = this.high, m = this.mess; document.querySelector('.foe .bar i').style.width = '8%'; await tween(900, k => { this.high = h * (1 - ease(k)); this.mess = m * (1 - k * .5); }); await say('', 'Balonji came down to earth. It is smaller now, and it has a recording to live up to.'); this.mic.visible = false; }
}
