import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
BL, OR, INK, SUB, GRID = '#257de0', '#f47230', '#191919', '#666666', '#e1e0d9'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#c3c2b7', 'axes.labelcolor': SUB, 'xtick.color': SUB, 'ytick.color': SUB, 'text.color': INK,
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': .7, 'axes.axisbelow': True, 'figure.facecolor': '#ffffff', 'axes.facecolor': '#ffffff'})
F = json.load(open('results/flutter.json')); V = np.array(F['V'])
fig, ax = plt.subplots(figsize=(8, 4.8), constrained_layout=True)
for n, c, lab in (('LK AIC M0.5, zeta 0', BL, 'No structural damping (what the KE run solves)'), ('LK AIC M0.5, zeta 0.02', OR, '2% modal damping (what the PK run solves)')):
    g = np.array(F[n+'_curve']['g']); ok = V >= 40; vn = F[n]['V_neutral']; ax.plot(V[ok], g[ok], color=c, lw=2, label=lab); ax.plot(vn, 0, 'o', ms=9, color=c, mec='#ffffff', mew=2, zorder=5)
ax.axhline(0, color=SUB, lw=1); ax.set_ylim(-.09, .14); ax.set_xlim(40, 270)
ax.annotate('174.1 m/s', (174.1, 0), (163, .036), arrowprops=dict(arrowstyle='-', color=SUB, lw=.8), ha='center'); ax.annotate('204.2 m/s', (204.25, 0), (232, -.034), arrowprops=dict(arrowstyle='-', color=SUB, lw=.8), ha='center')
ax.axvline(119.7, color=SUB, lw=1, ls=(0, (4, 3))); ax.text(117.5, -.083, 'VNE 119.7', ha='right', color=SUB)
ax.axvline(137.7, color=SUB, lw=1, ls=(0, (4, 3))); ax.text(140, -.083, '1.15 x VNE', color=SUB)
ax.set_xlabel('True airspeed at sea level [m/s]'); ax.set_ylabel('Damping g  (positive = unstable)')
ax.set_title('DC-3 wing-torsion mode: the 30 m/s gap is structural damping', loc='left', fontsize=12); fig.legend(loc='outside lower center', ncols=2, frameon=False)
fig.savefig('figures/flutter_vg.png', dpi=170); plt.close(fig)

def hist(src, src_rfa, H, out):
    G, R = (json.load(open(s))[H] for s in (src, src_rfa)); c, d = G['curve'], R['curve']
    fig, a = plt.subplots(2, 1, figsize=(8, 6), sharex=True, constrained_layout=True)
    for x, key, sc in ((a[0], 'nz', 1), (a[1], 'mx', 1e-3)):
        x.plot(c['t_lk'], np.array(c[key+'_lk'])*sc, color=BL, lw=2, label='Loads Kernel, time domain'); x.plot(c['t'], np.array(c[key])*sc, color=OR, lw=2, ls=(0, (5, 2)), label='Independent, frequency domain')
    a[0].set_ylabel('Load factor nz [-]'); a[1].set_ylabel('Left wing-root bending Mx [kNm]'); a[1].set_xlabel('Time [s]'); a[1].set_xlim(0, max(c['t_lk'])); a[0].legend(frameon=False, loc='upper right')
    a[0].set_title(f'1-cos gust, H = {H} m, 70 m/s, sea level, 11,884 kg', loc='left', fontsize=12); fig.savefig(out, dpi=170); plt.close(fig)
hist('results/gust_jcl_dc3_gust_H23.json', 'results/gust_jcl_dc3_gust_H23_rfa.json', '23', 'figures/gust_H23.png')
import os
if os.path.exists('results/gust_jcl_dc3_gust.json'):
    G = json.load(open('results/gust_jcl_dc3_gust.json')); E = [v for k, v in G.items() if k != 'Fg']; H = [e['H'] for e in E]
    fig, a = plt.subplots(1, 2, figsize=(10, 4.4), constrained_layout=True)
    for x, q, sc, t in ((a[0], 'dMx_min', -1e-3, 'Gust up: extra up-bending'), (a[1], 'dMx_max', 1e-3, 'Rebound: extra down-bending')):
        x.plot(H, [e[q+'_lk']*sc for e in E], 'o-', color=BL, lw=2, ms=8, mec='#ffffff', label='Loads Kernel'); x.plot(H, [e[q]*sc for e in E], 'o--', color=OR, lw=2, ms=8, mec='#ffffff', label='Independent')
        x.set_title(t, loc='left', fontsize=11); x.set_xlabel('Gust gradient H [m]'); x.set_ylim(0); x.set_ylabel('Peak increment of root bending [kNm]')
    a[0].legend(frameon=False, loc='lower right'); fig.savefig('figures/gust_sweep.png', dpi=170); plt.close(fig)
