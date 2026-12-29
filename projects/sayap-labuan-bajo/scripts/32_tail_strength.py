"""First strength check of tailplane and fin boxes, and combined tail loads for a fin-mounted tailplane (23.427(c)). A few seconds.
Boxes as in the stiffness model: 45% chord wide, 0.85 x 12% chord high, smeared plates of 1.4 mm (tailplane) and 1.6 mm (fin). Root sections only."""
import json, numpy as np
from scipy.optimize import brentq
from vac.aircraft import *
TE = json.load(open('results/tail_engine.json')); FC = json.load(open('results/flaps_controls.json')); out = {}
arm = lambda b, cr, ct: b*(cr+2*ct)/(cr+ct)/3                                       # centre of area of a trapezoid, from its root
ah, av = arm(PUB['bt']/2, PUB['ctr'], PUB['ctt']), arm(PUB['bv'], PUB['cvr'], PUB['cvt'])
from functools import lru_cache; from vac import panel as pn
PL = json.load(open('results/panel_layout.json')); KT = PL['tail_bay']['k']*(1-(1-PL['clamp'])*2*(1-1/np.sqrt(pn.FIX))); out['twist_factor'] = KT          # stringer twist from a shell run of the tail's own 2.4 mm panel, ribs every 250 mm
@lru_cache(None)
def al(t): return pn.best(t, rib=.25, kcol=KT)[0]
def box(c, t, M):
    h, w = .85*.12*c, .45*c; s = 1.5*M/(h*w*t); a = al(t); need = brentq(lambda x: x*al(x)-1.5*M/(h*w), 1.2e-3, 9e-3) if 1.5*M/(h*w) > 1.2e-3*al(1.2e-3) else 1.2e-3; return dict(stress=s/1e6, allowable=a/1e6, margin=a/s-1, plate_needed_mm=need*1e3)
dn = max(TE['design_tail']['up'], -TE['design_tail']['down']); Mh = dn/2*ah; out['tailplane, design plate'] = dict(plate_mm=2.4, **box(PUB['ctr'], 2.4e-3, Mh)); out['tailplane'] = dict(load=dn, M=Mh, arm=ah, plate_mm=1.4, **box(PUB['ctr'], 1.4e-3, Mh))
pct = TE['design_tail']['other_side_percent']/100; roll = dn/2*(1-pct)*ah; out['unsymmetrical_roll'] = roll                         # 23.427(a), (b): 100% on one side, pct on the other
f1, f2 = TE['fin']['rudder kick at VA'], max(q['fin'] for q in FC['sideslip'])
for k, f in (('fin, rudder kick at VA', f1), ('fin, commuter sideslip estimate at VD', f2)): M = f*av+roll; out[k] = dict(load=f, M=M, arm=av, plate_mm=1.6, **box(PUB['cvr'], 1.6e-3, M))
out['fin, commuter sideslip estimate, design plate'] = dict(plate_mm=2.4, **box(PUB['cvr'], 2.4e-3, f2*av+roll)); out['aft_fuselage_lateral'] = dict(rudder_kick=f1*TE['slopes']['l_v'], sideslip=f2*TE['slopes']['l_v'])      # fin load times arm to the centre of gravity, no inertia relief
if __name__ == "__main__": [print(k, v) for k, v in out.items()]
if __name__ == "__main__": json.dump(out, open('results/tail_strength.json', 'w'), indent=1)
