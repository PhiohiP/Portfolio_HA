"""How much sensor does the traffic ask for? Years until one near collision, and
the helicopter traffic at which that becomes one in 100 years, for three sizes of
service. Flight hours = flights out and back x distance / 93 km/h (50 kt). Traffic: results/exposure.txt. Ratios:
results/risk.json. The target of 100 years is a proposal of this project."""
import json, os, re; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); v = {x['case']: x['nmac'] for x in json.load(open(R + '/results/risk.json'))}; e = open(R + '/results/exposure.txt').read(); g = lambda t: float(re.search(t + r'[^|]*\| ([\d.e+]+)', e).group(1)) / 1e5
KNOWN, HELI, DIS = g('Susi Air'), g('each helicopter hour'), g('a disaster'); HOURS = 750; SIZE = [('230 flights, 80 km each way', 230 * 160 / 92.6), ('750 hours', 750), ('620 flights, 108 km each way', 620 * 216 / 92.6)]
OPT = [('no avoidance', 1, 1), ('ADS-B In and this software, half of the aircraft send', *v['half of the aircraft send ADS-B, no other sensor'][::2]), ('the same with the camera of the trial', *v['ADS-B In plus that camera, 50 % of aircraft send ADS-B'][::2]), ('the same with an all-round 2 km sensor', *v['ADS-B In plus 2000 m sensor, 50 % of aircraft send ADS-B'][::2])]
def n(x): return f'{float(f"{x:.2g}"):,.0f}'
print(f'Years until one near collision at {HOURS} flight hours a year\nEquipment | known flights only | and 1 helicopter hour a week | and 10 | a disaster that lasts all year | most helicopter hours a week for one in 100 years (at the upper end of the interval)')
for t, r, u in OPT: q = lambda h: 1 / (HOURS * r * h); m = lambda k: max(0, (1 / (100 * HOURS * k) - KNOWN) / HELI); print(f'{t} | {n(q(KNOWN))} | {n(q(KNOWN + HELI))} | {n(q(KNOWN + 10*HELI))} | {n(q(DIS))} | {m(r):.0f} ({m(u):.0f})' if r < 1 else f'{t} | {n(q(KNOWN))} | {n(q(KNOWN + HELI))} | {n(q(KNOWN + 10*HELI))} | {n(q(DIS))} | {m(r):.1f}')

u = lambda k: v[k][2]; SH = {'ADS-B In and this software': (1.0, u('a fifth of the aircraft send ADS-B, no other sensor'), u('half of the aircraft send ADS-B, no other sensor')), 'the same with the camera of the trial': (u('camera with the spreads of the same trial, all round'), u('ADS-B In plus that camera, 20 % of aircraft send ADS-B'), u('ADS-B In plus that camera, 50 % of aircraft send ADS-B')), 'the same with an all-round 2 km sensor': (u('sensor 2000 m'), u('ADS-B In plus 2000 m sensor, 20 % of aircraft send ADS-B'), u('ADS-B In plus 2000 m sensor, 50 % of aircraft send ADS-B'))}
print('\nHelicopter hours a week x drone hours a year for one near collision in 100 years, at the upper end of the interval, by the share of aircraft that send ADS-B\nEquipment | none | 20 % | 50 %')
for t, q in SH.items(): print(t, '|', ' | '.join(n(1 / (100 * x * HELI)) for x in q))
print('\nThe same as helicopter hours a week, when 20 % send\nEquipment | ' + ' | '.join(f'{t} ({n(h)} hours a year)' if not t.endswith('hours') else t + ' a year' for t, h in SIZE))
for t, q in SH.items(): print(t, '|', ' | '.join(f'{max(0, (1 / (100 * h * q[1]) - KNOWN) / HELI):.1f}' for _, h in SIZE))
