"""Float layout drawing and flooding matrices, before and after. About 1 minute."""
import json, itertools, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from vac.hydro import *; from vac.ground import STEP; from vac.aircraft import PUB
OR, INK, SUB = '#f47230', '#191919', '#666666'; plt.rcParams.update({'font.size': 10, 'text.color': INK, 'axes.labelcolor': SUB, 'xtick.color': SUB, 'ytick.color': SUB, 'axes.titlesize': 11, 'axes.titlelocation': 'left', 'hatch.linewidth': .6})
f = Floats(nx=94, ny=10, nz=12); HE = np.radians(np.arange(0, 17, 2.)); FO = np.r_[np.zeros(8), .3, .7]
def arms(n, foam):
    A = np.full((n, n), np.nan)
    for i, j in itertools.combinations(range(n), 2):
        w = [verdict(f.curve(PUB['mtow'], (-STEP+x, 2.75), (i, j), n, heel=HE, foam=foam)) for x in (-.154, .154)]; A[j, i] = min(v['max_arm'] if v['floats'] else -1. for v in w)
    return A
A4, A10 = arms(4, None), arms(10, FO); print('4:', A4.tolist()); print('10 min arm', np.nanmin(A10))
fig = plt.figure(figsize=(11, 8), constrained_layout=True); gs = fig.add_gridspec(2, 2, height_ratios=(1, 1.75)); a = fig.add_subplot(gs[0, :])
lo = np.array([f.p[f.ix == i][:, 2].min() for i in range(94)]); hi = np.array([f.p[f.ix == i][:, 2].max() for i in range(94)]); x = f.x; c = np.minimum((f.cum*10-1e-9).astype(int), 9)
a.fill_between(x, lo, hi, color='#eaf1fb', lw=0); a.plot(x, lo, color=INK, lw=1.5); a.plot(x, hi, color=INK, lw=1.5); [a.plot([x[i]]*2, [lo[i], hi[i]], color=INK, lw=1.5) for i in (0, -1)]
for k in range(10):
    i = np.where(c == k)[0]; m = x[i].mean(); a.text(m, np.interp(m, x, hi)+.10, str(k+1), ha='center', color=INK)
    if k < 9: e = (x[i[-1]]+x[i[-1]+1])/2; a.plot([e, e], [np.interp(e, x, lo), np.interp(e, x, hi)], color=INK, lw=1.2)
    if FO[k]: r = np.r_[i[0]-.5, i, i[-1]+.5] if k < 9 else np.r_[i[0]-.5, i]; xr = np.interp(r, np.arange(94), x); top = np.interp(xr, x, hi); a.fill_between(xr, top-FO[k]*(top-np.interp(xr, x, lo)), top, facecolor='#fbd3bd', edgecolor=OR, hatch='...', lw=0)
a.set_aspect('equal'); a.set_ylim(-.12, 1.75); a.set_xlim(-5.3, 4.6); [a.spines[s].set_visible(False) for s in ('top', 'right', 'left')]; a.set_yticks([]); a.set_xlabel('Distance aft of the step [m]'); a.set_title('Proposed float: ten equal watertight compartments, foam (dotted) in 9 (30%) and 10 (70%). Hull lines assumed')
cm = LinearSegmentedColormap.from_list('b', ['#cfe0f8', '#257de0', '#0f3f7a'])
for q, (A, t) in enumerate(((A4, 'Minimum number: four compartments, no foam'), (A10, 'Proposed: ten compartments with foam aft'))):
    n = len(A); b = fig.add_subplot(gs[1, q]); im = b.imshow(np.where(A > 0, A, np.nan), cmap=cm, vmin=0, vmax=1.); b.imshow(np.where(A <= 0, 1., np.nan), cmap=LinearSegmentedColormap.from_list('r', [OR, OR]), vmin=0, vmax=1)
    for (j, i), v in np.ndenumerate(A):
        if np.isfinite(v): b.text(i, j, 'capsizes' if v <= 0 else f'{v:.2f}', ha='center', va='center', color='white' if v > .45 or v <= 0 else INK, fontsize=10 if n == 4 else 8.5)
    b.set_xticks(range(n), range(1, n+1)); b.set_yticks(range(n), range(1, n+1)); b.set_xlim(-.5, n-1.5); b.set_ylim(n-.5, .5); b.set_xlabel('First flooded compartment'); b.set_ylabel('Second flooded compartment'); b.set_title(t); b.tick_params(length=0); [s.set_visible(False) for s in b.spines.values()]
fig.colorbar(im, ax=b, shrink=.8, label='Remaining righting arm [m]'); fig.savefig('figures/float_fix.png', dpi=150)
