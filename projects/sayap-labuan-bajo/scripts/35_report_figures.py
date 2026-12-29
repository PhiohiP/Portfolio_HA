"""Two single charts for the report and the website, large enough to read on a phone."""
import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size': 15, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': '#e3e2dd', 'axes.edgecolor': '#c9c8c2', 'axes.axisbelow': True, 'figure.dpi': 130})
BL, AQ, OR, INK = '#257de0', '#00b894', '#f5732f', '#1c1c1c'
A = json.load(open('results/loads.json')); y = A['y']; F = A['bending']['family']; fig, a = plt.subplots(figsize=(8, 5.4), constrained_layout=True)
for k, c, l in (('Gust dynamic', BL, 'Gust, dynamic'), ('Gust formula', AQ, 'Gust, rule formula'), ('Manoeuvre +', OR, 'Pull-up')): a.plot(y, np.array(F[k]['max'])/1e3, color=c, lw=3, label=l)
a.set_xlim(0, 9.2); a.set_ylim(0, 510); a.set_xlabel('Distance from the centreline, m'); a.set_ylabel('Up-bending at limit load, kNm'); a.set_title('A gust, not a pull-up, sizes the wing', loc='left', fontsize=17); a.legend(frameon=False); fig.savefig('figures/bending.png'); plt.close(fig)
C = json.load(open('results/controls.json')); r = {tuple(q['tag']): q['V'] for q in C['runs'] if isinstance(q['tag'], list)}; ba = (0., .5, .75, .9, 1.); fig, a = plt.subplots(figsize=(8, 5.4), constrained_layout=True)
for g, c, m in (('aileron', BL, 'o'), ('elevator', OR, 's'), ('rudder', AQ, '^')): a.plot([100*b for b in ba], [min(200, r[(g, .15, b)]) for b in ba], m+'-', color=c, lw=3, ms=9, label=g.capitalize())
a.axhline(C['V12'], color=INK, lw=1.6, ls=(0, (4, 3))); a.text(45, C['V12']-14, 'Required: 163 m/s', color=INK); a.set_ylim(0, 250); a.set_xlabel('Mass balance, %'); a.set_ylabel('Flutter speed, m/s'); a.set_title('Unbalanced controls flutter far too early', loc='left', fontsize=17); a.legend(frameon=False, ncols=3, loc='upper left'); a.text(100, 207, 'search ends at 200', ha='right', fontsize=12, color='#66655f'); fig.savefig('figures/balance.png')
