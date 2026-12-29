"""How the assumed strut spacing moves fuselage loads (static bow and stern landings)."""
import json, numpy as np, vac.ground as gr
from vac import aircraft as ac, water as wt
from vac.loads import *
ac.use_phase4_sizing(); C = cases(NOM); case = C['A2 payload, no fuel']; L = Loads(NOM, case); base = L.trim(1.2*59*KT, 0., 2/3)['F']; W = case[0]; out = {}
for s in ((-1.0, .8), (-1.6, 1.2), (-2.2, 1.6)):
    gr.STRUT = s; I = gr.Impact(L, L.cg[0]); ry = np.sqrt(I.Mr[4, 4]/W)
    for k, x in (('bow', -.8*wt.LF), ('stern', .85*wt.LA)):
        n = wt.nw(W, 59, 20., .8*float(wt.k1(x, -gr.STEP)), (x+gr.STEP)/ry); v = I.static([((gr.STEP+x, y, gr.Z_KEEL), (0, 0, n*W*G0/2)) for y in (2.105, -2.105)], base)[0]
        q = {nm[0]: round(float(v[3*i+1])/1e3, 1) for i, nm in enumerate(L.names) if 'fuselage' in nm[0]}; out[f'{s} {k}'] = q; print(s, k, q)
json.dump(out, open('results/strut_sensitivity.json', 'w'))
