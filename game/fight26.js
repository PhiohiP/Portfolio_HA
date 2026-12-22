// 2026: four problems on land, one at sea. Every number here is the one in the CV.
import { Sprite, dawn } from './world.js';
import { Arena, ease } from './battle.js';
import { $, say, choose, hush, wait, tween, sfx } from './ui.js';
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches, fmt = v => Math.round(v).toLocaleString('en-US');
const panel = html => { const P = $('play'); P.innerHTML = html; P.hidden = false; return P; }, shut = () => { $('play').hidden = true; $('play').innerHTML = ''; };
const pet = (n, w, h, px = 20) => ['d_' + n, w, h, 1, 1, { px, tilt: -.08 }], foe = (n, w, h, px = 20) => [n, w, h, 4, 1, { px, tilt: -.08 }];
const close = async b => { b.catOut(b.now); tween(400, k => b.zoom *= 1 - k); };

export class Sigap extends Arena {
  constructor() { super(26, pet('sigapi', 80, 80), foe('ngakuin', 104, 104, 21), ['Ngakuin', 'Says it is you', 'Masks left']); }
  async run() {
    const me = this.me; await this.open(['', 'Ngakuin is at the door. It says it is you. You are standing right here.'], [me, 'This is Sigapi, a chip we designed in three days. Mines run on electronic parts that obey whoever speaks. Sigapi obeys only what it can verify.', 'heart', 1]);
    const p = await this.pick('Somebody knocks, and knows our name. What does the chip do?', 'Trust people. Most of them are fine.', 'Ask everyone the same hard question.'); this.now = await this.catIn(p);
    if (!p) { await say('Ideya', 'Ideya opened the door for everybody. Seven guests came in. Six of them were Ngakuin.', 'ideya'); await say(me, 'We can stay polite. We just ask a question at the door.', 'heart'); } else { await say('Nyata', 'Nyata asked for proof without opening his eyes. It was very intimidating.', 'nyata'); await say(me, 'Good. Same question for everyone, and a new one every time.', 'heart', 1); }
    close(this); await this.knock(); await this.end(); return p;
  }
  async knock() {
    const K = [['Someone in a hurry', '"No time for questions. Open up."', '----', ''], ['A very good listener', '"I recorded yesterday\'s answer. It worked yesterday."', '21C0', 'ok'], ['A craftsman', '"I made my own seal. I think it is nicer."', '7F3A', 'bad'], ['A quiet reader', '"Here is the answer to your question."', '7F3A', 'ok'], ['A fan', '"I know your serial number by heart."', '0042', ''], ['An optimist', '"One digit off. Who counts?"', '7F8A', 'ok'], ['Ngakuin', '"It is me. You."', 'B118', 'bad']], m0 = this.mess; let shutout = 0;
    await say('', 'Sigapi asked for 7F3A. Open only if the answer has that number and our star seal.');
    for (let i = 0; i < K.length; i++) { const [n, q, a, s] = K[i], real = a == '7F3A' && s == 'ok';
      for (; ;) { const P = panel(`<header><b>${n}</b><small>${i + 1} of ${K.length}</small></header><p>${q}</p><div class="tags"><span>Asked<b>7F3A</b><i class="seal ok"></i></span><span>Answered<b>${a}</b><i class="seal ${s}"></i></span></div><div class="two"><button class="btn no">Refuse</button><button class="btn">Open</button></div>`), v = await new Promise(r => P.querySelectorAll('button').forEach((b, k) => b.onclick = () => r(!!k))); shut();
        if (v == real) { sfx('ok'); if (!real) { shutout++; await this.hit(m0 * (1 - shutout / 6 * .9)); } else await say('', 'The real one. Sigapi opened, and said good morning.'); break; } sfx('no'); await say('', real ? 'That was the real reader. A chip that refuses everyone is called a stone.' : 'It got in. We rewound the simulation. You cannot do that in a mine.'); } }
  }
  async end() { this.glee = true; sfx('win'); this.bar(.06); await say('', 'Six attackers refused, one reader let in. Ngakuin took off its mask. Under it was a smaller mask.'); }
}
const LEVER = [['Rice-husk boiler', 1648], ['Husk oil heater', 828], ['Rooftop solar', 520], ['Better motors', 519], ['Steam system', 510], ['Rinse water heat', 257], ['Stenter heat', 234]];
export class Carbon extends Arena {
  constructor() { super(26, pet('weevo', 80, 80), foe('karbonara', 112, 104, 21), ['Karbonara', 'Carbon, with extra sauce', 'Tonnes left']); }
  async run() {
    const me = this.me; await this.open(['', 'Karbonara has been simmering for years. It serves 6,553 tonnes a year.'], [me, 'This is Weevo, from a textile plant in Karawang. By 2036 the plant has to be under 2,424 tonnes. It also has to still be a plant.', 'heart', 1]); await this.levers();
    const p = await this.pick('It fits on paper. How do we run it for ten years?', 'One plan, straight to 2036.', 'Three checkpoints, and permission to change course.'); this.now = await this.catIn(p);
    if (!p) { await say('Ideya', 'Ideya drew a perfectly straight line. We ran it through 10,000 simulated futures. 31 percent of them made it.', 'ideya'); await say(me, 'Beautiful line. The future has corners. Same goal, plus three checkpoints: 95 percent.', 'heart', 1); } else { await say('Nyata', 'We ran 10,000 simulated futures. 95 percent made it. Nyata would like to hear about the other five.', 'nyata'); await say(me, 'Add the growth plan and it is 98. He is still not smiling.', 'heart'); }
    close(this); this.glee = true; sfx('win'); await this.hit(.1); await say('', 'Karbonara reduced. That is what you are supposed to do with a sauce.'); return p;
  }
  async levers() {
    await say('', 'Switch measures on until the bar is under the line. Every one of them pays for itself.'); const on = LEVER.map(() => 0), m0 = this.mess;
    await new Promise(done => { const P = panel(`<header><b id="tn"></b><small>limit 2,424 t</small></header><div class="cap"><i></i><u></u></div><div class="levers">${LEVER.map(([n, v]) => `<button aria-pressed="false">${n}<small>−${fmt(v)} t</small></button>`).join('')}</div><button class="btn go">Run the plant</button>`), B = [...P.querySelectorAll('.levers button')], go = P.querySelector('.go'), up = () => { const t = 6553 - on.reduce((a, v, i) => a + v * LEVER[i][1], 0); $('tn').textContent = `${fmt(t)} tonnes a year`; P.querySelector('.cap i').style.width = t / 6553 * 100 + '%'; P.classList.toggle('ok', t < 2424); go.disabled = t >= 2424; document.querySelector('.foe .bar i').style.width = t / 65.53 + '%'; this.mess = .35 + t / 6553 * .65; }; up();
      B.forEach((b, i) => b.onclick = () => { on[i] ^= 1; b.setAttribute('aria-pressed', !!on[i]); sfx(on[i] ? 'hit' : 'talk'); up(); }); go.onclick = done; }); shut(); sfx('ok'); const n = on.reduce((a, b) => a + b); await say(this.me, n == 7 ? 'All seven. 2,037 tonnes, a 69 percent cut. Karbonara is asking for the manager.' : 'Six are enough. The seventh is there for the year something breaks.', 'heart', 1);
  }
}
export class Biogas extends Arena {
  constructor() { super(26, pet('moogas', 80, 80), foe('bauwang', 108, 100, 21), ['Bauwang', 'Half smell, half money', 'Smell left']); this.fire = 0; }
  async run() {
    const me = this.me; await this.open(['', 'Bauwang arrived. We knew before we saw it.'], [me, 'This is Moogas, from the dairy farms of Pangalengan. "Bau" is smell, "uang" is money. The whole project lives between those two words.', 'heart', 1]);
    const p = await this.pick('Many digesters go cold after the ribbon is cut. How do you keep one burning?', 'People will look after it, because it is good.', 'Pay for it, only while it burns.'); this.now = await this.catIn(p);
    if (!p) { await say('Ideya', 'Ideya gave a moving speech. The cows applauded. The flame went out on Thursday.', 'ideya'); await say(me, 'They do want it to work. They are also busy. So we made caring pay.', 'heart'); } else await say('Nyata', 'Nyata moved closer to the flame. From him that is a full audit.', 'nyata');
    await say(me, 'Rp200 more for each kilo of milk, but only on days the sensor says the unit is alive.', 'heart', 1); close(this); await this.feed(); this.glee = true; sfx('win'); this.bar(.06); await say('', 'Bauwang is now gas, light and fertiliser. The smell handed in its resignation.'); return p;
  }
  async feed() {
    await say('', 'Feed the digester for five days. Stop the needle in the green.'); const N = 5, m0 = this.mess; let day = 0;
    const P = panel(`<header><b id="fd"></b><small id="fp">Milk premium: 0 days</small></header><div class="gauge"><i></i><u></u></div><div class="ends"><span>too little</span><span>too much</span></div><button class="btn go">Feed</button>`), z = P.querySelector('i'), u = P.querySelector('u'), go = P.querySelector('.go');
    while (day < N) { const w = 26 - day * 2.4, c = [50, 66, 36, 72, 44][day]; z.style.left = c - w / 2 + '%'; z.style.width = w + '%'; $('fd').textContent = `Day ${day + 1} of ${N}`; go.disabled = false; let x = 0, t0 = performance.now(), run = true; const speed = calm ? .45 : .75 + day * .1;
      await new Promise(r => { const key = e => { if (![' ', 'Enter'].includes(e.key) || e.repeat) return; e.preventDefault(); e.stopPropagation(); hit(); }, hit = () => { if (!run) return; run = false; removeEventListener('keydown', key, true); r(); }, f = () => { if (!run) return; const q = (performance.now() - t0) / 1000 * speed % 2; x = (q < 1 ? q : 2 - q) * 100; u.style.left = x + '%'; requestAnimationFrame(f); }; go.onclick = hit; addEventListener('keydown', key, true); f(); }); go.disabled = true;
      if (Math.abs(x - c) <= w / 2 + 1) { day++; sfx('ok'); $('fp').textContent = `Milk premium: ${day} day${day > 1 ? 's' : ''}`; await this.hit(m0 * (1 - day / N * .85)); } else { sfx('no'); $('fd').textContent = x < c ? 'Too little. The flame went out. No gas, no premium.' : 'Too much. Bauwang says thank you.'; await wait(1300); } } shut();
  }
}
export class Fires extends Arena {
  constructor() { super(26, pet('nimbowl', 80, 80), foe('nolbong', 96, 108, 21), ['Nolbong', 'Zero. Trust me.', 'Certainty left']); }
  async run() {
    const me = this.me; await this.open(['', 'Nolbong says there were no fires. It said it before we asked.'], [me, 'This is Nimbowl. It counts fires from orbit. Some zeros mean nothing burned. Some zeros mean a cloud was in the way. Nolbong does not mention the second kind.', 'heart', 1]); await this.shells();
    const p = await this.pick('So what do we print in the square under the cloud?', 'Our best guess. People need a full map.', 'Two words: not observed.'); this.now = await this.catIn(p);
    if (!p) { await say('Ideya', 'Ideya filled the gap. The map looked finished. That was exactly the problem with it.', 'ideya'); await say(me, 'We do want the full map. So we show the hole, and somebody can go and fill it.', 'heart'); } else { await say('Nyata', 'Nyata approves. He has always been comfortable with "I did not look".', 'nyata'); await say(me, 'In fire season, one district-day in nine in Central Kalimantan was mostly unseen. A normal map prints a zero there.', 'heart', 2); }
    close(this); this.glee = true; sfx('win'); await this.hit(.12); await say('', 'Nolbong changed its sign. It now says "I did not look". Most honest zero on campus.'); return p;
  }
  async shells() {
    await say('', 'Watch the satellite cross. One square is under a cloud at that moment. Afterwards, everything says zero. Find the one that lies.'); const m0 = this.mess;
    for (let round = 0; round < 3;) { const T = [2600, 2200, 1900][round] * (calm ? 1.5 : 1), P = panel(`<header><b id="cl">Watch</b><small>round ${round + 1} of 3</small></header><div class="grid">${'<button disabled></button>'.repeat(12)}<em></em></div>`), G = P.querySelector('.grid'), B = [...G.querySelectorAll('button')], line = G.querySelector('em'), c = 1 + Math.floor(Math.random() * 3), r = Math.floor(Math.random() * 3), clouds = [];
      const cloud = (row, f) => { const e = document.createElement('i'); e.className = 'cl'; e.style.top = row * 33.33 + '%'; G.append(e); clouds.push([e, f]); }; // columns are 25% wide; the satellite is over column q at time (q + .5) / 4
      const drift = round > 1 ? 1 : 0; cloud(r, k => c + (k - (c + .5) / 4) * 4 * .35 * (drift ? -1 : 1)); if (round) cloud((r + 1) % 3, k => 3.2 - 2.2 * k * 1.9 + (k > .5 ? -(k - .5) * 3 : 0)); if (round > 1) cloud((r + 2) % 3, k => -1.1 + (k > .62 ? (k - .62) * 6 : 0));
      const seen = B.map(() => 0); await tween(T, k => { line.style.left = k * 100 + '%'; clouds.forEach(([e, f]) => { e.style.left = f(k) * 25 + '%'; }); }); clouds.forEach(([e]) => e.remove()); line.hidden = true; B.forEach(b => { b.textContent = '0'; b.disabled = false; }); $('cl').textContent = 'Which zero was never seen?';
      const at = await new Promise(d => B.forEach((b, i) => b.onclick = () => d(i))); B.forEach(b => b.disabled = true); const ok = at == r * 4 + c; B[r * 4 + c].textContent = '?'; B[r * 4 + c].classList.add('hole'); $('cl').textContent = ok ? 'Not observed. Good eyes.' : 'That one was a real zero. It was the "?"'; sfx(ok ? 'ok' : 'no'); if (ok) { round++; await this.hit(m0 * (1 - round / 3 * .7)); } await wait(1100); shut(); }
  }
}
export class Natuna extends Arena {
  constructor() {
    super(26, pet('orbitern', 104, 72, 23), foe('gelapung', 168, 132, 27), ['Gelapung', 'Dark, and afloat', 'Fog left'], true); this.by = 1.1; this.tint = { v: 0 };
    this.crew = [['sortie', 96, 96, 5], ['timbangi', 104, 96, 5], ['metamoria', 136, 104, 4], ['d_sigapi', 80, 80, 1], ['d_weevo', 80, 80, 1], ['d_moogas', 80, 80, 1], ['d_nimbowl', 80, 80, 1]].map(([n, w, h, c]) => { const s = new Sprite(n, w, h, c, 1, { px: 34, tilt: -.08 }); s.visible = false; this.scene.add(s); return s; });
    this.boat = new Sprite('boat', 56, 44, 2, 1, { px: 17, tilt: -.08 }).cell(1, 0); this.boat.visible = false; this.scene.add(this.boat); this.extra.push(t => { this.boat.position.set(this.fx, Math.sin(t * 1.3) * .1 - .1, this.fz); this.crew.forEach((s, i) => { if (s.visible && s.cols > 1) s.cell(Math.floor(t * 5 + i) % 4, 0); }); });
  }
  async run() {
    const me = this.me; await this.open(['', 'The water went quiet. Gelapung is here. It has been here the whole time.'], [me, 'Some ships stop saying where they are. That does not make them guilty. It makes them unknown. This is Orbitern. Its job is to look.', 'heart']);
    const n = await this.sea(); await this.hit(.62); await say(me, `${n} of 9. In my model, the full constellation finds 78 percent of quiet ships within three hours. If a ship turns everything off, only 12.`, 'heart', n >= 7 ? 1 : 0); await say('Gelapung', '"Then tell me their names."', 'gelapung');
    const p = await this.pick('It wants names. What do we answer?', 'Name every one of them.', 'Say only what we saw.');
    await say('', p ? 'A position, a time, a rough size. No flag, no name. It is less than people want to hear.' : 'Orbitern has a position, a time and a rough size. It does not have a name. It refuses to make one up.');
    const a = await this.catIn(p, this.tall ? 0 : -.8), b = await this.catIn(1 - p, this.tall ? -1.9 : 1.7); await say('', 'Two cats walked down the pier. Ideya wants every ship found. Nyata wants every word checked. They are staring at the same screen.'); await say(me, 'They were never arguing. One of them picks where we go, and the other one checks where we are.', 'heart', 2); this.catOut(a); this.catOut(b); tween(400, k => this.zoom *= 1 - k);
    await this.friends(); await this.dawn(); return p;
  }
  // The sea: four wide radio passes, two narrow radar passes, nine ships, two of them completely silent.
  async sea() {
    await say('', 'Six passes. Radio is wide, but a ship has to make some noise. Radar is narrow, and sees metal whether it talks or not.');
    const W = 320, H = 170, ships = []; while (ships.length < 9) { const s = { x: 16 + Math.random() * (W - 32), y: 18 + Math.random() * (H - 34), v: (Math.random() - .5) * 2, mute: ships.length > 6, got: 0 }; if (ships.every(o => Math.hypot(o.x - s.x, o.y - s.y) > 26)) ships.push(s); }
    const P = panel(`<header><b id="sn">0 of 9 found</b><small id="sp"></small></header><canvas width="${W}" height="${H}" tabindex="0" aria-label="Sea map. Arrow keys move the pass, Enter flies it."></canvas><div class="tools"><button data-m="0"></button><button data-m="1"></button><button class="btn go" hidden>Done</button></div>`), cv = P.querySelector('canvas'), g = cv.getContext('2d'), B = [...P.querySelectorAll('.tools button')], left = [4, 2], WID = [76, 34]; let mode = 0, cx = 160, fly = null, on = true, got = 0, hint = 'Tap the sea to choose where to fly'; const tracks = [];
    const up = () => { B[0].textContent = `Radio, ${left[0]} left`; B[1].textContent = `Radar, ${left[1]} left`; [0, 1].forEach(i => { B[i].disabled = !left[i]; B[i].setAttribute('aria-pressed', mode == i); }); $('sn').textContent = `${got} of 9 found`; $('sp').textContent = hint; B[2].hidden = left[0] + left[1] > 0 && got < 9; };
    const inBand = (s, x, w) => Math.abs(s.x - (x + (s.y - H / 2) * .18)) < w / 2;
    const band = (x, w, y1) => { g.beginPath(); const f = (o, y) => [x + o + (y - H / 2) * .18, y]; g.moveTo(...f(-w / 2, 0)); g.lineTo(...f(w / 2, 0)); g.lineTo(...f(w / 2, y1)); g.lineTo(...f(-w / 2, y1)); g.closePath(); g.fill(); };
    const go = () => { if (fly || !left[mode]) return; left[mode]--; fly = { x: cx, m: mode, t: 0 }; sfx('talk'); hint = mode ? 'Radar pass' : 'Radio pass'; up(); };
    const land = () => { const f = fly; fly = null; tracks.push(f); let k = 0; for (const s of ships) if (inBand(s, f.x, WID[f.m]) && (f.m || !s.mute) && !s.got) { s.got = 1 + f.m; k++; } got += k; sfx(k ? 'ok' : 'no'); hint = k ? `${k} new` : f.m ? 'Empty water. That is an answer too.' : 'Silence.'; if (!left[mode] && left[1 - mode]) mode = 1 - mode; up(); };
    let last = performance.now(); const draw = t => { if (!on) return; const dt = Math.min(.05, (t - last) / 1000); last = t; g.fillStyle = '#0d1a33'; g.fillRect(0, 0, W, H); g.fillStyle = '#16294a'; for (let i = 0; i < 60; i++) g.fillRect((i * 83 + Math.sin(t / 900 + i) * 3) % W | 0, i * 47 % H, 9, 1); g.fillStyle = '#4f94e41c'; for (const f of tracks) band(f.x, WID[f.m], H);
      if (fly) { fly.t += dt / (calm ? .3 : .8); g.fillStyle = fly.m ? '#ffd45e55' : '#7ad6c355'; band(fly.x, WID[fly.m], H * Math.min(1, fly.t)); const y = H * Math.min(1, fly.t), x = fly.x + (y - H / 2) * .18; g.fillStyle = '#fff'; g.fillRect(x - 3, y - 3, 7, 7); g.fillStyle = '#5870bd'; g.fillRect(x - 13, y - 2, 9, 5); g.fillRect(x + 5, y - 2, 9, 5); if (fly.t >= 1) land(); } else if (left[mode]) { g.fillStyle = mode ? '#ffd45e30' : '#7ad6c330'; band(cx, WID[mode], H); }
      for (const s of ships) { s.x += s.v * dt; if (!s.got) continue; const x = Math.round(s.x), y = Math.round(s.y); g.strokeStyle = s.got == 1 ? '#7ad6c3' : '#ffd45e'; g.strokeRect(x - 8.5, y - 7.5, 17, 14); g.fillStyle = '#eef1f7'; g.fillRect(x - 5, y, 10, 3); g.fillRect(x - 2, y - 3, 4, 3); } requestAnimationFrame(draw); };
    up(); requestAnimationFrame(draw); const at = e => { const r = cv.getBoundingClientRect(); cx = Math.max(12, Math.min(W - 12, (e.clientX - r.left) / r.width * W)); }; cv.onpointermove = e => { if (!fly && e.pointerType == 'mouse') at(e); }; cv.onclick = e => { if (fly) return; at(e); go(); };
    const key = e => { const d = { ArrowLeft: -12, ArrowRight: 12 }[e.key]; if (d) { cx = Math.max(12, Math.min(W - 12, cx + d)); e.preventDefault(); e.stopPropagation(); } else if ([' ', 'Enter'].includes(e.key) && !e.repeat && e.target.tagName != 'BUTTON') { e.preventDefault(); e.stopPropagation(); go(); } }; addEventListener('keydown', key, true); B[0].onclick = () => { mode = 0; up(); }; B[1].onclick = () => { mode = 1; up(); };
    await new Promise(r => B[2].onclick = r); on = false; removeEventListener('keydown', key, true); shut(); return got;
  }
  async friends() {
    const n = this.crew.length, tall = this.tall; await say('', 'Then somebody rolled up behind us. And somebody else. Everyone you met since 2023.');
    await Promise.all(this.crew.map(async (s, i) => { await wait(i * 130); const x = tall ? -2 + (i % 4) * 1.32 : -4.9 + i * 1.62, z = tall ? 7.4 + (i > 3) * 2.6 : 2.9 + (i % 2) * .6; s.visible = true; s.scale.setScalar(tall ? .7 : .72); s.home = [x, z]; await this.arc(s, -14, 1, z, x, 0, z, 1.4, 700); sfx('talk'); }));
    const go = async (L, line, v) => { await say('', line); for (const i of L) { const s = this.crew[i], [x, z] = s.home; await this.arc(s, x, 0, z, this.fx - 1, 1.6, this.fz + 1.4, 1.2, 260); sfx('hit'); tween(200, k => this.shake = (1 - k) * .25); this.arc(s, this.fx - 1, 1.6, this.fz + 1.4, x, 0, z, 1, 320); await wait(120); } await this.hit(v); };
    await go([0, 1], 'Sortie sorted the echoes. Timbangi weighed how sure we were.', .46); await go([2, 3], 'Metamoria explained why. Sigapi checked who was talking.', .32); await go([4, 5, 6], 'Weevo and Moogas kept the lights on. Nimbowl marked every place we could not see.', .18);
  }
  async dawn() { this.glee = true; sfx('win'); await say('', 'Orbitern came over the horizon one more time.'); document.querySelector('.foe .bar i').style.width = 0; await tween(1300, k => { dawn(this.scene, this.sun, k); this.mess = .18 - .63 * ease(k); }); this.foe.visible = false; this.boat.visible = true; this.boat.scale.setScalar(this.tall ? .8 : 1); await say('', 'Under all that dark there was a boat. Maybe its radio broke. Maybe not. Nobody knows yet, but now somebody knows where to ask.'); }
}
