import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
BL, OR, AQ, INK, SUB, GR = '#257de0', '#f47230', '#00b894', '#191919', '#666666', '#e1e0d9'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#c3c2b7', 'axes.labelcolor': SUB, 'xtick.color': SUB, 'ytick.color': SUB, 'text.color': INK, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': GR, 'axes.axisbelow': True, 'axes.titlesize': 11, 'axes.titlelocation': 'left'})
A = json.load(open('results/loads.json')); W = json.load(open('results/water_ground.json')); F = json.load(open('results/float.json')); fig, ax = plt.subplots(2, 2, figsize=(11, 8.4), constrained_layout=True); y = np.array(A['y'])
a = ax[0, 0]
for k, c, l in ((A['bending'], BL, 'Flight'), (W['Water all']['bending'], OR, 'Water'), (W['Ground all']['bending'], AQ, 'Ground')):
    hi, lo = (k['max'], k['min']) if isinstance(k, dict) else k; a.plot(y, np.array(hi)/1e3, color=c, lw=2, label=l); a.plot(y, np.array(lo)/1e3, color=c, lw=2)
a.axhline(0, color=SUB, lw=1); a.set_xlim(0, 9.4); a.set_xlabel('Distance from centreline [m]'); a.set_ylabel('Wing bending, limit [kNm]'); a.legend(frameon=False); a.set_title('Wing bending envelopes')
a = ax[0, 1]; k = W['keep']; t = np.array(k['t']); a.plot(t, k['M'], color=OR, lw=2, label='Flexible aircraft'); a.plot(t, k['base']+(k['static']-k['base'])*np.array(k['p']), color=BL, lw=2, ls=(0, (5, 2)), label='Rigid aircraft, rule load'); a.set_xlim(0, .7); a.set_xlabel('Time after water contact [s]'); a.set_ylabel('Wing root bending [kNm]'); a.legend(frameon=False, loc='lower right'); a.set_title('Step landing at 6,940 kg, most fuel')
a = ax[1, 0]; g = [('Forward fuselage', 'max'), ('Forward fuselage', 'min'), ('Aft fuselage', 'max'), ('Aft fuselage', 'min')]; x = np.arange(4)
for j, (c, l, f) in enumerate(((BL, 'Flight', lambda q, s: A[q+' bending'][s]), (OR, 'Water', lambda q, s: W['Water '+q+' bending'][s]), (AQ, 'Ground', lambda q, s: W['Ground '+q+' bending'][s]))):
    v = [abs(f(q, s))/1e3 for q, s in g]; b = a.bar(x+(j-1)*.27, v, .25, color=c, label=l); [a.text(r.get_x()+r.get_width()/2, h+5, f'{h:.0f}', ha='center', fontsize=8.5) for r, h in zip(b, v)]
a.set_xticks(x, ['Forward,\npositive', 'Forward,\nnegative', 'Aft,\npositive', 'Aft,\nnegative']); a.grid(axis='x', visible=False); a.set_ylim(0, 440); a.set_ylabel('Fuselage bending at the wing [kNm]'); a.legend(frameon=False, ncols=3, loc='upper left'); a.set_title('Fuselage bending, limit')
a = ax[1, 1]; n = np.arange(4, 11)
for q, c, l in (('balanced', BL, 'Balanced float lines'), ('full_bow', OR, 'Bow-heavy float lines')):
    z = np.array([[100*len(F['flood'][f'{q}|{s}|{i}']['lost'])/F['flood'][f'{q}|{s}|{i}']['pairs'] for i in n] for s in ('-0.15', '+0.00', '+0.15')]); a.fill_between(n, z.min(0), z.max(0), color=c, alpha=.18, lw=0); a.plot(n, z[1], 'o-', color=c, lw=2, ms=6, label=l)
a.set_ylim(0, 104); a.set_xticks(n); a.set_xlabel('Compartments per float'); a.set_ylabel('Flooded pairs that capsize [%]'); a.legend(frameon=False); a.set_title('Any two compartments flooded; band = CG range')
fig.savefig('figures/water_ground.png', dpi=150)
