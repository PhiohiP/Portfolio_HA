"""How often would a near collision happen without the software? Turns the
encounter set into events per flight hour for a given amount of traffic, for
each kind of aircraft apart, because they fly very differently.
Usage: exposure.py ENCOUNTERS.bin TRACKS.npz"""
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rr import *
x = build('exp'); r = run(x, [sys.argv[1]], 'none', wind=5); n, T = np.fromfile(sys.argv[1], np.int32, 2); P = np.fromfile(sys.argv[1], np.float32, offset=8 + 8 * n).reshape(n, T, 6)[:, 150]
z = np.load(sys.argv[2]); typ = {int(g): t for g, t in zip(z['group'], z['type'])}; kind = {int(g): k for g, k in zip(z['group'], z['kind'])}
ty = np.array([typ[int(g)] for g in r[:, 1]]); hel = np.array([kind[int(g)] == 'heli' for g in r[:, 1]]); small = np.isin(ty, ['C208', 'DHC6', 'N219', 'C212'])
AREA = 15000.0                                                  # km2, the islands and the water between them (estimate)
vr = np.hypot(P[:, 3], P[:, 4] - 25.72) * 3.6; w = r[:, 0]; out = {}
print('Kind | mean closing speed, km/h | share of crossings of a 3 km strip with a near collision (aircraft-days) | with loss of well clear')
for name, s in (('helicopter', hel), ('Caravan, Twin Otter, N219, C212', small), ('all', np.ones(len(r), bool))):
    v = w[s].sum() / (w[s] / vr[s]).sum(); pn, pl = np.average(r[s, 3], weights=w[s]), np.average(r[s, 2], weights=w[s]); out[name] = (3 * v * pn, 3 * v * pl)      # encounters were drawn in proportion to closing speed
    print(f'{name} | {v:.0f} | {pn:.4f} ({len(np.unique(r[s & (r[:, 3] > 0), 1]))}) | {pl:.3f}')
def rate(name, hours_a_week, day=84): rho = hours_a_week / day / AREA; return [rho * c * 1e5 for c in out[name]]
print('\nWithout the software, per 100,000 drone flight hours by day over 15,000 km2 | near collisions | losses of well clear')
for t, name, h in (('Susi Air to Rokot: 3 return flights a week, 8 minutes low each way', 'Caravan, Twin Otter, N219, C212', 6 * 8 / 60), ('each helicopter hour a week below 1,200 ft', 'helicopter', 1), ('a disaster: three helicopters, 3 hours a day each', 'helicopter', 63)): a, b = rate(name, h); print(f'{t} | {a:.2g} | {b:.2g}')
