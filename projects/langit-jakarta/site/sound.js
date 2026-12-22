// All sound is made here, nothing is loaded. Off until the visitor asks for it.
let A, out, on = false;
const tone = (f0, f1, len, vol, type = 'sine', at = 0) => { const o = A.createOscillator(), g = A.createGain(), t = A.currentTime + at; o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + len); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + .012); g.gain.exponentialRampToValueAtTime(.0001, t + len); o.connect(g).connect(out); o.start(t); o.stop(t + len + .05); };
const KIT = { tick: () => tone(1900, 1500, .05, .035), poor: () => tone(740, 390, .6, .07, 'triangle'), good: () => tone(520, 780, .35, .035), ok: () => { tone(660, 660, .16, .06); tone(990, 990, .3, .05, 'sine', .11); }, land: () => { tone(523, 523, .25, .06); tone(659, 659, .25, .06, 'sine', .1); tone(784, 784, .5, .06, 'sine', .2); }, bad: () => { tone(220, 180, .22, .11, 'square'); tone(220, 180, .22, .11, 'square', .28); } };
let last = {}; export const play = n => { if (!on || !KIT[n]) return; const t = A.currentTime; if (t - (last[n] ?? -9) < (n == 'poor' || n == 'good' ? .35 : .04)) return; last[n] = t; KIT[n](); };
export function toggle() {
  if (!A) {
    A = new (window.AudioContext || window.webkitAudioContext)(); out = A.createGain(); out.gain.value = 0; out.connect(A.destination);
    for (const [f, v] of [[55, .05], [82.6, .03], [110.4, .014]]) { const o = A.createOscillator(), g = A.createGain(); o.frequency.value = f; g.gain.value = v; o.connect(g).connect(out); o.start(); } // the room
    const b = A.createBuffer(1, A.sampleRate * 3, A.sampleRate), d = b.getChannelData(0); let z = 0; for (let i = 0; i < d.length; i++) d[i] = z += (Math.random() * 2 - 1 - z) * .02; const n = A.createBufferSource(), g = A.createGain(); n.buffer = b; n.loop = true; g.gain.value = .22; n.connect(g).connect(out); n.start();
  }
  on = !on; A.resume(); out.gain.linearRampToValueAtTime(on ? 1 : 0, A.currentTime + .4); return on;
}
document.addEventListener('visibilitychange', () => { if (A && on) document.hidden ? A.suspend() : A.resume(); });
