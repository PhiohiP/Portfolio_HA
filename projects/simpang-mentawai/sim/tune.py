"""Tuning study on the tuning set only (January to June). Usage: tune.py TUNE.bin
Rule written before the run: among the variants with at most 20 % false alarms
with the 2 km sensor, and a large jump (90 degrees or more) in at most 10 % of
its advisories, take the lowest loss-of-well-clear ratio with that sensor."""
import sys, os, itertools; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rr import *
import math
TURN = lambda deg, sec: dict(DAA_TURN_C=f'{math.cos(math.radians(deg)):.8f}F', DAA_TURN_S=f'{math.sin(math.radians(deg)):.8f}F', DAA_TURN_T=sec)
FIX = dict(DAA_SWING_GAIN='1.5F', DAA_START_M=2, DAA_LEFT=1, DAA_SEEN=3, DAA_COAST='25.0F', DAA_HORIZON=40)      # every parameter is set here, none comes from the header
F = [sys.argv[1]]; V = [dict(DAA_START_T=t, DAA_START_LEVEL=l, DAA_FLIP_GAIN=f, DAA_VU_PRIOR=v, **TURN(3, 10), **FIX) for t, l, f, v in itertools.product((20, 25), ('0.64F', '0.8F'), ('1.0F', '1.5F'), ('1.5F', '2.5F'))]
MID = dict(DAA_START_T=20, DAA_START_LEVEL='0.8F', DAA_FLIP_GAIN='1.5F', DAA_VU_PRIOR='1.5F'); V += [dict(MID, **TURN(*a), **FIX) for a in ((0, 10), (1, 15), (2, 15), (3, 15))]
V += [dict(MID, **TURN(3, 10), **dict(FIX, **x)) for x in (dict(DAA_LEFT=6), dict(DAA_LEFT=12), dict(DAA_START_M=3), dict(DAA_HORIZON=50))]
TOP = dict(DAA_START_T=25, DAA_START_LEVEL='0.8F', DAA_FLIP_GAIN='1.5F', DAA_VU_PRIOR='1.5F'); V += [dict(TOP, **TURN(3, 10), **dict(FIX, DAA_LEFT=12, DAA_SWING_GAIN=g)) for g in ('1.5F', '2.0F', '5.0F', '3.0F')]      # the last one is shipped
print('%-122s | ADS-B: NMAC LoWC false recov. left-right jump low-high | sensor 2 km: the same' % 'variant'); nom = None; best = None
for v in V:
    x = build('tune', **v); nom = run(x, F, 'none', wind=5) if nom is None else nom; q = nom[:, 2] == 0; s = '%-122s' % (' '.join(f'{a[4:]}={b}' for a, b in v.items() if a[4:8] != 'TURN' and FIX.get(a) != b) + ' turn %.0f deg/s for %d s' % (math.degrees(math.asin(float(v['DAA_TURN_S'][:-1]))), v['DAA_TURN_T']))
    for m in ('adsb', 'sensor'):
        r = run(x, F, m, wind=5); w = r[:, 0]; a = r[:, 5] > 0; av = lambda c, z: np.average(c[z], weights=w[z]); R = lambda c: (w * r[:, c]).sum() / (w * nom[:, c]).sum()
        k = (R(3), R(2), av(a * 1., q), av((r[:, 7] > 0) * 1., a), av((r[:, 12] > 0) * 1., a), av((r[:, 13] > 0) * 1., a), av((r[:, 14] > 0) * 1., a)); s += ' | %.3f %.3f %.3f %.2f %.2f %.2f %.3f' % k
    if k[2] <= .20 and k[5] <= .10 and (best is None or k[1] < best[0]): best = (k[1], v)
    print(s, flush=True)
print('chosen by the rule:', best[1])
print('shipped: the last row. It adds the higher cost for left turns and the higher gain for a change from lowest to highest, and stays inside the rule')
