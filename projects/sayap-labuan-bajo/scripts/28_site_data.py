"""Data behind the website: flooding poses, strength, flutter, fatigue and critical loads, written to sim/web/study.json. About 1 minute."""
import csv, json, itertools, numpy as np
from vac.hydro import *; from vac.ground import STEP; from vac.aircraft import PUB
from vac import kit
r2 = lambda x, k=3: [round(float(v), k) for v in x]
F = Floats(nx=94, ny=10, nz=12); HE = np.radians(np.arange(0, 17, 1.)); fl = {}
for n in (4, 6, 8, 10):
    for tag, foam in (('none', None),)+((('foam', np.r_[np.zeros(8), .3, .7]),) if n == 10 else ()):
        for cg, dx in (('aft', .154), ('fwd', -.154)):
            d = {}
            for p in [()]+[(i,) for i in range(n)]+list(itertools.combinations(range(n), 2)):
                v = verdict(F.curve(PUB['mtow'], (-STEP+dx, 2.75), p, n, heel=HE, foam=foam)); d['-'.join(map(str, p))] = r2([v['heel'], v['trim'], v['wl'], v['max_arm']]) if v['floats'] else None
            fl[f'{n}|{tag}|{cg}'] = d
lo = [F.p[F.ix == i][:, 2].min() for i in range(94)]; hi = [F.p[F.ix == i][:, 2].max() for i in range(94)]; edges = {n: r2([F.x[0]-F.dx/2]+[(F.x[i]+F.x[i+1])/2 for i in range(93) if int(F.cum[i]*n-1e-9) != min(int(F.cum[i+1]*n-1e-9), n-1)]+[F.x[-1]+F.dx/2]) for n in (4, 6, 8, 10)}
s = json.load(open('results/strength.json')); fa = json.load(open('results/fatigue.json')); W = json.load(open('results/water_ground.json')); c = json.load(open('results/controls.json')); band = json.load(open('results/aileron_band.json')); a = json.load(open('kit/aircraft/n219_class.json')); _, q = kit.first_checks(a)
ail = [[x['tag'][1], x['tag'][2], None if x['V'] > 900 else x['V']] for x in c['runs'] if isinstance(x['tag'], list) and x['tag'][0] == 'aileron']
D = dict(float=dict(x=r2(F.x), lo=r2(lo), hi=r2(hi), edges=edges, cg_x=-STEP, cg_z=2.75, pose=fl), strength=dict(y=r2(s['y'], 2), t=r2(np.array(s['t_eq'])*1e3, 2), margins={k: r2(v) for k, v in s['margins'].items()}),
         fatigue=dict(base=fa['worst']['safe_life_h'], sens=fa['sens'], damage=fa['worst']['damage'], crack=[r2(fa['crack']['as sized']['a'][::10], 2), r2(fa['crack']['as sized']['h'][::10], 0)]), flutter=dict(VD=c['VD'], V12=c['V12'], aileron=ail), aircraft=a, part23=dict(chord_ft=q['chord_ft'], a=q['a'], VC=q['VC_kt'], VD=q['VD_kt']))
A = json.load(open('results/loads.json')); FF = json.load(open('results/full_flutter.json')); TE = json.load(open('results/tail_engine.json')); B = A['bending']; ft_ = lambda h: f"{round(h*3.28084/1000)*1000:,} ft"
def case(r): fuel = 'no fuel' if 'payload only' in r[1] or 'light' in r[1] else 'with fuel'; return f"{r[5]:.2f} g, {r[2]:,} kg, {fuel}, {ft_(r[4])}"
top = B['imax'][0]; low = B['imin'][0]; mp = B['family']['Manoeuvre +']['max'][0]/1e3; wr = [W[k+' all']['bending'][1][0]/1e3 for k in ('Water', 'Ground')]
D['load'] = dict(gust=dict(M=round(B['max'][0]/1e3), n=top[5], text=case(top)), man=dict(M=round(mp), n=A['nlim'][0], text=f"{A['nlim'][0]:.2f} g"), down=dict(M=round(B['min'][0]/1e3), n=low[5], text=case(low)), water=dict(M=round(min(wr[0], -1)), n=4.16, text='4.16 g at the step, most fuel'), waft=[round(W['Water Aft fuselage bending'][k]/1e3) for k in ('max', 'min')], wfwd=[round(W['Water Forward fuselage bending'][k]/1e3) for k in ('max', 'min')], aft=[round(A['Aft fuselage bending'][k]/1e3) for k in ('max', 'min')], fwd=[round(A['Forward fuselage bending'][k]/1e3) for k in ('max', 'min')], tail=[round(v/1e3) for v in (TE['design_tail']['up'], -TE['design_tail']['down'])], fin=round(max(TE['fin'].values())/1e3, 1))
import vac.aircraft as ac; t_ = np.array(s['t_eq']); D['strength']['exp'] = r2(1+np.log(ac.allowable(t_*1.03)/ac.allowable(t_*.97))/np.log(1.03/.97), 2)
D['flutter'].update(locked=round(min(q['V'] for q in FF['full'])), whirl=round(min(q[k] for q in FF['whirl'] for k in ('1600', '2000', '2200') if q['k'] == .6 and q[k])))
D['fatigue'].update(life=round(fa['crack']['as sized']['life_h']), repeat=round(fa['crack']['as sized']['inspect_h']))
TC = json.load(open('results/tail_combined.json')); D['tail'] = dict(root=[[q['plate_mm'], round(q['basic'], 2)] for q in TC['tail_root'] if q['plate_mm'] in (1.4, 1.8, 2.4)], kg=round(json.load(open('results/tail_plate_check.json'))['added_mass_kg']))
for f_ in ('sim/web/study.json',): json.dump(D, open(f_, 'w'), separators=(',', ':'))
json.dump(M, open('sim/web/matrix.json', 'w'), separators=(',', ':')) if False else None; print(D['load'], D['strength']['exp'][::4]); print({k: sum(v is None for v in d.values()) for k, d in fl.items()}, edges[10], fl['10|foam|aft']['8-9'], fl['10|foam|aft'][''])
