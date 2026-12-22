// The game: one team, three moments, five backups. The same model decides how the day ends.
import { BACKUPS } from './bali.js';
const AT = [390, 600, 840], NEWS = [['06:30', 'Every check-in screen is dark. What do you start first?', 'Staff write boarding passes by hand. You have one team, and it can start one thing at a time.'], ['10:00', 'The supplier hoped to be back by noon. It will not be.', 'Your team is free again. What next?'], ['14:00', 'The evening rush is coming.', 'One last thing before it does.']];
const SHORT = { lists: ['Offline passenger lists', 'Laptops with saved copies. Paper steps take half as long, 90 minutes from now.'], early: ['Open desks an hour early', 'Passengers of later flights come sooner.'], crew: ['A quarter more desks', 'Call in everyone who is off duty.'], phone: ['Hand luggage skips desks', 'One in five passengers walks past the line.'], cut: ['Cancel one flight in ten', 'Fewer passengers to check in. They stay in Bali tonight.'] };
export class Duty {
  constructor(S) { this.S = S; }
  plan(L) { return { slow: this.S.BRU, on: Object.fromEntries(L.map((k, i) => [k, AT[i]])) }; }
  stuck(r) { return r.two + r.lost; }
  open() {
    const { S } = this, { $ } = S; this.k = 0; this.L = []; this.on = false; this.all = null; S.show(S.solve(this.plan([]))); S.T = 330; S.setPlay(false); S.look(false); $('day').textContent = 'You are the duty manager';
    this.card(`<h2>You run Bali airport on the day its check-in goes down.</h2><p>Three decisions. Get as many of ${S.num(S.res.pax)} people out as you can, none of them more than two hours late.</p><div class="go"><button class="big" data-go="start">Start the day</button></div>`);
    $('ask2').onclick = e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.k) this.pick(b.dataset.k); if (b.dataset.go == 'start') { this.on = true; this.hide(); S.setSpeed(600); S.setPlay(true); this.rank(); } if (b.dataset.go == 'again') this.open(); if (b.dataset.go == 'find') S.tab('findings'); if (b.dataset.go == 'skip') { this.fast = true; this.hide(); S.T = 1500; } };
  }
  card(h, slim) { const e = this.S.$('ask2'); e.innerHTML = h; e.hidden = false; e.classList.toggle('slim', !!slim); e.scrollTop = 0; } hide() { this.S.$('ask2').hidden = true; }
  pick(k) { const { S } = this; this.L.push(k); S.show(S.solve(this.plan(this.L))); this.k++; this.hide(); S.setPlay(true); S.setSpeed(this.k == 3 ? 1500 : 720); if (this.k == 3) this.card('<div class="go" style="margin:0"><button data-go="skip">Skip to the end of the day</button></div>', true); }
  tick() {
    if (!this.on) return; const { S } = this; if (this.k < 3 && S.T >= AT[this.k]) { S.T = AT[this.k]; if (!this.S.$('ask2').hidden) return; S.setPlay(false); const [t, h, p] = NEWS[this.k]; this.card(`<h2>${h}</h2><p>${p}</p><div class="ch">${BACKUPS.filter(b => !this.L.includes(b.id)).map(b => `<button data-k="${b.id}"><b>${SHORT[b.id][0]}</b><small>${SHORT[b.id][1]}</small></button>`).join('')}</div>`); }
    if (this.k == 3 && S.T >= 1560) this.end();
  }
  async rank() { const ids = BACKUPS.map(b => b.id), P = []; for (const a of ids) for (const b of ids) for (const c of ids) if (a != b && b != c && a != c) P.push([a, b, c]); const out = [], me = this.all = { out, done: false }; for (const p of P) { out.push([this.stuck(this.S.solve(this.plan(p))), p]); await new Promise(r => setTimeout(r, 30)); if (this.all != me) return; } out.sort((a, b) => a[0] - b[0]); me.done = true; }
  async end() {
    this.on = false; const { S } = this, { num, span } = S, r = S.res, me = this.stuck(r), no = this.stuck(S.solve(this.plan([]))); S.setPlay(false); this.hide(); while (this.all && !this.all.done) await new Promise(q => setTimeout(q, 120)); if (!this.all || document.body.dataset.mode != 'duty') return;
    const O = this.all.out, pos = O.filter(o => o[0] < me).length + 1, best = O[0], nm = k => SHORT[k][0].toLowerCase();
    this.card(`<h2>${pos == 1 ? 'The best plan there is. The airport kept its pulse.' : pos <= 15 ? 'A calm day, given what happened.' : pos <= 36 ? 'You got most people out.' : 'A night on the terminal floor for thousands.'}</h2><div class="two"><div><b>${num(me)}</b>left more than two hours late or did not fly</div><div><b>${num(no)}</b>if you had done nothing</div></div><p>Your order ranks ${pos} of ${O.length} possible plans.${pos > 1 ? ` The best one: ${best[1].map(nm).join(', then ')}. That leaves ${num(best[0])}.` : ''}</p><div class="go"><button class="big" data-go="again">Run it again</button><button data-go="find">See the findings</button></div>`);
  }
  stop() { this.on = false; this.all = null; this.hide(); }
}
