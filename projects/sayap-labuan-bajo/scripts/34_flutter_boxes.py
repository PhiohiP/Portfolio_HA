"""Balanced-aileron flutter speed against chordwise wing boxes and elastic modes, critical case (maximum weight, full fuel, 20,000 ft). About 5 minutes."""
import json, sys
from vac import aircraft as ac; ac.use_phase4_sizing(); import vac.controls as ct; from vac.controls import *
C = cases(NOM); p = dict(NOM, k_mount=.60); out = []
for nc, n in ((8, 45), (8, 60), (8, 80), (12, 60), (16, 60)):
    ct.NC.update(win=nc); ct._q.clear(); r = [Free(p, C['A4 MTOW, full fuel'], 6096., n=n, ctl={x: (f, 1.) for x in ('aileronR', 'aileronL')}).first(lo=140., hi=230., tol=.25)[0] for f in (.15, 3.25)]; out.append(dict(boxes=nc, modes=n, free=r[0], hinge=r[1])); print(out[-1], flush=True)
json.dump(out, open('results/flutter_boxes.json', 'w'), indent=1)
