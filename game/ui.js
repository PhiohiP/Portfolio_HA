const $ = i => document.getElementById(i), art = {};
export { $ };
const img = n => art[n] ||= new Promise(r => { const i = new Image(); i.onload = () => r(i); i.src = `game/art/${n}.png`; });
export async function stamp(cv, n, col = 0, cols = 1, { fit = 1, dx = 0, dy = 0, clear = true, x = null, y = null, s = null, rows = 1 } = {}) {
  const i = await img(n), w = i.width / cols, h = i.height / rows, g = cv.getContext('2d'); g.imageSmoothingEnabled = false; if (clear) g.clearRect(0, 0, cv.width, cv.height);
  const k = s ?? Math.min(cv.width / w, cv.height / h) * fit; g.drawImage(i, col * w, 0, w, h, x ?? Math.round((cv.width - w * k) / 2 + dx), y ?? Math.round(cv.height - h * k + dy), w * k, h * k);
}
/* sound: small synthesised blips and an original loop in a Sundanese degung scale */
let ac, out, on = false, loop; const S = [0, 1, 5, 7, 8], hz = d => 196 * 2 ** ((S[((d % 5) + 5) % 5] + 12 * Math.floor(d / 5)) / 12);
function note(f, t, d, v, type = 'triangle') { const o = ac.createOscillator(), g = ac.createGain(); o.type = type; o.frequency.value = f; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .008); g.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(g).connect(out); o.start(t); o.stop(t + d + .02); }
const TUNE = { walk: [.3, [7, , 5, , 8, 7, , 5, 4, , 5, , 2, , , , 7, , 8, , 10, 9, , 7, 8, , 5, , 7, , , ,], [-5, , , , -3, , , , -1, , , , -3, , , ,]], walk24: [.34, [5, , , 7, , 8, , , 7, , 5, , 4, , , , 2, , , 4, , 5, , , 7, , 5, , , , , ,], [-5, , , , -1, , , , -3, , , , -6, , , ,]], walk25: [.24, [10, , 9, 10, , 12, , , 9, , 8, 9, , 10, , , 7, , 8, 9, , 8, , 7, 5, , 7, , , , , ,], [0, , , , 2, , , , -1, , , , 0, , -3, ,]], walk26: [.32, [2, , , 5, , 7, , , 8, , 7, , 5, , , , 4, , , 5, , 2, , , 0, , , 2, , , , ,], [-8, , , , -5, , , , -6, , , , -8, , , ,]], boss: [.14, [0, , 0, 2, , 0, 5, , 4, , 4, 5, , 4, 2, , 0, , 0, 2, , 5, 7, , 8, , 7, 5, , 4, 2, ,], [-10, , -10, , -8, , -8, , -6, , -6, , -7, , -8, ,]], fight: [.15, [5, 7, , 5, 8, , 7, 5, 4, 5, , 2, 4, , 5, , 5, 7, , 10, 9, , 8, 7, 8, 5, , 4, 2, , 0, ,], [-5, , -5, , -3, , -3, , -1, , -1, , -2, , -3, ,]] };
let song = 'walk', stepI = 0, nextT = 0;
export const music = n => { song = n; stepI = 0; };
export function sound(v) { on = v; if (v && !ac) { ac = new (window.AudioContext || window.webkitAudioContext)(); out = ac.createGain(); out.connect(ac.destination); } if (!ac) return; out.gain.value = v ? .5 : 0; if (v) { ac.resume(); nextT = ac.currentTime + .05; loop ||= setInterval(() => { if (!on || document.hidden) { nextT = ac.currentTime + .1; return; } while (nextT < ac.currentTime + .25) { const [d, a, b] = TUNE[song], m = a[stepI % a.length], q = b[stepI % b.length]; if (m != null) { note(hz(m), nextT, d * 5, .12); note(hz(m) * 2.01, nextT, d * 2.4, .035, 'sine'); } if (q != null) note(hz(q), nextT, d * 5, .15, 'sine'); stepI++; nextT += d; } }, 80); } }
export const sfx = k => { if (!on || !ac) return; const t = ac.currentTime; ({ talk: () => note(420 + Math.random() * 60, t, .04, .03, 'square'), ok: () => { note(660, t, .08, .07, 'square'); note(990, t + .06, .12, .07, 'square'); }, hit: () => { note(150, t, .18, .2, 'sawtooth'); note(90, t + .03, .2, .2, 'square'); }, no: () => { note(200, t, .12, .08, 'square'); note(150, t + .1, .18, .08, 'square'); }, win: () => [5, 7, 8, 10, 12].forEach((d, i) => note(hz(d), t + i * .1, .4, .12)), step: () => note(95 + Math.random() * 20, t, .04, .03, 'triangle') })[k](); };
/* dialogue */
const FACE = { heart: ['heart23_face', 3], ideya: ['ideya', 5], nyata: ['nyata', 5], sortie: ['sortie', 5], jamble: ['jamble', 4], timbangi: ['timbangi', 5], balonji: ['balonji', 4], ulatih: ['ulatih', 5], metamoria: ['metamoria', 4], cocoont: ['cocoont', 4], kuttatoo: ['kuttatoo', 4], ngakuin: ['ngakuin', 4], karbonara: ['karbonara', 4], bauwang: ['bauwang', 4], nolbong: ['nolbong', 4], gelapung: ['gelapung', 4], nyasarrow: ['nyasarrow', 4], antreptil: ['antreptil', 4], puingpong: ['puingpong', 4], anginjak: ['anginjak', 4], helicuek: ['helicuek', 4], ...Object.fromEntries(['sigapi', 'weevo', 'moogas', 'nimbowl', 'jeradar', 'jalist', 'tarsiaga', 'komodock', 'biloop', 'orbitern', 'voltter', 'foilie', 'sentiray', 'roofle', 'kolega', 'protokol'].map(n => [n, ['d_' + n, 1]])), ...Object.fromEntries([0, 1, 2, 3, 4].map(i => ['npc' + i, ['npc' + i, 4, { s: 3.6, x: -10, y: 2, rows: 3 }]])) };
export const year = y => { FACE.heart = [`heart${y}_face`, 3]; };
let press = null, turn = 0; export const busy = () => !$('box').hidden || !$('menu').hidden || !$('result').hidden || !$('lab').hidden || !$('play').hidden;
export const advance = () => { if (press) { press(); return true; } return false; };
$('box').addEventListener('click', advance);
export async function say(who, text, f, mood = 0, hold = false) {
  const b = $('box'), t = $('txt'); b.classList.toggle('n', !who); $('who').textContent = who || ''; if (f) stamp($('face'), FACE[f][0], mood, FACE[f][1], { fit: f == 'heart' ? 1 : .92, ...FACE[f][2] }); b.hidden = false; $('next').hidden = true; t.textContent = '';
  // Only the newest line may touch the box: an older one that is still typing stops here.
  const mine = ++turn; let fast = false; press = () => fast = true; const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  if (!calm) for (let i = 0; i < text.length && !fast && mine == turn; i++) { t.textContent = text.slice(0, i + 1); if (i % 3 == 0) sfx('talk'); await wait(text[i] == '.' || text[i] == '?' ? 130 : 20, () => fast || mine != turn); } if (mine != turn) return; t.textContent = text; press = null;
  if (hold) return; $('next').hidden = false; await wait(80); await new Promise(r => press = r); press = null; b.hidden = true;
}
export const hush = () => { turn++; press = null; $('box').hidden = true; };
export function choose(opts) { // [[label, note, kind]]
  const m = $('menu'); m.innerHTML = ''; m.style.setProperty('--n', opts.length > 2 ? 3 : opts.length); m.className = opts.length > 2 ? 'many' : ''; let i = 0;
  return new Promise(r => {
    const done = k => { removeEventListener('keydown', key, true); m.hidden = true; sfx('ok'); r(k); }, B = opts.map(([l, n, k], j) => { const b = document.createElement('button'); b.textContent = l; if (n) { const s = document.createElement('small'); s.textContent = n; b.append(s); } if (k) b.dataset.k = k; b.onclick = () => done(j); m.append(b); return b; }), mark = () => B.forEach((b, j) => b.classList.toggle('on', j == i));
    const key = e => { const d = { ArrowRight: 1, ArrowDown: 1, d: 1, s: 1, ArrowLeft: -1, ArrowUp: -1, a: -1, w: -1 }[e.key]; if (d) { i = (i + d + B.length) % B.length; mark(); } else if ([' ', 'Enter', 'e'].includes(e.key) && !e.repeat) done(i); else return; e.preventDefault(); e.stopPropagation(); };
    m.hidden = false; if (matchMedia('(hover:hover)').matches) mark(); setTimeout(() => addEventListener('keydown', key, true), 120);
  });
}
export const wait = (ms, stop) => new Promise(r => { const t0 = performance.now(), f = () => performance.now() - t0 >= ms || stop?.() ? r() : setTimeout(f, 8); f(); });
export const tween = (ms, f) => new Promise(r => { const t0 = performance.now(), g = () => { const k = Math.min(1, (performance.now() - t0) / ms); f(k); k < 1 ? requestAnimationFrame(g) : r(); }; g(); });
