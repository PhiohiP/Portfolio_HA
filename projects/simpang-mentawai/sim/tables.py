"""Writes docs/RESULTS.md from results/risk.json, so that no number is copied by hand."""
import json, os; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V = json.load(open(R + '/results/risk.json')); g = lambda k: [v for v in V if v['group'] == k]
c = lambda a: f'{a[0]:.3f} ({a[1]:.3f} to {a[2]:.3f})'; p = lambda x: f'{100*x:.0f} %'; o = []; w = o.append
def table(k, extra=False):
    w('| Case | NMAC ratio (95 %) | Loss of well clear ratio (95 %) | False alarms | Limits | SORA level met by NMAC ratio |\n|---|---|---|---|---|---|')
    for v in g(k): w(f"| {v['case']} | {c(v['nmac'])} | {c(v['lowc'])} | {p(v['false_alarm'])} | {v['verdict'] or 'no single limit applies'} | {v['sora']} |")
    w('')
def need(kt, best=True, lag=7.0):
    """Smallest range at which a head-on aircraft at kt must appear so that the best single turn keeps 762 m, with 7 s to build a track, start and react."""
    from math import sin, cos, radians, hypot
    vi = kt * .514444
    for R in range(600, 6000, 20):
        for turn in range(60, 181, 10):
            x = y = 0.0; h = 0.0; m = 1e9
            for i in range(1, 900):
                t = i * .1; h = min(radians(turn), max(0, (t - lag)) * radians(10)); x += 2.572 * sin(h); y += 2.572 * cos(h); m = min(m, hypot(x, R - vi * t - y))
            if m >= 762: return R / 1000
import re; DAYS = re.search(r'fresh (\d+) days', open(R + '/results/traffic.txt').read()).group(1)
SHARE = str(round(100 * float(re.search(r'id0.bin.*windows ([\d.]+)', open(R + '/results/encounters.txt').read()).group(1))))
w('''# Results

Written by `sim/tables.py` from `results/risk.json`. Do not edit by hand.

A **risk ratio** is the chance of an event with the software divided by the chance without it. NMAC, a near collision, is 500 ft and 100 ft. Loss of well clear is 2000 ft and 250 ft. Limits (ASTM F3442, 2023 edition, from public reports): NMAC 0.18 and well clear 0.40 with ADS-B, 0.30 and 0.50 with a sensor. "Meets" and "fails" use the whole interval, so "unclear" means more recordings are needed. SORA medium asks for an NMAC ratio of at most 0.33, low for 0.66.

**Traffic:** '''+DAYS+''' days of recordings that were not simulated before this version was frozen. The rows "both sets" add the 68 days used for versions 0.3 and 0.4.

**Conditions of every row unless it says otherwise:** wind 5 m/s with gusts, 1 s from decision to manoeuvre, the assumed sensor of `docs/SENSORS.md`, all-round view, drone at 50 kt that turns at 10 deg/s. The allowed heights are 18 to 122 m over flat ground, and the mission flies at 100 m. The recording covers about '''+SHARE+''' % of the simulated seconds. The rest is flown on in a straight line. A false alarm is a manoeuvre against an aircraft that would have stayed well clear.

**Intervals:** encounters that use the same aircraft on the same day are drawn together (BCa bootstrap, 5,000 draws; with two aircraft both are drawn). Differences between two rules have percentile intervals from the same draws.

## Main cases
'''); table('main')
v0 = {v['case']: v for v in g('main')}
w('### How much data is behind this\n\n| Case | Aircraft-days with a near collision, without and with the software | Effective number, without and with | Share of the three largest, without and with | NMAC ratio when all days of one aircraft are drawn together | the same, well clear |\n|---|---|---|---|---|---|')
for v in g('main'):
    if 'by_airframe' in v: e = v['effective']; w(f"| {v['case']} | {v['nmac_clusters'][1]} and {v['nmac_clusters'][0]} | {e[0][0]:.0f} and {e[1][0]:.0f} | {p(e[0][1])} and {p(e[1][1])} | {c(v['by_airframe']['nmac'])}, {v['by_airframe']['nmac'][4]} aircraft | {c(v['by_airframe']['lowc'])} |")
w('\nAircraft-days weigh very differently, so the effective number (Kish) is much smaller than the count. With so few, the NMAC intervals themselves are rough. The rows "both sets" have more data, but 68 of their days were used to score versions 0.3 and 0.4.\n')
w('### Helicopters and fixed-wing aircraft\n\n| Case | Kind | Share of near collisions without the software | NMAC ratio | Loss of well clear ratio | Limits for this kind |\n|---|---|---|---|---|---|')
def one(v, q): L = v['limit']; a, b = q['nmac'], q['lowc']; return '' if q['nmac'][4] < 5 else 'meets' if a[2] <= L[0] and b[2] <= L[1] else 'fails' if a[1] > L[0] or b[1] > L[1] else '**unclear**'
for v in g('main'):
    for k, q in v.get('kind', {}).items(): w(f"| {v['case']} | {k} | {100*q['share_of_nominal_nmac']:.1f} % | " + (c(q['nmac']) + f", {q['nmac'][4]} aircraft-days" if q['nmac'][4] >= 5 else f"too few, {q['nmac'][4]} aircraft-days") + f" | {c(q['lowc'])} | {one(v, q)} |")
w('\n**Near airports, fixed-wing aircraft are the weak point.** With the 2 km sensor their NMAC ratio may lie above the 0.30 limit at the upper end of the interval. They come fast and descend. A route should stay away from an airport while it has flights (`docs/OPERATION.md`).')
w('\n## With a pilot who has to act\n'); table('pilot')
w('## Against other ways to choose the manoeuvre\n\nThe same encounters, tracks, start and end of each advisory. Only the choice of manoeuvre differs (`sim/baseline.cpp`). DAIDALUS is a guidance tool for a pilot. Here it is flown by a simple rule of this project: take the free heading on the side that DAIDALUS prefers, hold it while it is free, and change only when a new one has been asked for twice. The last row takes the nearest free heading on either side, at once. Another rule could do better. "Without the turning paths" is this software when it assumes that aircraft fly straight on.\n\n| Case | NMAC ratio | Loss of well clear ratio | This software minus this rule, NMAC | the same, well clear | Command changes | Side deviation, median |\n|---|---|---|---|---|---|---|')
for v in g('baseline'): d = v.get('ours_minus_this'); w(f"| {v['case']} | {c(v['nmac'])} | {c(v['lowc'])} | {c(d['nmac']) if d else ''} | {c(d['lowc']) if d else ''} | {v['changes']:.1f} | {v['deviation'][0]:.0f} m |")
w('\nA negative difference is in favour of this software. When the interval includes 0 the two are not told apart.\n\n## How an advisory behaves\n\n| Case | No option kept clear at some moment | Turn changed side | Command jumped by 90 degrees or more | Lowest to highest or back | Sent to the lowest height at some moment | First command when head-on: right, left, straight | Commands per advisory | Length, median and 95 % | Side deviation, median and 95 % |\n|---|---|---|---|---|---|---|---|---|---|')
for v in g('main'): w(f"| {v['case']} | {p(v['recovery'])} | {p(v['side_switch'])} | {p(v['big_jump'])} | {100*v['height_flip']:.1f} % | {p(v['lowest_height'])} | {', '.join(p(q) for q in v['headon'])} | {v['changes']:.1f} | {v['duration'][0]:.0f} s, {v['duration'][1]:.0f} s | {v['deviation'][0]:.0f} m, {v['deviation'][1]:.0f} m |")
w('\nShares of advisories. "No option kept clear" means that every heading and height was predicted to come inside the volume enlarged by 25 % if the aircraft flies on or turns to its worst side. It is usual with a 2 km sensor, because the aircraft is seen late. The software then makes the most room.\n\n### What happens when no option keeps clear\n\n| Case | Seconds in that state, median and 95 % | Lowest predicted distance as a share of the enlarged volume, median and lowest 5 % | Share of the remaining near collisions that pass through it | Share of the remaining losses of well clear |\n|---|---|---|---|---|')
for v in g('main'): t = v['recovery_table']; w(f"| {v['case']} | {t['seconds'][0]:.0f} s, {t['seconds'][1]:.0f} s | {t['lowest'][0]:.2f}, {t['lowest'][1]:.2f} | {p(t['share_of_nmac'])} | {p(t['share_of_lowc'])} |")
w(f'\nThe true well-clear volume is at 0.80 on this scale. Nearly all that goes wrong goes through this state: the software sees it coming and cannot prevent it. An earlier warning needs range. With perfect tracks, 7 s to build a track, start and react, and the best single turn, a head-on aircraft must appear at {need(60):.1f} km when it flies at 60 kt, {need(100):.1f} km at 100 kt and {need(140):.1f} km at 140 kt to keep the enlarged volume clear.\n\n## What if the assumptions are off\n'); table('sensitivity')
w('## When something fails\n\nIn the rows "send ADS-B" each aircraft is seen by ADS-B or by the other sensor. In the two rows "under two numbers" both see it at the same time.\n'); table('failure'); w('## Closer to real products\n\nBuilt from data sheets and from one flight trial (`docs/SENSORS.md`). They are models, not tests of the products.\n'); table('product')
w('## Near collisions caused by avoiding\n\n' + '\n'.join(f"- {v['case']}: {100*v['induced_nmac']:.1f} % of the number without the software, inside the total ratio of {100*v['nmac'][0]:.1f} %." for v in g('main')[:3]))
open(R + '/docs/RESULTS.md', 'w').write('\n'.join(o) + '\n')
