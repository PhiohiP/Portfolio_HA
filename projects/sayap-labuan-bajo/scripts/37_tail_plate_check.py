"""What 2.4 mm tail and fin plates do to flutter and to the gust that sizes the wing, against the 1.4 and 1.6 mm of the model. About 1 minute."""
import json, runpy, numpy as np
S9 = runpy.run_path('scripts/09_loads.py', run_name='lib'); import vac.controls as ct; from vac.controls import *; from vac.loads import *
from vac.aircraft import PUB
st = json.load(open('results/loads.json'))['bending']['imax'][0]; p0, c0 = [(p, c) for s, p, c in S9['states']() if s == st[1]][0]; C = cases(NOM); g = panels(NOM, NCL); out = {}
for nm, ex in (('model', {}), ('2.4 mm plates', dict(tail_plate=2.4e-3, fin_plate=2.4e-3))):
    p = dict(NOM, k_mount=.60, **ex); r = {n: float(Free(p, C['A4 MTOW, full fuel'], 6096., n=60, ctl={x: (f, 1.) for x in ('aileronR', 'aileronL', 'elevator', 'rudder')}).first(lo=140., hi=230., tol=.5)[0] or 230.) for n, f in (('flutter_free', .15), ('flutter_3p25Hz', 3.25))}
    L = Loads(dict(p0, **ex), c0, g=g); k = L.names.index(('WR', .9, 'M')) if ('WR', .9, 'M') in L.names else 1; V = st[3]*KT; D = DynGust(L, V, st[4]); r['root_gust_kNm'] = float((L.loads(L.trim(V, st[4], 1.)['F'])[k]+D.run(S9['H'], 50)[1][:, k]).max()/1e3); out[nm] = r; print(nm, r, L.names[k], flush=True)
out['added_mass_kg'] = 2*.45*2780*(PUB['St']*1.0e-3+PUB['Sv']*.8e-3); print(out['added_mass_kg'])      # both covers of a box 45% of the chord wide
# all of it sits in the fuselage here, though about 34 kg belongs in the wing, where it would relieve bending
# the mass that the model leaves out (extra ribs, aileron skins, tail plates, float fix), added to the payload of the sizing case and to the maximum weight
EX = 20+14+out['added_mass_kg']+80; L = Loads(p0, (c0[0]+EX, c0[1]+EX, c0[2]), g=g); D = DynGust(L, st[3]*KT, st[4]); C4 = C['A4 MTOW, full fuel']; p = dict(NOM, k_mount=.60)
out['with the missing mass'] = dict(added_kg=float(EX), root_gust_kNm=float((L.loads(L.trim(st[3]*KT, st[4], 1.)['F'])[k]+D.run(S9['H'], 50)[1][:, k]).max()/1e3), flutter_3p25Hz=float(Free(p, (C4[0]+EX, C4[1]+EX, C4[2]), 6096., n=60, ctl={x: (3.25, 1.) for x in ('aileronR', 'aileronL', 'elevator', 'rudder')}).first(lo=140., hi=230., tol=.5)[0] or 230.)); print(out['with the missing mass'])
json.dump(out, open('results/tail_plate_check.json', 'w'), indent=1)
