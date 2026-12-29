import json, numpy as np
from vac.hydro import Floats, verdict
from vac.ground import STEP
from vac.aircraft import PUB
HE = np.radians(np.arange(0, 17, 2.)); FOAM = np.r_[np.zeros(8), .3, .7]; F = Floats(nx=50, ny=8, nz=12)
V = lambda pr, n, foam: verdict(F.curve(PUB['mtow'], (-STEP+.154, 2.75), pr, n, heel=HE, foam=foam))
def test_full_foam_equals_intact():
    a, b = V((7, 8), 10, np.ones(10)), V((), 10, None); assert abs(a['max_arm']-b['max_arm']) < .02 and abs(a['trim']-b['trim']) < .1
def test_zero_foam_equals_plain_flooding():
    a, b = V((0, 1), 10, np.zeros(10)), V((0, 1), 10, None); assert a == b or np.isclose(a['max_arm'], b['max_arm'])
def test_foam_saves_the_worst_stern_pair():
    assert not V((8, 9), 10, None)['floats']; v = V((8, 9), 10, FOAM); assert v['floats'] and v['max_arm'] > .1 and v['heel'] < 10
def test_stored_result_has_no_failures():
    T = json.load(open('results/float_fix.json'))['table']
    for k in ('base', 'CG 0.2 m higher', 'light, 5,100 kg'): d = T[f'(0.3, 0.7)|{k}']; assert not d['capsize'] and not d['short']
