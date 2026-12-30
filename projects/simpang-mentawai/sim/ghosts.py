"""How often do false tracks alone make the drone turn away? No real aircraft
is ever seen here, so every manoeuvre is caused by a false track.
Usage: ghosts.py ENCOUNTERS.bin"""
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rr import *
x = build('ghost'); n, T = np.fromfile(sys.argv[1], np.int32, 2); K = []
RADAR = dict(range=1990, rsd=1019, ang=.6, ele=8.6, rng_err=0, rng_abs=12)
print('Sensor | false tracks an hour | needless manoeuvres an hour | median length')
for name, k in (('assumed sensor, 2000 m', {}), ('radar of the trial', RADAR)):
    for g in (1, .5, .1, .02):
        r = run(x, [sys.argv[1]], 'sensor', wind=5, miss=1, ghost=g, **k); a = r[:, 5] > 0; q = -np.log(1 - a.mean()) * 3600 / T
        print(f'{name} | {60*g:.0f} | {q:.1f} | {np.median(r[a, 5]):.0f} s'); K.append(q / (60 * g))
print(f'For at most one needless manoeuvre an hour: {1/max(K):.0f} to {1/min(K):.0f} false tracks an hour')
