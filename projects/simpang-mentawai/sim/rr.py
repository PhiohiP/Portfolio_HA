"""Shared pieces of the risk study: build and run the simulator, and intervals
that respect which encounters share a recorded aircraft."""
import subprocess, numpy as np, os
H = os.path.dirname(os.path.abspath(__file__))
DAI = os.environ.get('DAIDALUS', '/tmp/dai/C++'); NOUT = 24
COL = dict(w=0, id=1, lowc=2, nmac=3, sep=4, active=5, changes=6, recovery=7, first=8, dev=9, minh=10, id2=11, flips=12, jumps=13, hflips=14, starts=15, devtime=16, side1=17, headon=18, minscore=19)
# Two ways of deciding, for comparison only. They are built from a changed copy of src/daa.c.
FREE = [('    return worst;', '    return ((traffic == STRAIGHT) || (worst >= 1.0F)) ? worst : ((0.99F * (float)first) / (float)horizon);'), ('    float   side = 0.0F;', '    float   side = 0.0F;\n    int32_t first = 0;'), ('                worst = f_min(worst, daa_sep(ae - be, an + bn, du));\n            }\n        }', '                worst = f_min(worst, daa_sep(ae - be, an + bn, du));\n            }\n        }\n        if ((first == 0) && (worst < 1.0F)) { first = k; }')]     # nothing free: latest conflict, not most room
SIDE = [('            if (c.score > need) {', '            if ((ctx->dir >= 0) && ((daa_dir_diff(mdir, ctx->dir) * daa_dir_diff(mdir, c.dir)) < 0)) { need = 1000.0F; }\n            if (c.score > need) {')]     # never change the side of the turn
def build(tag='base', patch=(), **d):
    """Compile the simulator with the flight code; -D settings and patches are for tuning and comparison only."""
    src = f'{H}/../src/daa.c'
    if patch:
        s = open(src).read()
        for a, b in patch: assert s.count(a) == 1, a; s = s.replace(a, b)
        src = f'/tmp/sim_{tag}_daa.c'; open(src, 'w').write(s)
    t = f'/tmp/sim_{tag}'; D = [f'-D{k}={v}' for k, v in d.items()]; g = ['gcc-14', '-O3', '-march=native', '-ffp-contract=off', '-std=gnu99', f'-I{H}/../src', *D, '-c']
    lib = f'{DAI}/lib/DAIDALUSv2.0.4.a'
    subprocess.run([*g, f'{H}/sim.c', '-o', t + '_s.o'], check=True); subprocess.run([*g, src, '-o', t + '_d.o'], check=True)
    if os.path.exists(lib): subprocess.run(['g++', '-O2', '-w', f'-I{H}/../src', *D, f'-I{DAI}/include', f'{H}/baseline.cpp', t + '_s.o', t + '_d.o', lib, '-o', t], check=True)
    else: open(t + '.c', 'w').write('#include "daa.h"\nvoid baseline_reset(void){}\nvoid baseline_step(int p,const daa_input_t*i,daa_output_t*o){(void)p;(void)i;(void)o;}\n'); subprocess.run(['gcc-14', '-O2', f'-I{H}/../src', t + '.c', t + '_s.o', t + '_d.o', '-lm', '-o', t], check=True)
    return t
def run(exe, files, mode, **k):
    ps = [subprocess.Popen([exe, f, mode, *[f'{a}={b}' for a, b in k.items()]], stdout=subprocess.PIPE) for f in files]
    return np.concatenate([np.frombuffer(p.communicate()[0], np.float32).reshape(-1, NOUT) for p in ps]).astype(float)
def _draws(m, ev, i1, i2, boot):
    """Weight of each event in each bootstrap draw. Whole clusters are drawn, an
    aircraft on one day being one cluster. With two aircraft per encounter both
    are drawn (pigeonhole bootstrap). i1 None: independent encounters."""
    rng = np.random.default_rng(1)
    if i1 is None: yield rng.poisson(1, (boot, ev.sum())).astype(float); return
    u, k = np.unique(np.r_[m[:, i1]] if i2 is None else np.r_[m[:, i1], m[:, i2]], return_inverse=True); K = len(u); n = len(m)
    M = rng.multinomial(K, np.full(K, 1 / K), boot).astype(float); W = M[:, k[:n][ev]]
    yield W if i2 is None else W * M[:, k[n:][ev]]
def _jack(m, ev, i1, i2, a, b):
    A, B = a.sum(), b.sum()
    if i1 is None: return (A - a) / (B - b)
    e = m[ev]; u = np.unique(np.r_[e[:, i1], e[:, i2]] if i2 is not None else e[:, i1]); out = []
    for g in u: k = (e[:, i1] != g) & ((e[:, i2] != g) if i2 is not None else True); out.append(a[k].sum() / b[k].sum())
    return np.array(out)
def _ndtri(p):
    from statistics import NormalDist
    return NormalDist().inv_cdf(min(max(p, 1e-6), 1 - 1e-6))
def _cdf(z):
    from statistics import NormalDist
    return NormalDist().cdf(z)
def ratio(m, n, col, sel=None, boot=5000, i1=1, i2=None):
    """Weighted risk ratio with a 95 % BCa bootstrap interval, and the number of
    clusters that have an event with and without the system."""
    s = np.ones(len(m), bool) if sel is None else sel; m, n = m[s], n[s]; ev = (m[:, col] > 0) | (n[:, col] > 0); a, b = (m[:, 0] * m[:, col])[ev], (m[:, 0] * n[:, col])[ev]
    if not b.sum(): return (np.nan,) * 3 + (0, 0)
    r = a.sum() / b.sum(); W = next(_draws(m, ev, i1, i2, boot)); d = W @ b; q = (W @ a)[d > 0] / d[d > 0]; j = _jack(m, ev, i1, i2, a, b); e = np.nanmean(j) - j
    z0 = _ndtri(((q < r).mean() + (q <= r).mean()) / 2); c = np.nansum(e**3) / (6 * max(np.nansum(e**2), 1e-30)**1.5); z = 1.959964
    lv = [_cdf(z0 + (z0 + t) / (1 - c * (z0 + t))) for t in (-z, z)]; g = (lambda x: len(np.unique(m[x, i1]))) if i1 is not None else (lambda x: int(x.sum()))
    return (r, *np.quantile(q, lv), g(m[:, col] > 0), g(n[:, col] > 0))
def paired(m1, m2, n, col, boot=5000, i1=1):
    """Difference of two risk ratios on the same encounters, 95 % interval."""
    ev = (m1[:, col] > 0) | (m2[:, col] > 0) | (n[:, col] > 0); w = n[ev, 0]; W = next(_draws(n, ev, i1, None, boot)); d = W @ (w * n[ev, col]); x = (w * (m1[ev, col] - m2[ev, col])); q = (W @ x)[d > 0] / d[d > 0]
    return (x.sum() / (w * n[ev, col]).sum(), *np.percentile(q, [2.5, 97.5]))
def effective(m, col, i1=1):
    """Kish effective number of clusters behind a weighted count of events, and
    the share of the three largest."""
    k, w = np.unique(m[:, i1], return_inverse=True)[1], m[:, 0] * (m[:, col] > 0); c = np.sort(np.bincount(k, w))[::-1]; return (float(c.sum()**2 / (c**2).sum()), float(c[:3].sum() / c.sum())) if c.sum() else (0.0, 0.0)
