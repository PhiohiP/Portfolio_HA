"""Turn the extracts into 1 Hz tracks of small aircraft and helicopters.
Usage: tracks.py AIRPORTS_CSV OUT.npz SET=EXTRACT_DIR[:FIRST_DAY:LAST_DAY] ...
Each track keeps the name of its set, its day, and `group`: one number for each
aircraft on each day. Tracks of one group are not independent of each other.
`frame` is one number for each aircraft over all days (-1 where not recorded).
Indonesian-registered only (ICAO address 8Axxxx). Height above ground uses AWS
Terrain Tiles (zoom 10, about 150 m)."""
import sys, os, glob, re, io, csv, pickle, urllib.request, numpy as np
from scipy.signal import savgol_filter
from PIL import Image
BIG = re.compile(r'^(A3|A2|B7|B3|AT|E1|E2|E7|E5|CRJ|GL|G\d|G12|GA|C5|C6|C7|FA|F2|F9|H25|HA|LJ|CL|MD|SU|C30|A40|CN|C295|B4|BCS|AJ|P8|LEGA|RJ|DH8|ASTR|PC24|PRM|BE4|SB|SF|J3|F50|F70|F100)')
HELI = re.compile(r'^(A139|A169|A189|A109|AS|EC|B06|B4[0-3]|B105|BK|R22|R44|R66|S76|S92|H60|MI|H1|B212|B412|B429|B407|B505|EC75|S70|UH)')
os.makedirs('/tmp/dem', exist_ok=True); CACHE = {}
def tile(x, y):
    if (x, y) not in CACHE:
        f = f'/tmp/dem/10_{x}_{y}.png'
        if not os.path.exists(f): open(f, 'wb').write(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/10/{x}/{y}.png', timeout=40).read())
        a = np.asarray(Image.open(f).convert('RGB')).astype(float); CACHE[x, y] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    return CACHE[x, y]
def ground(la, lo):
    n = 1024; X = (lo + 180) / 360 * n; s = np.sin(np.radians(la)); Y = (.5 - np.log((1 + s) / (1 - s)) / (4 * np.pi)) * n; out = np.empty(len(la))
    for k in set(zip(X.astype(int), Y.astype(int))):
        m = (X.astype(int) == k[0]) & (Y.astype(int) == k[1]); t = tile(*k); out[m] = t[((Y[m] % 1) * 256).astype(int), ((X[m] % 1) * 256).astype(int)]
    return np.maximum(out, 0)
air = np.array([(float(r['latitude_deg']), float(r['longitude_deg'])) for r in csv.DictReader(open(sys.argv[1])) if r['iso_country'] == 'ID' and r['type'] in ('small_airport', 'medium_airport', 'large_airport')])
R, meta, tid = [], [], 0; hours = {}
grp = 0; jobs = []; frames = {}
for spec in sys.argv[3:]:
    name, d = spec.split('='); d, lo_, hi_ = (d.split(':') + ['0', '9'])[:3] if ':' not in d else d.split(':')
    jobs += [(name, f) for f in sorted(glob.glob(d + '/*.pkl')) if lo_ <= f[-14:-4] <= hi_]
for name, f in jobs:
    for pk, ty, desc, cat, P, *who in pickle.load(open(f, 'rb')):
        grp += 1; fr = frames.setdefault(who[0], len(frames)) if who else -1
        if not pk or BIG.match(ty or 'zz') or (not ty and cat not in ('A1', 'A7')): continue
        kind = 'heli' if HELI.match(ty or 'zz') or cat == 'A7' else 'fixed'
        a = np.array([(p[0], p[1], p[2], p[3]) for p in P], float); a = a[np.r_[True, np.diff(a[:, 0]) > .3]]
        for s in np.split(a, np.flatnonzero(np.diff(a[:, 0]) > 15) + 1):
            if len(s) < 20 or s[-1, 0] - s[0, 0] < 100: continue
            la0, lo0 = s[0, 1:3]; K = np.cos(np.radians(la0)); t = np.arange(np.ceil(s[0, 0]), s[-1, 0])
            x = np.interp(t, s[:, 0], (s[:, 2] - lo0) * 111320 * K); y = np.interp(t, s[:, 0], (s[:, 1] - la0) * 110574); z = np.interp(t, s[:, 0], s[:, 3]) * .3048 - 27   # mean pressure near 1010 hPa
            if len(t) < 60: continue
            q = np.stack([savgol_filter(c, 11, 2) for c in (x, y, z)], 1); q[:, 2] = savgol_filter(z, 21, 2)
            v = np.stack([savgol_filter(c, w, 2, deriv=1) for c, w in ((x, 11), (y, 11), (z, 21))], 1); sp = np.hypot(v[:, 0], v[:, 1])
            la, lo = la0 + q[:, 1] / 110574, lo0 + q[:, 0] / 111320 / K
            if np.abs(np.diff(v[:, :2], axis=0)).max() > 12 or sp.max() > 160: continue      # position jumps
            g = ground(la, lo); d = np.min(np.hypot((la[:, None] - air[:, 0]) * 110.574, (lo[:, None] - air[:, 1]) * 111.32 * K), 1)
            R.append(np.column_stack([q, v, g, d, la, lo]).astype(np.float32)); meta.append((tid, kind, ty, f[-14:-4], name, grp, fr)); tid += 1
            low = (q[:, 2] - g < 366) & (sp > 8); h = hours.setdefault((kind, ty), [0, 0, 0]); h[0] += len(t) / 3600; h[1] += low.sum() / 3600; h[2] += (low & (d > 5.5)).sum() / 3600
L = np.array([len(r) for r in R]); np.savez_compressed(sys.argv[2], data=np.concatenate(R), length=L, kind=[m[1] for m in meta], type=[m[2] for m in meta], day=[m[3] for m in meta], set=[m[4] for m in meta], group=[m[5] for m in meta], frame=[m[6] for m in meta])
for n_ in dict.fromkeys(m[4] for m in meta): q_ = [m for m in meta if m[4] == n_]; print(n_, len(set(m[3] for m in q_)), 'days', len(q_), 'tracks', len(set(m[5] for m in q_)), 'aircraft-days')
print('tracks', len(R), 'hours', round(L.sum() / 3600, 1), '| below 1200 ft', round(sum(h[1] for h in hours.values()), 1), 'h, and over 5.5 km from an airport', round(sum(h[2] for h in hours.values()), 1), 'h')
for k, h in sorted(hours.items(), key=lambda q: -q[1][1])[:16]: print(k, [round(float(c), 2) for c in h])
