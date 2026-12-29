import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
BL, OR, AQ, INK, SUB, GR = '#257de0', '#f47230', '#00b894', '#191919', '#666666', '#e1e0d9'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#c3c2b7', 'axes.labelcolor': SUB, 'xtick.color': SUB, 'ytick.color': SUB, 'text.color': INK, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': GR, 'axes.axisbelow': True})
R = json.load(open('results/loads.json')); y = np.array(R['y']); fig, ax = plt.subplots(2, 2, figsize=(11, 8.4), constrained_layout=True)
a = ax[0, 0]; vn = R['vn']; s = R['speeds']; hi, lo = R['nlim']
for f, c, l in (('Gust dynamic', BL, 'Gust, dynamic'), ('Gust formula', AQ, 'Gust, rule formula'), ('Manoeuvre', OR, 'Manoeuvre')):
    q = [(v, n) for k, v, n, W, h in vn if k.startswith(f)]; a.plot([z[0] for z in q], [z[1] for z in q], 'o', ms=4, color=c, alpha=.55, mec='none', label=l)
a.axhline(hi, color=INK, lw=1); a.axhline(lo, color=INK, lw=1); a.text(56, hi+.08, f'+{hi:.2f}', fontsize=9); a.text(56, lo-.32, f'{lo:.2f}', fontsize=9)
for k in ('VA', 'VC', 'VD'): a.axvline(s[k], ymax=.93, color=SUB, lw=.8, ls=(0, (4, 3))); a.text(s[k]+2, -2.95, k, color=SUB, fontsize=9)
a.set_xlim(52, 285); a.set_ylim(-3.1, 5.9); a.legend(frameon=False, ncols=3, loc="lower center", bbox_to_anchor=(.5, .925), fontsize=9, columnspacing=1, handletextpad=.2); a.set_xlabel('Equivalent airspeed [knots]'); a.set_ylabel('Load factor'); a.set_title('Speed and load factor of every case', loc='left', fontsize=11)
a = ax[0, 1]; F = R['bending']['family']
for f, c, l in (('Gust dynamic', BL, 'Gust, dynamic'), ('Gust formula', AQ, 'Gust, rule formula'), ('Manoeuvre +', OR, 'Manoeuvre')):
    a.plot(y, np.array(F[f]['max'])/1e3, color=c, lw=2, label=l); m = np.array(F['Manoeuvre -' if f == 'Manoeuvre +' else f]['min'])/1e3; a.plot(y, m, color=c, lw=2)
a.axhline(0, color=SUB, lw=1); a.set_xlabel('Distance from centreline [m]'); a.set_ylabel('Wing bending, limit [kNm]'); a.set_xlim(0, 9.2); a.legend(frameon=False); a.set_title('Wing bending envelope', loc='left', fontsize=11)
a = ax[1, 0]; C = R['cloud']; k = np.array(C['kind']); M, T = np.array(C['M']), np.array(C['T'])
for m, c, l in ((np.char.startswith(k, 'Gust dynamic'), BL, 'Gust, dynamic'), (np.char.startswith(k, 'Gust formula'), AQ, 'Gust, rule formula'), (np.char.startswith(k, 'Man'), OR, 'Manoeuvre')): a.plot(M[m], T[m], 'o', ms=3.5, color=c, alpha=.5, mec='none', label=l)
a.set_xlabel('Root bending, limit [kNm]'); a.set_ylabel('Root torsion about elastic axis [kNm]'); a.set_title('Root bending and torsion together', loc='left', fontsize=11); a.legend(frameon=False, fontsize=9, loc='upper left', handletextpad=.2); a.set_ylim(-62, 34)
a = ax[1, 1]; g = R['gust']; f, d = np.array(g['dn']), np.array(g['dyn']); a.plot([.6, 3.95], [.6, 3.95], color=SUB, lw=1); a.plot(f, d, 'o', ms=5, color=BL, alpha=.6, mec='none'); a.text(2.62, 2.42, 'equal', color=SUB, fontsize=9); a.set_xlim(.6, 3.95); a.set_ylim(.6, 3.95)
a.set_xlabel('Gust load increment, rule formula [g]'); a.set_ylabel('Gust load increment, dynamic [g]'); a.set_title('Dynamic solution is 3 to 19% above the formula', loc='left', fontsize=11)
fig.savefig('figures/loads.png', dpi=150)
