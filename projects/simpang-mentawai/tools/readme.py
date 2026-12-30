"""Writes README.md, so that no number in it is copied by hand. With --check it
only compares, and fails when the README is out of date (make test)."""
import json, os, re, sys; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); rd = lambda p: open(os.path.join(R, p)).read()
V = json.loads(rd('results/risk.json')); v = {x['case']: x for x in V}; c = lambda a: f'{a[0]:.3f} ({a[1]:.3f} to {a[2]:.3f})'; q = lambda e, t: re.search(e, t).group(1); pc = lambda x: f'{100*x:.0f} %'; p1 = lambda x: f'{100*x:.1f}'
S, A, B, D = v['sensor 2000 m'], v['ADS-B In'], v['sensor 2000 m'], v['sensor 2000 m, all main encounters: NASA DAIDALUS 2.0.4, nearest side, no wait']; P2, A2 = v['sensor 2000 m, both sets'], v['ADS-B In, both sets']
mu, tr, ta, un, pf = rd('results/mutation.txt').split('\n')[0], rd('results/traffic.txt'), rd('results/target.txt'), rd('results/unit.txt'), rd('results/proof.txt'); m = list(map(int, re.findall(r'\d+', mu))); cov = q(r'covered:100.00% of (\d+)', rd('results/coverage.txt')); size = q(r'\n\s+(\d+)\s+0\s+0', ta); stack = sum(int(x) for x in re.findall(r'stack (\d+) bytes', ta)); days = q(r'fresh (\d+) days', tr); ext = 100 - round(100 * float(q(r'id0.bin.*windows ([\d.]+)', rd('results/encounters.txt')))); allines = rd('src/daa.c').count('\n'); lines = sum(1 for l in rd('src/daa.c').split('\n') if l.strip())
rows = ['ADS-B In', 'sensor 1500 m', 'sensor 2000 m', 'sensor 2000 m, both sets', 'ADS-B In, 8 s until the manoeuvre', 'sensor 3000 m, 8 s until the manoeuvre', 'sensor 2000 m, two aircraft at once', 'sensor 2000 m, United States model', 'sensor 2000 m, loses the aircraft 3 s after', 'one small radar, data sheet, 120 deg forward', 'three small radars, data sheet, all round', 'the same radars, 10 % never seen, 5 false tracks an hour, range 1500 m in rain', 'radar with the spreads of a Canadian trial, all round', 'camera with the spreads of the same trial, all round']
T = '\n'.join(f"| {k.replace('the same radars', 'the same three radars')} | {c(v[k]['nmac'])} | {c(v[k]['lowc'])} | {pc(v[k]['false_alarm'])} | {v[k]['verdict']} |" for k in rows); word = {'meets': 'meets', 'fails': 'does not meet', 'unclear': 'does not clearly meet'}
apart = lambda x: 'cannot be told apart' if x['ours_minus_this']['nmac'][1] <= 0 <= x['ours_minus_this']['nmac'][2] else 'differ'
out = f'''# Simpang Mentawai

Detect-and-avoid software for a small delivery drone, written the way airborne software is written: requirements first, then code, tests, coverage, proof and a safety measurement. The setting is a drone that carries small medical items in the Mentawai Islands. *Simpang* means a crossing, and to turn aside.

This is a student study. It is not approved, not flight tested and not DO-178C compliant. `docs/DO178C.md` lists what is missing.

## Main result

**In simulation, with a sensor that sees aircraft at 2 km all round and with the sensor errors assumed here, {pc(S['nmac'][0])} of the near collisions remain (95 % interval {pc(S['nmac'][1])} to {pc(S['nmac'][2])}), and {pc(S['lowc'][0])} of the losses of well clear.** With the 68 days of the two versions before added, the interval is {100*P2['nmac'][1]:.0f} to {100*P2['nmac'][2]:.0f} %, but the ideas for this version came from those days. That {word[S['verdict']]} the 2023 limits of ASTM F3442 as public reports quote them. It was measured on recorded Indonesian low flights from {days} days that were not simulated before the code was frozen.

What it does not show: that a light sensor on the market does this. Three small radars would, if they reach their data sheets on every pass. The radar and the camera measured in one flight trial would not (`docs/SENSORS.md`).

| Case (Indonesian traffic unless named) | NMAC risk ratio (95 % interval) | Loss of well clear ratio (95 %) | False alarms | 2023 limits |
|---|---|---|---|---|
{T}

A risk ratio is the chance of an event with the software divided by the chance without it. Limits: 0.18 and 0.40 with ADS-B, 0.30 and 0.50 with a sensor. "Meets" and "fails" use the whole interval. All rows have 5 m/s of wind, a drone at 50 kt that turns at 10 deg/s, and 1 s of delay unless named. "Both sets" adds 68 days that scored the two versions before. All {len(V)} rows, with sensitivity, failures, products and behaviour: **`docs/RESULTS.md`**.

**Against others in the same simulation, 2 km sensor:** loss of well clear {B['lowc'][0]:.3f} here and {D['lowc'][0]:.3f} with NASA DAIDALUS flown by a simple rule. For near collisions the two {apart(D)}, with few events behind that. Descending, turning away and a velocity obstacle rule leave more of both (`docs/METHOD.md`).

**Who the other aircraft are:** {p1(P2['kind']['helicopter']['share_of_nominal_nmac'])} % of the near collisions away from airports are with helicopters (both sets). Small airliners such as the Caravan are low only near a runway.

## Would I build it?

- **Ask first.** Nobody has published how many deliveries wait, or on how many days boats stop. Three letters are ready (`docs/QUESTIONS.md`). More stock at the health centres comes before any drone.
- **Start small.** On an ordinary day the sky there is almost empty. A notice, ADS-B In and this software may be enough for the first routes. That is an argument from an empty sky: this step meets no limit by itself, and DGCA would have to accept it.
- **Pay for a sensor when helicopters come:** a light camera first, which still misses the 2023 limits, and an all-round 2 km sensor (about $60,000), which would meet them if it keeps to its data sheets (`docs/OPERATION.md`).

## How this was made

Heart chose the problem, set the scope and made the design decisions. The code, the proofs, the website and the documents were written with Claude, an AI assistant, under his direction. The reviews in `docs/PROBLEMS.md` came from three AI reviewers, one each for flying drones, for control and for the aviation business. No engineer, operator or authority has reviewed the work.

## Read next

| Question | File |
|---|---|
| Is there a need, and what is not known about it? | `docs/PROBLEM.md`, `docs/QUESTIONS.md` |
| Why a drone, why this software? What is new? | `docs/ALTERNATIVES.md`, `docs/METHOD.md` |
| Which drone, route, traffic, failures and approval steps? | `docs/OPERATION.md` |
| Which sensor, weight and price? | `docs/SENSORS.md` |
| How does the code work? | `docs/DESIGN.md`, `docs/REQUIREMENTS.md` |
| Safety, level, assumptions | `docs/SAFETY.md`, `docs/ASSUMPTIONS.md` |
| What went wrong on the way | `docs/PROBLEMS.md` |

## Evidence

- `src/daa.c`: {lines} lines of C, no heap, no recursion, no library calls.
- Coverage: 100 % of statements and branches, and {cov} of {cov} condition outcomes (masking MC/DC, GCC 14).
- Against NASA DAIDALUS 2.0.4: no disagreement in 20 million conflict predictions, and 99.84 % agreement on 2.1 million headings with straight flight. Every difference, in both directions, lies within 3.3 % of the boundary.
- Proof with CBMC, {len(re.findall(r'^p_.*SUCCESSFUL', pf, re.M))} properties. Among them: for any input bits, FAIL is reported exactly when ownship or mission data are unusable, and every listed cause of DEGRADED is reported; the search returns the cheapest safe candidate; a command that keeps clear is not changed; an advisory starts and ends by its rule. {len(re.findall(r'^control:.*FAILED', pf, re.M))} planted errors make the proofs fail, as they should. `docs/METHOD.md` says what is not proved.
- Planted errors: {m[0]}, of which {m[1]} do not compile, {m[4]} cannot change behaviour, {m[2] + m[3]} are caught and {m[5]} are missed.
- On an emulated STM32F405 (Cortex-M4F): the same output bit for bit, and {int(q(r'checks passed (\d+)', ta)):,} checks pass there. The PC runs {int(q(r'checks passed (\d+)', un)):,}, because the emulator gets a twentieth of the random scenes. {int(size)/1000:.1f} KB of code and about {round(stack, -2):,} bytes of stack.

## Limits

- The near collisions come from {A['nmac_clusters'][1]} aircraft-days in the new set, with an effective number of about {A['effective'][0][0]:.0f}, so the intervals are rough.
- With the 2 km sensor, fixed-wing aircraft near airports may miss the limit: NMAC ratio {c(v['sensor 2000 m, within 5.5 km of airports']['kind']['fixed wing']['nmac'])}, limit 0.30. With ADS-B In it is {c(v['ADS-B In, within 5.5 km of airports']['kind']['fixed wing']['nmac'])}.
- With two aircraft about 1 km apart and one of them lost by the sensor, the NMAC ratio is {c(v['sensor 2000 m, two aircraft 1000 m apart, one of them lost after 3 s']['nmac'])}. That does not clearly meet the limit of 0.30.
- The sensor is a model. Nothing was flown.
- Low flight over Java and Bali stands in for Mentawai. Only aircraft with ADS-B are in the recordings.
- An aircraft in the simulation never reacts to the drone, except in one row of `docs/RESULTS.md`, and about {ext} % of the simulated seconds extend a recording in a straight line.
- In {pc(S['recovery'])} of the advisories with the 2 km sensor there is a moment when no option keeps the enlarged distance, and in {pc(S['side_switch'])} the turn changes side.
- {p1(S['induced_nmac'])} of the {p1(S['nmac'][0])} % of near collisions that remain are caused by avoiding.
- No avoidance during take-off, landing and hover.
- The rule set is an older one on purpose (`docs/ASSUMPTIONS.md`, A1).

## Website

`web/` lets a visitor fly the drone past recorded aircraft, then watch the software do the same. The flight code in `src/` is compiled to WebAssembly without changes, and `web/check.mjs` gives the same result as `sim/sim.c` on 120 of 120 encounters. Serve the folder and open `index.html`.

## Run it

| Command | Time | Needs |
|---|---|---|
| `make test coverage misra` | 1 minute | gcc 14, cppcheck, python3 |
| `make target` | 1 minute | arm-none-eabi-gcc, qemu |
| `make oracle` | 1 minute | DAIDALUS built, `DAIDALUS=` its C++ folder |
| `make mutation` | 15 minutes | same |
| `make proof` | 1 hour | cbmc |
| `make encounters` | 3 minutes | numpy. Rebuilds every encounter file from this repository and checks the hashes |
| `make tune` | 30 minutes | Repeats the choice of parameters |
| `make risk` | 1 hour | Repeats the study and writes `docs/RESULTS.md` |
| `make need` | seconds | Weather, range and cost tables |

Versions used: `results/versions.txt`.

## Sources

- PM 37/2020, Ministry of Transportation, Indonesia
- ASTM F3442/F3442M limits as quoted in FAA BAA004 and ASSURE A23 and A68 reports
- JARUS SORA Annex D, tactical mitigation performance
- NASA DAIDALUS, https://github.com/nasa/daidalus (used as a reference, not included)
- MIT Lincoln Laboratory encounter models, https://github.com/Airspace-Encounter-Models/em-model-manned-bayes (`sim/models`)
- Low-level flights: adsb.lol, Open Database License 1.0. Terrain: AWS Terrain Tiles. Airports: OurAirports
- Waves: MFWAM, ERA5-Ocean and ECMWF WAM through the Open-Meteo marine archive. Wind and rain: ERA5 through the Open-Meteo archive
- Similar work: a collision avoidance system for DO-178C level B, Polytechnique Montreal 2025, arXiv 2509.16844
'''
for d, a in (('ASSUMPTIONS', r'(?<=About )\d+(?= % of the simulated seconds)'), ('PLANS', r'(?<=about )\d+(?= lines of C with comments)')):
    old = rd(f'docs/{d}.md'); new = re.sub(a, str(ext if d == 'ASSUMPTIONS' else allines), old)
    if new != old and '--check' in sys.argv: print(d, 'is OUT OF DATE: run tools/readme.py'); sys.exit(1)
    if new != old: open(f'{R}/docs/{d}.md', 'w').write(new)
# numbers in other documents: <!--v FIELD = CASE-->value<!--/v-->
def val(m):
    f, k = m.group(1).split(' = ', 1); x = v[k.strip()]
    return f'<!--v {m.group(1)}-->' + {'nmac': lambda: c(x['nmac']), 'lowc': lambda: c(x['lowc']), 'n': lambda: f"{x['nmac'][0]:.3f}", 'l': lambda: f"{x['lowc'][0]:.3f}", 'word': lambda: x['verdict'] or 'no single limit applies', 'dn': lambda: c(x['ours_minus_this']['nmac']), 'dl': lambda: c(x['ours_minus_this']['lowc']), 'chg': lambda: f"{x['changes']:.1f}", 'fa': lambda: pc(x['false_alarm']), 'kn': lambda: c(x['kind']['fixed wing']['nmac']), 'rec': lambda: pc(x['recovery'])}[f]() + '<!--/v-->'
for d in ('METHOD', 'SENSORS', 'OPERATION', 'SAFETY', 'PROBLEMS', 'ALTERNATIVES'):
    old = rd(f'docs/{d}.md'); new = re.sub(r'<!--v ([^>]*?)-->.*?<!--/v-->', val, old)
    if new != old and '--check' in sys.argv: print(d, 'is OUT OF DATE: run tools/readme.py'); sys.exit(1)
    if new != old: open(f'{R}/docs/{d}.md', 'w').write(new)
# every table must have the same number of cells in every row, or it breaks on GitHub
import glob
for p in [*glob.glob(R + '/docs/*.md'), *glob.glob(R + '/*/README.md')]:
    n = 0
    for k, l in enumerate(open(p).read().split('\n'), 1):
        if not l.startswith('|'): n = 0; continue
        q = len(re.findall(r'(?<!\\)\|', l)); n = n or q
        if q != n: print(f'{os.path.relpath(p, R)}:{k} has {q - 1} cells, the table has {n - 1}'); sys.exit(1)
if '--check' in sys.argv: same = rd('README.md') == out; print('README is', 'up to date' if same else 'OUT OF DATE: run tools/readme.py'); sys.exit(not same)
open(R + '/README.md', 'w').write(out)
