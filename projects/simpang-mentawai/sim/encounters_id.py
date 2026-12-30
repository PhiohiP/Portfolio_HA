"""Encounters whose intruder is a real recorded flight over Indonesia.
Usage: encounters_id.py TRACKS.npz OUT N SEED SET [far|near]
SET is one of the sets in traffic/README.md, or several joined by +.
A random second of low flight becomes the crossing. Each second flown is
equally likely, so busy aircraft count more, as they do in the air. The whole
track is turned to a random direction. Where the recording is shorter than the
window (150 s before, 49 s after) it is extended in a straight line."""
import sys, numpy as np
T, TC, B, B2, VOWN, ALT0 = 200, 150, 1500.0, 400.0, 25.72, 100.0
def make(path, n, seed, which, where='far'):
    z = np.load(path); G, use = z['group'], np.isin(z['set'], which.split('+')); D, L = z['data'].astype(float), z['length']; S = np.r_[0, L.cumsum()]; rng = np.random.default_rng(seed)
    own = np.repeat(np.arange(len(L)), L); idx = np.arange(len(D)); agl = D[:, 2] - D[:, 6]; sp = np.hypot(D[:, 3], D[:, 4])
    ok = use[own] & (agl > 15) & (agl < ALT0 + 250) & (sp > 8) & ((D[:, 7] > 5.5) if where == 'far' else (D[:, 7] <= 5.5)) & (idx - S[own] >= 30) & (S[own + 1] - idx > 20)
    pool = idx[ok]; out, wt, tid, real = [], [], [], []
    while sum(map(len, wt)) < n:
        c = rng.choice(pool, 20000); k = own[c]; a = rng.random(len(c)) * 2 * np.pi; ca, sa = np.cos(a), np.sin(a)
        i = c[:, None] + np.arange(T) - TC; j = np.clip(i, S[k][:, None], S[k + 1][:, None] - 1); dt = (i - j)[..., None]
        Q = D[j, :6]; Q[..., :3] += Q[..., 3:6] * dt * np.array([1, 1, 0]); Q[..., 5] = np.where(dt[..., 0] == 0, Q[..., 5], 0)
        x = Q[..., 0] - D[c, 0][:, None]; y = Q[..., 1] - D[c, 1][:, None]; e = np.empty((len(c), T, 6), np.float32)
        e[..., 0], e[..., 1] = x * ca[:, None] - y * sa[:, None], x * sa[:, None] + y * ca[:, None]
        e[..., 3], e[..., 4] = Q[..., 3] * ca[:, None] - Q[..., 4] * sa[:, None], Q[..., 3] * sa[:, None] + Q[..., 4] * ca[:, None]
        e[..., 2], e[..., 5] = np.maximum(Q[..., 2] - D[c, 6][:, None], 5), Q[..., 5]
        rel = e[:, TC, 3:5] - np.array([0, VOWN]); vr = np.hypot(*rel.T); g = rng.random(len(c)) < vr / 160; e, rel, vr, q = e[g], rel[g], vr[g], k[g]
        near = rng.random(len(e)) < .5; b = np.where(near, B2, B) * (2 * rng.random(len(e)) - 1); dens = .25 / B + np.where(abs(b) < B2, .25 / B2, 0)
        e[:, :, :2] += (np.stack([-rel[:, 1], rel[:, 0]], 1) / vr[:, None] * b[:, None] + np.array([0, VOWN * TC]))[:, None]
        out.append(e); wt.append(1 / dens / (2 * B)); tid.append(G[q]); real.append((dt[g, :, 0] == 0).mean())
    return np.concatenate(out)[:n], np.concatenate(wt)[:n].astype(np.float32), np.concatenate(tid)[:n].astype(np.float32), pool, own, np.mean(real)
if __name__ == '__main__':
    a = sys.argv; P, w, t, pool, own, real = make(a[1], int(a[3]), int(a[4]), *(a[5:]))
    with open(a[2], 'wb') as f: np.array([len(P), T], np.int32).tofile(f); w.tofile(f); t.tofile(f); P.tofile(f)
    c = P[:, TC]; print(a[2], len(P), 'from', len(np.unique(own[pool])), 'tracks of', len(np.unique(np.load(a[1])['group'][own[pool]])), 'aircraft-days,', round(len(pool) / 3600, 1), 'h; recorded share of the windows', round(real, 2), '; speed kt p5/50/95', np.percentile(np.hypot(c[:, 3], c[:, 4]) / .514444, [5, 50, 95]).round(), 'height m', np.percentile(c[:, 2], [5, 50, 95]).round())
