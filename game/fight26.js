// 2026: nine problems on land, one at sea. Every number here is the one in the CV.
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
const DIR = [[1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1], [0, -1], [1, -1]];
export class Sky extends Arena {
  constructor() { super(26, pet('jeradar', 88, 108, 25), foe('nyasarrow', 100, 108, 21), ['Nyasarrow', 'You have arrived', 'Confidence left']); }
  async run() {
    const me = this.me; await this.open(['', 'Nyasarrow is pointing at something. It is always pointing at something.'], [me, 'This is Jeradar, a giraffe with a radar. "Nyasar" is what happens when you are lost and still walking fast. Jeradar just looks.', 'heart', 1]); await this.guide();
    const p = await this.pick('GPS went bad near Jakarta on at least 17 days. Everyone asks who did it. What do we publish?', 'A name. People deserve an answer.', 'What the aircraft said, and nothing more.'); this.now = await this.catIn(p);
    if (!p) { await say('Ideya', 'Ideya made a list of suspects. The moon is on it. So is Nyata.', 'ideya'); await say(me, 'I want to know too. But this data says when, and how bad. It does not say who.', 'heart', 2); } else { await say('Nyata', 'Nyata crossed out four sentences. The page got better.', 'nyata'); await say(me, 'What is left is enough. On the worst morning, 148 of 230 airliners said their GPS was poor. A week earlier, one did.', 'heart', 1); }
    await say(me, 'And the landings took about as long as usual. It is a boring answer. I checked it twice, because it was boring.', 'heart'); close(this); this.glee = true; sfx('win'); await this.hit(.1); await say('', 'Nyasarrow spun around once and pointed at itself. "You are here." For the first time, it was right.'); return p;
  }
  // One radar sweep is one step. The runway takes an aircraft that comes in from the right, near the dashed line.
  async guide() {
    await say('', 'Jakarta, 8 April. The white aircraft is where the radar saw it. The red one is where GPS says it is. Bring the white one to the runway from the right.');
    const C = 32, W = 10, H = 6, RY = 3, m0 = this.mess, START = [[8, 1, 4], [5, 5, 0]], JOKE = ['"Turn around. You have arrived."', '"Recalculating. Recalculating."', '"Your destination is on the left. All of it."', '"In 200 metres, become a boat."', '"Trust me. I am a satellite."'];
    for (let n = 0; n < START.length;) {
      let [x, y, d] = START[n], ox = 0, oy = 0, step = 0, px = x, py = y, k = 1, on = true, hot = null; const past = [];
      const P = panel(`<header><b>Aircraft ${n + 1} of ${START.length}</b><small id="nj">${JOKE[0]}</small></header><canvas width="${W * C}" height="${H * C}" aria-label="Radar map. Use the three buttons to turn the aircraft."></canvas><div class="tools t3"><button data-t="-1">Turn left</button><button data-t="0">Straight on</button><button data-t="1">Turn right</button></div>`), g = P.querySelector('canvas').getContext('2d'), B = [...P.querySelectorAll('.tools button')], cx = v => v * C + C / 2;
      const plane = (X, Y, dir, col, s = 1) => { g.save(); g.translate(X, Y); g.rotate(dir * Math.PI / 4); g.fillStyle = col; g.fillRect(-9 * s, -2 * s, 19 * s, 4 * s); g.fillRect(-2 * s, -10 * s, 5 * s, 20 * s); g.fillRect(-9 * s, -5 * s, 3 * s, 10 * s); g.restore(); };
      let t0 = performance.now(); const draw = t => {
        if (!on) return; g.fillStyle = '#0d1a33'; g.fillRect(0, 0, W * C, H * C); g.strokeStyle = '#1b3056'; g.lineWidth = 1; g.beginPath(); for (let i = 1; i < W; i++) { g.moveTo(i * C + .5, 0); g.lineTo(i * C + .5, H * C); } for (let i = 1; i < H; i++) { g.moveTo(0, i * C + .5); g.lineTo(W * C, i * C + .5); } g.stroke();
        const a = (t - t0) / 1100; g.fillStyle = '#7ad6c322'; g.beginPath(); g.moveTo(cx(0), cx(RY)); g.arc(cx(0), cx(RY), 420, a - .5, a); g.fill();
        g.fillStyle = '#7ad6c330'; g.beginPath(); g.moveTo(cx(1) - 8, cx(RY)); g.lineTo(cx(4), cx(RY) - 40); g.lineTo(cx(4), cx(RY) + 40); g.fill(); g.strokeStyle = '#eef1f7'; g.setLineDash([5, 5]); g.beginPath(); g.moveTo(cx(1), cx(RY)); g.lineTo(cx(4), cx(RY)); g.stroke(); g.setLineDash([]); g.fillStyle = '#eef1f7'; g.fillRect(cx(0) - 12, cx(RY) - 4, 30, 8); g.fillStyle = '#0d1a33'; for (let i = 0; i < 4; i++) g.fillRect(cx(0) - 9 + i * 7, cx(RY) - 1, 4, 2);
        past.forEach(([X, Y], i) => { g.fillStyle = '#7ad6c3'; g.globalAlpha = .25 + .5 * i / past.length; g.fillRect(cx(X) - 2, cx(Y) - 2, 4, 4); }); g.globalAlpha = 1;
        if (k >= 1) [-1, 0, 1].forEach(v => { const q = DIR[(d + v + 8) % 8]; g.fillStyle = hot === v ? '#ffd45e' : '#ffd45e66'; g.fillRect(cx(x + q[0]) - 3, cx(y + q[1]) - 3, 7, 7); });
        const X = cx(px + (x - px) * k), Y = cx(py + (y - py) * k); if (step) { g.globalAlpha = .55 + .25 * Math.sin(t / 130); plane(Math.max(14, Math.min(W * C - 14, X + ox)), Math.max(14, Math.min(H * C - 14, Y + oy)), d + step, '#e86a4e'); g.globalAlpha = 1; } plane(X, Y, d, '#fff'); requestAnimationFrame(draw); }; requestAnimationFrame(draw);
      B.forEach(b => { b.onpointerenter = b.onfocus = () => hot = +b.dataset.t; b.onpointerleave = b.onblur = () => hot = null; }); let landed = false;
      while (!landed) {
        const v = await new Promise(r => { const key = e => { const q = { ArrowLeft: -1, ArrowUp: 0, ArrowRight: 1 }[e.key]; if (q === undefined || e.repeat) return; e.preventDefault(); e.stopPropagation(); end(q); }, end = q => { removeEventListener('keydown', key, true); B.forEach(b => b.onclick = null); r(q); }; addEventListener('keydown', key, true); B.forEach(b => b.onclick = () => end(+b.dataset.t)); });
        d = (d + v + 8) % 8; past.push([x, y]); if (past.length > 7) past.shift(); px = x; py = y; x += DIR[d][0]; y += DIR[d][1]; step++; sfx('talk'); const fx = ox, fy = oy, gx = Math.sin(step * 2.3 + n) * Math.min(70, 16 + step * 11), gy = Math.cos(step * 1.7 + n) * Math.min(52, 12 + step * 9); await tween(calm ? 80 : 420, q => { k = q; ox = fx + (gx - fx) * q; oy = fy + (gy - fy) * q; }); $('nj').textContent = JOKE[step % JOKE.length];
        if (y == RY && x <= 3 && x >= 1 && DIR[d][0] < 0) landed = true;
        else if (x < 1 || x >= W || y < 0 || y >= H) { sfx('no'); $('nj').textContent = 'It flew off the map. Jeradar called it back.'; await wait(1100); [x, y, d] = START[n]; px = x; py = y; ox = oy = step = 0; past.length = 0; }
      }
      sfx('ok'); B.forEach(b => b.disabled = true); $('nj').textContent = 'Down. Nobody asked the red one.'; past.push([x, y]); px = x; py = y; x = 0; y = RY; d = 4; await tween(500, q => { k = q; }); on = false; shut(); n++; await this.hit(m0 * (1 - n / START.length * .55));
    }
  }
}
// Check-in without a computer: a person, a name, a paper list.
const DESK = [
  ['Wayan S.', 'Singapore', '"I am Wayan. Half the line is Wayan."', [['Wayan S.', 'Singapore', '14C'], ['Wayan S.', 'Sydney', '14C'], ['Wayan A.', 'Singapore', '9A']], 0],
  ['Olivia B.', 'Perth', '"I have been here since breakfast. Yesterday\'s."', [['Olivia P.', 'Perth', '3F'], ['Oliver B.', 'Perth', '22D'], ['Olivia B.', 'Perth', '22E']], 2],
  ['Made K.', 'Tokyo', '"My bag is 23 kilos. Please do not lift it."', [['Made K.', 'Tokyo', '31A'], ['Made K.', 'Taipei', '31A'], ['Mads K.', 'Tokyo', '8C']], 0],
  ['Kenji T.', 'Osaka', '"The machine said hello, then it went to sleep."', [['Kenta J.', 'Osaka', '17B'], ['Kenji T.', 'Osaka', '40H'], ['Kenji T.', 'Seoul', '40H']], 1],
  ['Ketut R.', 'Jakarta', '"I am not in a hurry. My wife is."', [['Ketut R.', 'Surabaya', '6D'], ['Ketut B.', 'Jakarta', '6D'], ['Ketut R.', 'Jakarta', '12F']], 2]];
export class Desk extends Arena {
  constructor() { super(26, pet('jalist', 84, 88, 21), foe('antreptil', 112, 108, 25), ['Antreptil', 'Grows from the back', 'Metres left']); }
  async run() {
    const me = this.me; await this.open(['', 'Antreptil is in the check-in hall. The other end of Antreptil is in the car park.'], [me, 'This is Jalist, a Bali starling with a list. "Antre" means to queue. In September 2025 an attack took down check-in at airports in Europe. I asked what that would do to Bali.', 'heart', 1]);
    const p = await this.pick('Every screen is dark, and the team can start one thing an hour. What goes first?', 'Fix the system. Then nobody has to wait.', 'Copies of the passenger list, today, on paper.'); this.now = await this.catIn(p);
    if (!p) { await say('Ideya', 'Ideya is waiting for the system to come back. She has brought a cushion.', 'ideya'); await say(me, 'Somebody should fix it, yes. It took Brussels days. So what do we do at the desk in the meantime?', 'heart', 2); } else { await say('Nyata', 'Nyata sat on the list. It is now the safest list in the building.', 'nyata'); await say(me, 'In my model that is the best first move in 59 of 60 runs.', 'heart', 1); }
    close(this); await this.desk(); this.glee = true; sfx('win'); this.bar(.06); await say(me, 'If nobody acts, a typical flight leaves 1 hour 49 late. With the list, 28 minutes. Paper is not exciting. That is why it still works.', 'heart', 1); await say('', 'Antreptil got its boarding pass. It is in the last row, and also in every row before it.'); return p;
  }
  async desk() {
    await say('', 'Find each passenger on the list. Name and city both have to match.'); const N = DESK.length, m0 = this.mess;
    for (let i = 0; i < N; i++) { const [n, c, q, L, ok] = DESK[i]; let note = q;
      for (; ;) { const P = panel(`<header><b>${n} to ${c}</b><small>${i + 1} of ${N}</small></header><p>${note}</p><div class="list">${L.map(([a, b, s]) => `<button><b>${a}</b><span>${b}</span><small>${s}</small></button>`).join('')}</div>`), k = await new Promise(r => P.querySelectorAll('button').forEach((b, j) => b.onclick = () => r(j))); shut();
        if (k == ok) { sfx('ok'); await this.hit(m0 * (1 - (i + 1) / N * .85)); break; } sfx('no'); note = L[k][0] == n ? `Right name, wrong city. ${L[k][1]} is lovely, but no.` : `That is ${L[k][0]} They would like their seat back.`; } }
  }
}
// One thousand simulated falls of a dead rocket stage, counted per half hour from 14:30, 18 October 2026. The last bar is everything after 01:00.
const FALL = [10, 12, 133, 120, 31, 136, 107, 36, 82, 67, 21, 49, 33, 20, 26, 18, 9, 15, 12, 6, 8, 49], clock = i => i > 20 ? 'much later' : `${String((14 + (i + 1 >> 1)) % 24).padStart(2, '0')}:${i % 2 ? '00' : '30'}`;
export class Watch extends Arena {
  constructor() { super(26, pet('tarsiaga', 84, 94, 22), foe('puingpong', 112, 112, 23), ['Puingpong', 'Lands when it lands', 'Height left']); }
  async run() {
    const me = this.me; await this.open(['', 'Puingpong is a piece of rocket. It has been falling since Wednesday. It is not in a hurry.'], [me, 'This is Tarsiaga, a tarsier on night duty. "Puing" means debris, and the rest is how it treats a forecast. In October 2026 a real one came down near Sampit, in Borneo.', 'heart', 1]);
    const p = await this.pick('Everyone wants to know when it lands. The forecast says 15:37, give or take an hour. What do we tell them?', 'One time. People need something to plan with.', 'A window, and how sure we are of it.'); this.now = await this.catIn(p);
    if (!p) { await say('Ideya', 'Ideya told everyone 15:37. At 15:38 everyone called Ideya.', 'ideya'); await say(me, 'She is right that people need something to hold. So we give them a window they can hold.', 'heart', 1); } else { await say('Nyata', 'Nyata said "some time today". It is the longest speech he has given this year.', 'nyata'); await say(me, 'Good, and we can do better than "today". Let us make it as short as we honestly can.', 'heart', 1); }
    close(this); await this.window(); this.glee = true; sfx('win'); this.bar(.06); await say(me, 'It fell at 17:33, two hours after the forecast. In my thousand simulated falls, one landed within 50 kilometres of Sampit. That was the one we got.', 'heart', 2); await say('', 'Puingpong is on the ground. It says it meant to do that.'); return p;
  }
  // The shortest window that still holds eight falls in ten, three times, as the falls that did not happen drop out.
  async window() {
    await say('', 'Each bar is half an hour of simulated falls. Set a window that holds at least 8 in 10 of them. Keep it short, or nobody will read it.'); const R = [[0, '14:30. Nothing has fallen.'], [4, '16:30. Still up there.'], [6, '17:30. Tarsiaga has not blinked.']], N = FALL.length, m0 = this.mess;
    for (let i = 0; i < R.length; i++) { const [from, head] = R[i], F = FALL.map((v, k) => k < from ? 0 : v), all = F.reduce((a, b) => a + b), sum = (a, b) => F.slice(a, b + 1).reduce((x, y) => x + y, 0) / all; let best = N; for (let a = from; a < N; a++) for (let b = a; b < N; b++) if (sum(a, b) >= .8) { best = Math.min(best, b - a + 1); break; }
      let a = from, b = from + 1; const P = panel(`<header><b>${head}</b><small>round ${i + 1} of ${R.length}</small></header><div class="falls">${F.map((v, k) => `<i style="height:${v / 136 * 100}%"${k < from ? ' class="past"' : ''}></i>`).join('')}</div><div class="span"><label>From<input type="range" min="${from}" max="${N - 1}" value="${a}"></label><label>To<input type="range" min="${from}" max="${N - 1}" value="${b}"></label></div><p id="wn"></p><button class="btn go">Tell everyone</button>`), I = [...P.querySelectorAll('input')], bars = [...P.querySelectorAll('.falls i')], n = $('wn');
      const up = () => { a = +I[0].value; b = +I[1].value; bars.forEach((e, k) => e.classList.toggle('in', k >= a && k <= b)); I[0].setAttribute('aria-valuetext', clock(a)); I[1].setAttribute('aria-valuetext', clock(b + 1)); n.textContent = `${clock(a)} to ${clock(b + 1)}: ${(sum(a, b) * 10).toFixed(1)} in 10 falls`; };
      I[0].oninput = () => { if (+I[0].value > +I[1].value) I[1].value = I[0].value; up(); sfx('talk'); }; I[1].oninput = () => { if (+I[1].value < +I[0].value) I[0].value = I[1].value; up(); sfx('talk'); }; up();
      await new Promise(done => P.querySelector('.go').onclick = () => { const c = sum(a, b), w = b - a + 1; if (c < .8) { sfx('no'); n.textContent = `Only ${(c * 10).toFixed(1)} in 10. Puingpong would love that window. Make it wider.`; } else if (w > best + 2) { sfx('no'); n.textContent = `True, but ${w / 2} hours long. The newsreader fell asleep. ${best / 2} is possible.`; } else done(); }); shut(); sfx('ok'); await this.hit(m0 * (1 - (i + 1) / R.length * .85)); await say('', ['Honest, and short enough to print. Then the clock moved, and some of those falls did not happen.', 'The window got a new shape. Every hour it stays up is also information.', 'Eight in ten. You also just said, out loud, that two in ten will surprise you.'][i]); }
  }
}
// Three parts of an amphibian against a full gust. Each step: label, share of its strength used at ultimate load, added kilograms. Floats: pairs of flooded compartments that tip it over.
const PARTS = [
  ['The wing', 'Plate thickness, against the finished study', [['82%', 123, 0], ['88%', 109, 23], ['94%', 97, 46], ['100%', 87, 69], ['106%', 78, 92], ['112%', 71, 115]], 'The wing bent, thought about it, and came back.'],
  ['The tailplane', 'Plate thickness', [['1.4 mm', 207, 0], ['1.6 mm', 138, 9], ['1.8 mm', 109, 18], ['2.0 mm', 89, 26], ['2.2 mm', 75, 35], ['2.4 mm', 65, 44]], 'The tail held on. It is small, and it was the last thing I checked.'],
  ['The floats', 'Watertight compartments in each float, two of them flooded', [['4', 6, 0, 6], ['6', 7, 12, 15], ['8', 5, 24, 28], ['10', 3, 36, 45], ['10 and foam', 0, 80, 45]], 'Two compartments full of sea, and it is still the right way up.']];
export class Gust extends Arena {
  constructor() { super(26, pet('komodock', 96, 92, 22), foe('anginjak', 112, 112, 23), ['Anginjak', 'Steps on whatever is highest', 'Wind left']); }
  async run() {
    const me = this.me; await this.open(['', 'Anginjak came in over the sea. It wiped its foot first. Then it stepped on the airport.'], [me, 'This is Komodock, a Komodo dragon with two floats and a rivet gun. "Angin" is wind, "injak" is to step on something. I put an amphibious aircraft for Labuan Bajo through the rules for small aircraft, and this was the worst day it had.', 'heart', 1]);
    const p = await this.pick('A gust this strong may never come. How strong do we build?', 'Strong enough for anything.', 'As strong as the rule asks, and still light enough to fly.'); this.now = await this.catIn(p);
    if (!p) { await say('Ideya', 'Ideya built an aircraft that survives anything. It has survived the runway for three days now.', 'ideya'); await say(me, 'Every kilo of plate is a kilo of passenger. So we find the point where it holds, and stop there.', 'heart', 1); } else { await say('Nyata', 'Nyata weighed every rivet. Then he sat on the scale, and we had to start again.', 'nyata'); await say(me, 'Right. Thick enough to hold, and not one step more without a reason.', 'heart', 1); }
    close(this); await this.shop(); this.glee = true; sfx('win'); this.bar(.06); await say(me, 'In my study the wing kept one more step than it needed here, because metal also gets tired. The tail failed on the first drawing, and I only saw it late. That one is on the first page of the report.', 'heart', 2); await say('', 'Anginjak ran out of wind. It took its boot off and sat down. Nice foot.'); return p;
  }
  // The lightest step that holds, for each part. The aircraft is drawn from behind.
  async shop() {
    await say('', 'Three parts. Pick a step, then let Anginjak blow. It has to hold, and it should not be heavier than it needs to be.'); const m0 = this.mess, N = PARTS.length;
    for (let i = 0; i < N; i++) { const [name, what, S, bye] = PARTS[i], sea = i == 2, best = S.findIndex(s => sea ? !s[1] : s[1] <= 100); let k = 0, t0 = performance.now(), blow = 0, bend = 0, broke = false, on = true;
      const P = panel(`<header><b>${name}</b><small>${i + 1} of ${N}</small></header><canvas width="320" height="150" aria-label="The aircraft seen from behind"></canvas><div class="span"><label style="grid-column:1/-1">${what}<input type="range" min="0" max="${S.length - 1}" value="0"></label></div><p id="gn"></p><button class="btn go">Let it blow</button>`), g = P.querySelector('canvas').getContext('2d'), I = P.querySelector('input'), G = P.querySelector('.go'), n = $('gn');
      const up = () => { k = +I.value; broke = false; I.setAttribute('aria-valuetext', S[k][0]); n.textContent = `${S[k][0]}${sea ? ' compartments' : ''}, ${S[k][2] ? `${S[k][2]} kg heavier` : 'as light as it gets'}`; }; I.oninput = () => { up(); sfx('talk'); }; up();
      const px = (x, y, w, h, c) => { g.fillStyle = c; g.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h)); };
      const span = (s, x0, y0, half, th, load, snap) => { const b = load * half * .34; for (let j = 0; j < half; j += 2) { const q = j / half; let x = x0 + s * j, y = y0 - b * q * q; if (snap && q > .48) y = y0 - b * .23 + (q - .48) * half * .9 + snap * 46; const hot = Math.max(0, 1 - q) * load; px(x, y, 2, th, '#dfe5f2'); px(x, y + th - 1, 2, 1, hot > .55 ? '#ff6b5e' : '#8790aa'); } };
      const paint = t => { if (!on) return; const T = (t - t0) / 1000, use = S[k][1], hold = sea ? !use : use <= 100, L = blow * (1 + Math.sin(T * 21) * .06), snap = broke ? Math.min(1, (t - broke) / 500) : 0; g.fillStyle = '#0d1a33'; g.fillRect(0, 0, 320, 150);
        for (let j = 0; j < 26; j++) { const v = 26 + 230 * blow, x = 320 - (T * v * (.6 + j % 5 * .14) + j * 71) % 360, y = (j * 37) % 118; px(x, y, 6 + blow * 22, 1, blow > .3 ? '#a9cbe8' : '#2c4478'); }
        const wet = sea ? 108 : 132; g.save(); const cx = 160, cy = sea ? 74 : 72 - L * 6; g.translate(cx, cy); if (sea) g.rotate(L * (hold ? .13 : .13 + snap * 1.5)); if (sea && !hold) g.translate(0, snap * 16); g.translate(-cx, -cy);
        const wing = i == 0 ? L * (use / 100) * .8 : L * .3, tail = i == 1 ? L * (use / 100) * .85 : L * .2;
        px(cx - 1, cy - 44, 3, 40, '#b7c0d8'); for (const s of [-1, 1]) { span(s, cx + (s > 0 ? 2 : -2), cy - 33, 34, 3, tail, i == 1 && s > 0 ? snap : 0); span(s, cx + s * 8, cy - 9, 118, 4, wing, i == 0 && s > 0 ? snap : 0); px(cx + s * 38 - 5, cy - 9 - wing * 4, 10, 11, '#8790aa'); px(cx + s * 38 - 1, cy - 20 - wing * 4, 2, 32, '#5c6380'); px(cx + s * 26 - 7, cy + 24, 14, 11, '#b7c0d8'); px(cx + s * 26 - 7, cy + 31, 14, 2, '#1a5cac'); g.strokeStyle = '#8790aa'; g.beginPath(); g.moveTo(cx + s * 7, cy + 7); g.lineTo(cx + s * 26, cy + 25); g.stroke(); }
        g.fillStyle = '#dfe5f2'; g.beginPath(); g.ellipse(cx, cy, 12, 13, 0, 0, 7); g.fill(); g.fillStyle = '#8790aa'; g.beginPath(); g.ellipse(cx, cy + 5, 11, 7, 0, 0, 7); g.fill(); g.restore();
        if (sea) { g.fillStyle = '#1f6f93e6'; g.fillRect(0, wet, 320, 150 - wet); for (let j = 0; j < 20; j++) px(j * 17 + Math.sin(T * 2 + j) * 4, wet + 4 + j % 4 * 8, 8, 1, '#7ad6c3'); }
        requestAnimationFrame(paint); }; requestAnimationFrame(paint);
      await new Promise(done => G.onclick = async () => { G.disabled = I.disabled = true; const use = S[k][1], hold = sea ? !use : use <= 100; sfx('hit'); n.textContent = 'Anginjak takes a breath.'; await tween(calm ? 200 : 900, q => blow = ease(q)); if (!hold) { broke = performance.now(); sfx('no'); } await wait(calm ? 200 : 700); const b1 = blow; tween(500, q => { if (!broke) blow = b1 * (1 - q); });
        if (!hold) n.textContent = sea ? `Over it goes. ${use} of the ${S[k][3]} ways to flood two compartments tip it. ${k == 3 ? 'So close. What floats and is not a wall?' : 'More walls.'}` : `Snapped. It needed ${use}% of the strength it has. Thicker.`; else if (k > best + 1) { sfx('no'); n.textContent = `It held. It is also ${S[k][2] - S[best][2]} kg heavier than it needs to be. Somebody's luggage is staying home.`; } else { done(); return; } G.disabled = I.disabled = false; });
      sfx('ok'); await wait(500); on = false; shut(); await this.hit(m0 * (1 - (i + 1) / N * .85)); await say('', bye); }
  }
}
// Each crossing: [name, radius to stay out of, growth of that radius a second, paths the other one may take [x, y, heading, speed, turn], question, bye]
const RAD = Math.PI / 180, OWN = 17, FLY = 9, CROSS = [
  ['It comes head on', 36, 0, [[160, -14, 180, 20, 0]], 'The dashed line is where it is going. Turn the drone, but not more than you need.', 'Clear. Helicuek changed the song.'],
  ['It may turn', 34, 0, [[300, 34, 236, 21, 0], [300, 34, 236, 21, 24], [300, 34, 236, 21, -24]], 'Straight on, this one misses you. Helicopters do not always go straight on. Stay clear of all three lines.', 'It did turn. You were already somewhere else.'],
  ['The radar went quiet', 26, 2.2, [[70, 196, 27, 31, 0]], 'It was behind you a moment ago. Now there is nothing on the screen. That does not mean there is nothing.', 'You kept flying around something you could not see. That is the hard part, and it is where I made the most mistakes.']];
const own = (a, t) => { const w = 60 * Math.sign(a), T = a ? Math.min(t, a / w) : t, k = OWN / (w * RAD || 1), r = t - T, x = a ? 160 + k * (1 - Math.cos(w * T * RAD)) : 160, y = a ? 150 - k * Math.sin(w * T * RAD) : 150 - OWN * T; return [x + OWN * r * Math.sin(a * RAD), y - OWN * r * Math.cos(a * RAD)]; };
const other = ([x, y, h, v, w], t) => { const go = (d, g) => { x += d * Math.sin(g * RAD); y -= d * Math.cos(g * RAD); }, q = Math.max(0, Math.min(t - 1.5, 2)); go(v * Math.min(t, 1.5), h); for (let i = 0; i < 20; i++) go(v * q / 20, h + w * q * (i + .5) / 20); go(v * Math.max(0, t - 3.5), h + w * q); return [x, y, h + w * q]; };
const gap = (c, k, a, T = FLY) => { let m = 1e9; for (let t = 0; t <= T; t += .1) { const [x, y] = own(a, t), [u, w] = other(c[3][k], t); m = Math.min(m, Math.hypot(x - u, y - w) - c[1] - c[2] * t); } return m; };
const worst = (c, a) => c[3].map((_, k) => [gap(c, k, a), k]).sort((p, q) => p[0] - q[0])[0];
export class Crossing extends Arena {
  constructor() { super(26, pet('biloop', 104, 96, 22), foe('helicuek', 120, 112, 23), ['Helicuek', 'Has not looked up since Tuesday', 'Too close']); }
  async run() {
    const me = this.me; await this.open(['', 'Helicuek is coming this way. It has headphones on.'], [me, 'This is Biloop. A bilou is a gibbon that lives only in Mentawai, and this one hangs under a drone with a box of blood samples. "Cuek" means not paying attention. In truth no pilot would see something this small, so the drone has to do the looking.', 'heart', 1]);
    const p = await this.pick('Its eyes reach two kilometres. What do we build?', 'Something that never misses anything.', 'Something that expects to be wrong, and still gets out of the way.'); this.now = await this.catIn(p);
    if (!p) { await say('Ideya', 'Ideya drew a drone with forty eyes. It was very safe. It could not take off.', 'ideya'); await say(me, 'Good eyes are heavy. So we make the most of two kilometres, and we plan for the moment they go dark.', 'heart', 1); } else { await say('Nyata', 'Nyata asked what happens when the radar stops. Nobody else had asked. The room went quiet, like the radar.', 'nyata'); await say(me, 'It has to remember what it saw. And it has to say that it is guessing.', 'heart', 1); }
    close(this); await this.cross(); this.glee = true; sfx('win'); this.bar(.04); await say(me, 'In my simulation, four of every hundred near collisions are still there. I left that bit of the bar on purpose. An early version also forgot a helicopter it had lost, and an AI reviewer caught that before I did.', 'heart', 2); await say('', 'Helicuek took off its headphones. "Was somebody there?" Yes. With blood samples. They arrived.'); return p;
  }
  // Seen from above, not to scale. Choose one heading that stays outside the circle on every line it may take.
  async cross() {
    await say('', 'Three crossings, seen from above. Choose a heading and let Biloop fly it. Stay out of the circle.'); const m0 = this.mess, N = CROSS.length;
    for (let i = 0; i < N; i++) { const c = CROSS[i], [name, r0, grow, paths, ask, bye] = c, ok = a => worst(c, a)[0] > 0, best = Math.min(...[...Array(25)].map((_, j) => j * 10 - 120).filter(ok).map(Math.abs)); let a = 0, t = 0, k = -1, bad = false, ring = 0, on = true;
      const P = panel(`<header><b>${name}</b><small>${i + 1} of ${N}</small></header><canvas width="320" height="190" aria-label="Map from above. The drone flies up the middle"></canvas><div class="span"><label style="grid-column:1/-1">Heading<input type="range" min="-120" max="120" step="10" value="0"></label></div><p id="cn"></p><button class="btn go">Fly it</button>`), g = P.querySelector('canvas').getContext('2d'), I = P.querySelector('input'), G = P.querySelector('.go'), n = $('cn'), word = () => a ? `${Math.abs(a)}° ${a > 0 ? 'right' : 'left'}` : 'Straight on';
      I.oninput = () => { a = +I.value; t = 0; k = -1; bad = false; I.setAttribute('aria-valuetext', word()); n.textContent = word() + '.'; sfx('talk'); }; n.textContent = ask; I.setAttribute('aria-valuetext', word());
      const line = (f, col, dash, T = FLY) => { g.strokeStyle = col; g.setLineDash(dash); g.lineWidth = 2; g.beginPath(); for (let q = 0; q <= T + .01; q += .25) { const [x, y] = f(q); q ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); g.setLineDash([]); };
      const paint = now => { if (!on) return; const T = now / 1000; g.fillStyle = '#12506b'; g.fillRect(0, 0, 320, 190); g.fillStyle = '#1b6680'; for (let j = 0; j < 46; j++) g.fillRect((j * 73) % 320 + Math.round(Math.sin(T + j) * 2), (j * 47) % 190, 9, 1);
        for (const [x, y, w, h] of [[18, 20, 46, 30], [306, 158, 40, 34]]) { g.fillStyle = '#d9c79a'; g.beginPath(); g.ellipse(x, y, w, h, .4, 0, 7); g.fill(); g.fillStyle = '#3f7a4a'; g.beginPath(); g.ellipse(x, y, w - 5, h - 5, .4, 0, 7); g.fill(); }
        const lost = i == 2, seen = lost ? .55 + .2 * Math.sin(T * 5) : 1; paths.forEach((q, j) => { if (k < 0 || j == k) line(s => other(q, s), k < 0 ? '#f6f0e3b0' : '#ff8a63', [5, 5]); }); line(s => own(a, s), '#ffd45e', [2, 4]); if (t) line(s => own(a, s), '#ffd45e', [], t);
        const [hx, hy, hh] = other(paths[Math.max(0, k)], t), R = r0 + grow * t; g.globalAlpha = seen; g.fillStyle = bad ? '#ff5a4866' : '#ffffff22'; g.strokeStyle = bad ? '#ff6b5e' : '#ffffff'; g.lineWidth = 1.5; g.beginPath(); g.arc(hx, hy, R, 0, 7); g.fill(); g.stroke();
        g.save(); g.translate(hx, hy); g.rotate(hh * RAD); g.fillStyle = '#e0524a'; g.fillRect(-4, -6, 8, 11); g.fillRect(-1, 5, 2, 9); g.fillRect(-4, 13, 8, 2); g.rotate(T * 14); g.fillStyle = '#eef5f8'; g.fillRect(-11, -1, 22, 2); g.restore(); if (lost) { g.fillStyle = '#ffffff'; g.font = 'bold 15px sans-serif'; g.fillText('?', hx + 9, hy - 9); } g.globalAlpha = 1;
        const [x, y] = own(a, t), h = Math.sign(a) * Math.min(Math.abs(a), 60 * t); if (ring) for (let j = 0; j < 36; j++) { const q = j * 10 > 180 ? j * 10 - 360 : j * 10; g.save(); g.translate(160, 150); g.rotate(q * RAD); g.globalAlpha = ring; g.fillStyle = ok(q) ? '#8fe3bd' : '#ff7a4f'; g.fillRect(-1.5, -30, 3, 7); g.restore(); }
        g.save(); g.translate(x, y); g.rotate((t ? h : a) * RAD); g.fillStyle = '#1c1a26'; g.fillRect(-10, -3, 20, 5); g.fillStyle = '#ffffff'; g.fillRect(-9, -2, 18, 3); g.fillRect(-1, -6, 3, 13); g.fillRect(-4, 6, 9, 2); g.fillStyle = '#d8622f'; g.fillRect(-1, -2, 3, 5); g.restore(); requestAnimationFrame(paint); }; requestAnimationFrame(paint);
      await new Promise(done => G.onclick = async () => { G.disabled = I.disabled = true; const [m, w] = worst(c, a); k = w; bad = false; n.textContent = 'Biloop leans into it.'; sfx('hit'); let end = FLY; if (m <= 0) for (end = 0; gap(c, k, a, end) > 0;) end += .1; await tween(calm ? 500 : end * 330, q => t = end * q);
        if (m <= 0) { bad = true; sfx('no'); n.textContent = [`Too close. ${a ? 'A bit more.' : 'It did not move over. It does not know you exist.'}`, w ? 'Too close. It turned. They do that.' : 'Too close. This time it went straight on.', 'Too close. It was still there, even with the screen empty.'][i]; } else if (Math.abs(a) > best + 30) { sfx('no'); n.textContent = 'Clear. Also halfway to Sumatra, and the samples are getting warm. Turn less.'; } else { tween(300, q => ring = q); done(); return; } G.disabled = I.disabled = false; });
      sfx('ok'); n.textContent = 'Clear. Green headings would have worked, orange ones not.'; await wait(calm ? 900 : 1700); on = false; shut(); await this.hit(m0 * (1 - (i + 1) / N * .85)); await say('', bye); }
  }
}
export class Natuna extends Arena {
  constructor() {
    super(26, pet('orbitern', 104, 72, 23), foe('gelapung', 168, 132, 27), ['Gelapung', 'Dark, and afloat', 'Fog left'], true); this.by = 1.1; this.tint = { v: 0 };
    this.crew = [['sortie', 96, 96, 5], ['timbangi', 104, 96, 5], ['metamoria', 136, 104, 4], ['d_sigapi', 80, 80, 1], ['d_weevo', 80, 80, 1], ['d_moogas', 80, 80, 1], ['d_nimbowl', 80, 80, 1], ['d_jeradar', 88, 108, 1], ['d_jalist', 84, 88, 1], ['d_tarsiaga', 84, 94, 1], ['d_komodock', 96, 92, 1], ['d_biloop', 104, 96, 1]].map(([n, w, h, c]) => { const s = new Sprite(n, w, h, c, 1, { px: 34, tilt: -.08 }); s.visible = false; this.scene.add(s); return s; });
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
    await Promise.all(this.crew.map(async (s, i) => { await wait(i * 130); const x = tall ? -2.05 + (i % 5) * 1.02 : -5.4 + i * .95, z = tall ? 7 + (i / 5 | 0) * 2.2 : 2.9 + (i % 2) * .6; s.visible = true; s.scale.setScalar(tall ? .64 : .68); s.home = [x, z]; await this.arc(s, -14, 1, z, x, 0, z, 1.4, 700); sfx('talk'); }));
    const go = async (L, line, v) => { await say('', line); for (const i of L) { const s = this.crew[i], [x, z] = s.home; await this.arc(s, x, 0, z, this.fx - 1, 1.6, this.fz + 1.4, 1.2, 260); sfx('hit'); tween(200, k => this.shake = (1 - k) * .25); this.arc(s, this.fx - 1, 1.6, this.fz + 1.4, x, 0, z, 1, 320); await wait(120); } await this.hit(v); };
    await go([0, 1], 'Sortie sorted the echoes. Timbangi weighed how sure we were.', .46); await go([2, 3], 'Metamoria explained why. Sigapi checked who was talking.', .32); await go([4, 5], 'Weevo and Moogas kept the lights on.', .25); await go([6, 7], 'Nimbowl marked every place we could not see. Jeradar kept everybody on course.', .21); await go([8, 9], 'Jalist had it all on paper. Tarsiaga had not slept since Wednesday, and saw it first.', .2); await go([10], 'Komodock put two more rivets in the pier. Nobody had asked.', .19); await go([11], 'Biloop flew around all of us, twice, and did not touch anybody.', .18);
  }
  async dawn() { this.glee = true; sfx('win'); await say('', 'Orbitern came over the horizon one more time.'); document.querySelector('.foe .bar i').style.width = 0; await tween(1300, k => { dawn(this.scene, this.sun, k); this.mess = .18 - .63 * ease(k); }); this.foe.visible = false; this.boat.visible = true; this.boat.scale.setScalar(this.tall ? .8 : 1); await say('', 'Under all that dark there was a boat. Maybe its radio broke. Maybe not. Nobody knows yet, but now somebody knows where to ask.'); }
}
