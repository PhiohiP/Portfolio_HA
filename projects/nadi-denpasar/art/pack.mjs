import fs from 'fs'; import { MeshoptSimplifier as S } from 'meshoptimizer'; await S.ready; S.useExperimentalFeatures = true;
const OUT = process.argv[2], LOD = [15000, 5000, 1400, 420]; const B = '/home/claude/as/build/'; fs.mkdirSync(OUT, { recursive: true });
for (const n of process.argv.slice(3)) {
  const v = new Float32Array(fs.readFileSync(B + n + '.v').buffer.slice(0)), bi = new Uint32Array(fs.readFileSync(B + n + '.i').buffer.slice(0)), t = new Uint32Array(fs.readFileSync(B + n + '.t').buffer.slice(0)), c = v.length / 14; const meta = JSON.parse(fs.readFileSync(B + n + '.json'));
  const P = new Float32Array(c * 3), A = new Float32Array(c * 5), kind = i => v[i * 14 + 8]; for (let i = 0; i < c; i++) { for (let k = 0; k < 3; k++) { P[i * 3 + k] = v[i * 14 + k]; A[i * 5 + k] = v[i * 14 + 3 + k]; } A[i * 5 + 3] = v[i * 14 + 6]; A[i * 5 + 4] = v[i * 14 + 7]; }
  // the face keeps far more of its triangles than the clothes: simplify part by part, then join
  const groups = {}; for (let i = 0; i < t.length; i += 3) { const k = kind(t[i]); (groups[k] ||= []).push(t[i], t[i + 1], t[i + 2]); }
  const L_ = 1.25, share = { 0: 1.5, 1: 1, 2: .8, 3: L_, 4: .7, 5: .5, 6: 1, 7: 1.1 }; const blobs = [], lods = [];
  LOD.forEach((want, L) => {
    let tot = 0; for (const k in groups) if (!(k == 6 && L)) tot += groups[k].length / 3 * share[k]; const f = Math.min(1, want / tot); let I = [];
    for (const k in groups) { if (k == 6 && L) continue; if (k == 5 && L > 2) continue; const g = new Uint32Array(groups[k]), goal = Math.floor(g.length / 3 * share[k] * f) * 3; let r = g; if (goal < g.length) { r = S.simplifyWithAttributes(g, P, 3, A, 5, [.5, .5, .5, L > 1 ? .3 : 1.2, L > 1 ? .3 : 1.2], null, goal, L > 1 ? .2 : .03, L > 1 ? [] : [])[0]; if (r.length > goal * 1.35 && L > 1) r = S.simplifySloppy(g, P, 3, null, goal, .3)[0]; } I.push(...r); }
    const map = new Map(), idx = []; for (const i of I) { if (!map.has(i)) map.set(i, map.size); idx.push(map.get(i)); } const m = map.size, b = Buffer.alloc(m * 24 + idx.length * 2);
    for (const [i, j] of map) { const o = j * 24, q = i * 14; for (let k = 0; k < 3; k++) b.writeInt16LE(Math.round(Math.max(-1, Math.min(1, (v[q + k] + (v[q + 8] == 3 ? v[q + 3 + k] * [0, .005, .011, .016][L] : 0)) / 2.4)) * 32767), o + k * 2); b.writeInt16LE(v[q + 8], o + 6); for (let k = 0; k < 3; k++) b.writeInt8(Math.round(v[q + 3 + k] * 127), o + 8 + k); b.writeUInt16LE(Math.round(v[q + 6] * 65535), o + 12); b.writeUInt16LE(Math.round(v[q + 7] * 65535), o + 14); let s = 0; for (let k = 0; k < 4; k++) { b.writeUInt8(bi[i * 4 + k], o + 16 + k); const w = k == 3 ? Math.max(0, 255 - s) : Math.round(v[q + 10 + k] * 255); s += w; b.writeUInt8(Math.min(255, w), o + 20 + k); } }
    idx.forEach((x, k) => b.writeUInt16LE(x, m * 24 + k * 2)); const pad = Buffer.alloc((4 - b.length % 4) % 4); lods.push([m, idx.length]); blobs.push(b, pad);
  });
  meta.lods = lods; const h = Buffer.from(JSON.stringify(meta)), hl = Buffer.alloc(4); const hp = Buffer.concat([h, Buffer.alloc((4 - h.length % 4) % 4, 32)]); hl.writeUInt32LE(hp.length); fs.writeFileSync(`${OUT}/${n}.bin`, Buffer.concat([hl, hp, ...blobs])); console.log(n, lods.map(l => l[1] / 3).join(' '), Math.round(fs.statSync(`${OUT}/${n}.bin`).size / 1024) + ' KB');
}
