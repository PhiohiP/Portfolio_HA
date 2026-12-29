"""Start a Part 23 loads and structures study for another aircraft:  python -m vac.kit kit/aircraft/<file>.json <output folder>
Writes design speeds, load factors, V-n data, landing and water loads, and a compliance matrix filtered for the configuration, all rows Open."""
import csv, json, math, os, sys
import numpy as np
from .part23 import parameters, LB, FT, KT
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RHO0, G0 = 0.0023769, 9.80665
sigma = lambda ft: (1-6.8756e-6*ft)**4.2559


def scope(a):
    """Rules this kit covers: 2014 Part 23, normal or commuter propeller aeroplane."""
    if a['mtow_kg']*LB > 19000 or a['passengers'] > 19: raise SystemExit('Outside Part 23 (2014): more than 19,000 lb or 19 passengers. Use Part 25.')
    commuter = a['mtow_kg']*LB > 12500 or a['passengers'] > 9
    if commuter and not a['engines'].startswith('twin'): raise SystemExit('Commuter category needs a multiengine aeroplane (23.3(d)).')
    return 'commuter' if commuter else 'normal'


def gust_n(q, W_kg, S, alt_ft, U, V):
    ws = W_kg*LB/(S*FT**2); mu = 2*ws/(RHO0*sigma(alt_ft)*q['chord_ft']*q['a']*32.174); return .88*mu/(5.3+mu)*U*V*q['a']/(498*ws)


def first_checks(a):
    fl = a.get('floats'); q = parameters(a['mtow_kg'], a['mlw_kg'], a['wing_area_m2'], a['span_m'], a['vso_kt'], a['clmax_clean'], fl['deadrise_deg'] if fl else 20.)
    cat = scope(a); r = {k: q[k] for k in ('WS_psf', 'AR', 'a', 'VS_kt', 'VA_kt', 'VC_kt', 'VD_kt', 'n_pos', 'n_neg', 'gust_H_m')}; r['category'] = cat
    if cat == 'commuter': r['VB_kt'] = q['VB_kt']
    r['flutter_clear_kt'] = 1.2*q['VD_kt']; r['flutter_clear_ms'] = 1.2*q['VD_kt']/KT
    for tag, W in (('mtow', a['mtow_kg']), ('light', a['light_kg'])):
        r[f'gust_VC_{tag}'] = 1+max(gust_n(q, W, a['wing_area_m2'], h, 50, q['VC_kt']) for h in (0, 12000, 20000)); r[f'gust_VD_{tag}'] = 1+max(gust_n(q, W, a['wing_area_m2'], h, 25, q['VD_kt']) for h in (0, 12000, 20000))
    r['governs'] = 'gust' if max(r['gust_VC_light'], r['gust_VC_mtow']) > r['n_pos'] else 'manoeuvre'
    r['sink_ms'] = q['sink_fps']/FT; r['landing_energy_kJ'] = .5*a['mlw_kg']*r['sink_ms']**2/1e3
    if fl:
        r['water_n_step'] = q['nw_twin'] if fl['count'] == 2 else q['nw_single']; r['float_reserve'] = fl['count']*fl['volume_each_m3']*1000/a['mtow_kg']-1; r['float_volume_needed_m3'] = 1.8*a['mtow_kg']/1000/fl['count']
    return r, q


def not_applicable(a):
    """paragraph -> reason. Everything not listed stays in the matrix."""
    fl = a.get('floats'); N = {'23.365': 'Unpressurised cabin.', '23.571': 'Unpressurised cabin.'} if not a['pressurised'] else {}
    if a['wing_bracing'] == 'cantilever': N['23.369'] = 'Cantilever wing.'
    if not a['canard']: N['23.302'] = 'Conventional tail.'
    if not a['winglets_or_outboard_fins']: N['23.445'] = 'No outboard fins or winglets.'
    if not a['speed_brakes']: N['23.373'] = 'No speed control devices.'
    if not a['slots_or_spoilers']: N['23.459'] = 'No slots or spoilers.'
    if a['nose_or_tail_wheel'] == 'nose': N['23.497'] = 'Nose wheel.'
    else: N['23.499'] = 'Tail wheel.'
    if not a['skis']: N['23.505'] = 'No skis.'
    if 'jet' not in a['engines']: N['23.562'] = 'Commuter: the rule covers jets only.' if scope(a) == 'commuter' else None
    if scope(a) == 'commuter': N['23.572'] = 'Commuter: 23.574 applies.'
    else: N['23.574(a)'] = N['23.574(b)'] = 'Commuter category only.'
    if 'on the wing' in a['engines']: N['23.629(d)'] = 'Large concentrated masses on the wing.'
    if not fl:
        for p in ('23.521', '23.523', '23.525', '23.527', '23.529(a)', '23.529(b)', '23.529(c)', '23.531', '23.533', '23.535', '23.537', '23.751(a)', '23.751(b)', '23.753', '23.755', '23.757'): N[p] = 'Landplane.'
    else:
        if fl['count'] == 2: N['23.529(b)'] = 'Twin floats: use 23.529(c).'
        else: N['23.529(c)'] = 'Not twin floats.'
        N['23.755'] = 'Floats, not a hull.'; N['23.537'] = 'No seawings.'
        if not fl.get('auxiliary'): N['23.535'] = N['23.757'] = 'No auxiliary floats.'
    return {k: v for k, v in N.items() if v}


def matrix(a):
    R = list(csv.DictReader(open(os.path.join(HERE, 'compliance/matrix.csv')))); N = not_applicable(a); out = []
    # rows the reference study closed as not applicable carry no means of compliance, so they come back as "To decide"
    for r in R:
        r = dict(r); was_na = r['applies'] != 'Yes'
        if r['paragraph'] in N: r.update(applies='No', means_of_compliance='', what_can_close_it='Not applicable', status='Closed: N/A', note=N[r['paragraph']])
        else: r.update(applies='To decide' if was_na else 'Yes', what_can_close_it='To decide' if was_na else r['what_can_close_it'], status='Open', note='The reference study marked this not applicable. Decide for this aircraft.' if was_na else '')
        out.append(r)
    return out


def vn(a, q, W_kg, alt_ft):
    """Manoeuvre and gust envelope at one weight and altitude: speed [KEAS], n+, n-, gust n+ and n- at VC and VD."""
    vs = math.sqrt(2*W_kg*LB/(a['wing_area_m2']*FT**2)/(RHO0*a['clmax_clean']))*.592484; V = np.linspace(0, q['VD_kt'], 200)
    up = np.minimum((V/vs)**2, q['n_pos']); dn = np.where(V <= q['VC_kt'], np.maximum(-(V/vs)**2, q['n_neg']), q['n_neg']*(q['VD_kt']-V)/(q['VD_kt']-q['VC_kt']))
    return V, up, dn, [(v, u, gust_n(q, W_kg, a['wing_area_m2'], alt_ft, u, v)) for v, u in ((q['VC_kt'], 50), (q['VD_kt'], 25))]


def report(a, r):
    L = [f"# {a['name']}: first Part 23 checks", '', f"Basis: 14 CFR Part 23, 2014 text, {r['category']} category. Hand formulas from the rule, before any flexible-aircraft analysis.", '', '| Item | Value | Rule |', '|---|---|---|']
    add = lambda n, v, p: L.append(f'| {n} | {v} | {p} |')
    add('Design cruising speed VC, minimum', f"{r['VC_kt']:.0f} kt EAS", '23.335(a)'); add('Design dive speed VD, minimum', f"{r['VD_kt']:.0f} kt EAS", '23.335(b)'); add('Manoeuvring speed VA', f"{r['VA_kt']:.0f} kt EAS", '23.335(c)')
    if 'VB_kt' in r: add('Rough-air speed VB, upper simple route', f"{r['VB_kt']:.0f} kt EAS", '23.335(d)')
    add('Manoeuvre load factor', f"{r['n_pos']:+.2f} / {r['n_neg']:.2f}", '23.337'); add('Gust load factor at VC, maximum / light weight', f"{r['gust_VC_mtow']:.2f} / {r['gust_VC_light']:.2f}", '23.341'); add('Which one sizes the wing first', r['governs'], '')
    add('Must be clear of flutter to 1.2 VD', f"{r['flutter_clear_kt']:.0f} kt, {r['flutter_clear_ms']:.0f} m/s EAS", '23.629(c)'); add('Landing sink speed', f"{r['sink_ms']:.2f} m/s, {r['landing_energy_kJ']:.0f} kJ to absorb", '23.473(d)')
    if 'water_n_step' in r: add('Water load factor at the step', f"{r['water_n_step']:.2f}", '23.527'); add('Float buoyancy reserve', f"{100*r['float_reserve']:.0f}% (80% needed, {r['float_volume_needed_m3']:.2f} m3 per float)", '23.751(a)(1)')
    pub = a.get('published', {}).get('VMO_kcas')
    if pub: L += ['', f"Published VMO is {pub} kt against the default minimum VC of {r['VC_kt']:.0f} kt. 23.335(a)(3) lets VC drop to 0.9 VH, so a lower published value is not a contradiction."]
    L += ['', 'Assumed inputs: '+(', '.join(a['assumed']) or 'none')+'.', '', 'Not checked here: everything that needs a structural model. See `kit/ADAPT.md`.']; return '\n'.join(L)+'\n'


def main(path, out):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    a = json.load(open(path)); r, q = first_checks(a); os.makedirs(out, exist_ok=True); M = matrix(a)
    open(f'{out}/first_checks.md', 'w').write(report(a, r)); json.dump(r, open(f'{out}/first_checks.json', 'w'), indent=1)
    w = csv.DictWriter(open(f'{out}/matrix.csv', 'w', newline=''), M[0].keys(), lineterminator='\n'); w.writeheader(); w.writerows(M)
    fig, ax = plt.subplots(1, 2, figsize=(10, 4), sharey=True, constrained_layout=True)
    for x, (t, W) in zip(ax, (('Maximum weight', a['mtow_kg']), ('Light', a['light_kg']))):
        V, up, dn, g = vn(a, q, W, 12000); x.fill_between(V, dn, up, color='#dbe8f7', lw=0); x.plot(np.r_[V, V[-1]], np.r_[up, dn[-1]], color='#1f5fa8', lw=1.5); x.plot(V, dn, color='#1f5fa8', lw=1.5)
        for s in (1, -1): x.plot([0]+[v for v, *_ in g], [1]+[1+s*d for *_, d in g], color='#e2571e', lw=1.5)
        x.plot([g[-1][0]]*2, [1-g[-1][2], 1+g[-1][2]], color='#e2571e', lw=1.5); x.axhline(0, color='#999', lw=.6); x.set_title(f'{t}, {W:,.0f} kg', loc='left', fontsize=11); x.set_xlabel('Speed [kt EAS]'); x.spines[['top', 'right']].set_visible(False); x.set_xlim(0, q['VD_kt']*1.03)
    ax[0].set_ylabel('Load factor'); ax[0].text(8, r['n_pos']+.08, 'Manoeuvre', color='#1f5fa8'); ax[0].text(q['VC_kt']*.45, -1.75, 'Gust, 12,000 ft', color='#e2571e'); fig.savefig(f'{out}/vn.png', dpi=140); plt.close(fig); return r, M


if __name__ == '__main__':
    r, M = main(*sys.argv[1:3]); print(open(f'{sys.argv[2]}/first_checks.md').read()); from collections import Counter; print(Counter(m['status'] for m in M), 'to decide:', [m['paragraph'] for m in M if m['applies'] == 'To decide'])
