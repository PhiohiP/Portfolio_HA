import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from vac.aircraft import *
BL, OR, INK, SUB, GR = '#257de0', '#f47230', '#191919', '#666666', '#e1e0d9'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#c3c2b7', 'axes.labelcolor': SUB, 'xtick.color': SUB, 'ytick.color': SUB, 'text.color': INK, 'axes.spines.top': False, 'axes.spines.right': False, 'grid.color': GR, 'axes.axisbelow': True})
p = NOM; g = panels(p); C = cases(p); F, node, I = build(p, C['A3 MTOW, payload']); X = np.array(F.xyz); fl = PUB['float_len']; xs = I['xcg']+.35; bow = xs-PUB['step_frac']*fl
def quads(ax, u, v):
    q = []
    for i in range(g['n']):
        a, b, l, m = g['offset_P1'][i], g['offset_P3'][i], g['l'][i], g['offset_l'][i]; s = {k: (a[1]-b[1]) for k in ()}
        c = np.array([a-[.25*l, 0, 0], b-[.25*l, 0, 0], b+[.75*l, 0, 0], a+[.75*l, 0, 0]]); q.append(c[:, [u, v]])
    ax.add_collection(PolyCollection(q, facecolor='#e9f1fb', edgecolor='#9dc8f7', lw=.5))
def beams(ax, u, v):
    for i, j, *_ in F.el: ax.plot(X[[i, j], u], X[[i, j], v], color=INK, lw=1.6, solid_capstyle='round')
    big = [(m, c) for _, m, c, _ in F.mass if m > 100]
    ax.scatter([c[u] for m, c in big], [c[v] for m, c in big], s=[m*.22 for m, c in big], color=OR, zorder=4, edgecolor='white', lw=1.2)
fig, ax = plt.subplots(2, 1, figsize=(8.6, 9.4), gridspec_kw=dict(height_ratios=[2.05, 1]), constrained_layout=True)
quads(ax[0], 1, 0); beams(ax[0], 1, 0); ax[0].invert_yaxis(); ax[0].set_xlabel('y [m]'); ax[0].set_ylabel('x, aft [m]'); ax[0].set_title('Top view: aerodynamic panels (blue), beams (black), masses above 100 kg (orange)', loc='left', fontsize=11)
quads(ax[1], 0, 2); beams(ax[1], 0, 2)
for sg in (1, -1): ax[0].add_patch(plt.Rectangle((sg*PUB['float_spacing']/2-.64, bow), 1.28, fl, fill=False, ec=SUB, ls=(0, (4, 3))))
ax[1].add_patch(plt.Rectangle((bow, -2.56), fl, 1.125, fill=False, ec=SUB, ls=(0, (4, 3)))); ax[1].set_xlabel('x, aft [m]'); ax[1].set_ylabel('z [m]'); ax[1].set_title('Side view: floats dashed, treated as rigid masses', loc='left', fontsize=11)
for a in ax: a.set_aspect('equal'); a.autoscale_view(); a.grid(False)
ax[0].set_ylim(17, -.2); ax[1].set_xlim(-.2, 17); ax[1].set_ylim(-3, 5.2); fig.savefig('figures/model_geometry.png', dpi=160); plt.close(fig)
M = json.load(open('results/model.json')); r = M['clean']
fig, ax = plt.subplots(1, 2, figsize=(10, 4.3), constrained_layout=True, gridspec_kw=dict(width_ratios=[1, 1.15]))
lab = ['In-plane\nbending', '2nd vertical\nbending', '1st\ntorsion']; pub = [5.09/3.2, 13.2/3.2, 18.2/3.2]; our = [r['r_i'], r['r_b2'], r['r_t']]; x = np.arange(3)
ax[0].bar(x-.19, pub, .34, color=BL, label='N219 wind tunnel wing, measured'); ax[0].bar(x+.19, our, .34, color=OR, label='This model')
for i in range(3):
    for d, v in ((-.19, pub[i]), (.19, our[i])): ax[0].text(i+d, v+.1, f'{v:.2f}', ha='center', fontsize=9)
ax[0].set_xticks(x, lab); ax[0].set_ylim(0, 8.2); ax[0].set_ylabel('Frequency / first bending frequency'); ax[0].legend(frameon=False, loc='upper left', fontsize=9); ax[0].set_title('Clean wing: frequency ratios', loc='left', fontsize=11)
for e, c, l in ((True, OR, 'With engine'), (False, BL, 'Without engine')):
    q = [d for d in M['gj'] if d['engine'] == e]; ax[1].plot([d['gj'] for d in q], [d['vf'] for d in q], 'o-', color=c, lw=2, ms=7, mec='white', label=l)
ax[1].axhline(165, color=INK, lw=1); ax[1].text(1.02, 169, 'Published N219 half wing, Nastran: 165', ha='right', fontsize=9); ax[1].axhline(162.8, color=SUB, lw=1, ls=(0, (4, 3))); ax[1].text(1.02, 150, '1.2 VD in this study: 163', ha='right', color=SUB, fontsize=9)
ax[1].set_ylim(60, 340); ax[1].set_xlim(.08, 1.05); ax[1].grid(True); ax[1].legend(frameon=False, loc='upper left'); ax[1].set_xlabel('Torsional stiffness, share of nominal'); ax[1].set_ylabel('Lowest flutter speed, sea level [m/s]'); ax[1].set_title('Half wing: what the published flutter speed implies', loc='left', fontsize=11)
fig.savefig('figures/model_vs_published.png', dpi=160)
