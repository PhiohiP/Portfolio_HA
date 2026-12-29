"""The CAD model behind the web workbench must match the study geometry, and its numbers must match the study results."""
import json, struct, numpy as np
from vac.aircraft import PUB
b = open('sim/web/model.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; G = json.loads(b[20:20+n]); N = {q['name']: q for q in G['nodes']}
def ext(names):
    lo, hi = np.full(3, 9e9), np.full(3, -9e9)
    for k in names: q = N[k]; h = np.array(q['extras']['size'])/2; c = np.array(q['translation']); lo, hi = np.minimum(lo, c-h), np.maximum(hi, c+h)
    return lo, hi
def test_unique_parts(): assert len(N) == len(G['nodes']) > 400
def test_wing_span_and_float_length():
    lo, hi = ext([k for k in N if k.startswith('W-TIP')]); assert abs(hi[1]-lo[1]-PUB['b']) < .06
    lo, hi = ext([k for k in N if k.startswith(('FL-D', 'FL-H')) and k.endswith('.R')]); assert abs(hi[0]-lo[0]-PUB['float_len']) < .03 and abs((lo[1]+hi[1])/2*2-PUB['float_spacing']) < .01
def test_overall_length(): lo, hi = ext([k for k in N if k.startswith(('F-', 'V-', 'H-'))]); assert abs(hi[0]-lo[0]-PUB['length']) < .45
def test_bulkheads_per_variant():
    for v in (4, 6, 8, 10): assert sum(q['extras'].get('variant') == v for q in N.values()) == 2*(v-1)
def test_web_numbers_are_the_study_numbers():
    D, A, S = (json.load(open(f)) for f in ('sim/web/study.json', 'results/loads.json', 'results/strength.json')); assert D['load']['gust']['M'] == round(A['bending']['max'][0]/1e3) and D['load']['gust']['n'] == A['bending']['imax'][0][5] and np.allclose(D['strength']['margins']['compression'], S['margins']['compression'], atol=1e-3)
