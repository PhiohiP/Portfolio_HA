"""Which stored results are still current? Usage: 38_manifest.py lists what is out of date; 38_manifest.py 20 33 records the scripts you have just rerun; 38_manifest.py all records everything.
A result is out of date when its script, one of the result files it reads, or the behaviour of the solvers (tests/pins.json) changed after it was made. tests/test_phase13_provenance.py checks the same."""
import glob, hashlib, json, os, re, sys
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]; F = 'results/manifest.json'
def pairs():
    o = {}
    for s in sorted(glob.glob('scripts/[0-9]*.py')):
        for m in re.findall(r"open\(f?'results/([\w.]+\.(?:json|csv))'[^)\n]*?, ?'w'", open(s).read()): o['results/'+m] = s
    o.pop(F, None); o.update({'results/fem.json': 'fem/wingbox.py', 'data/m_env.npz': 'scripts/09_loads.py', 'results/water_deadrise_11.json': 'scripts/14_water_ground.py', 'results/water_deadrise_30.json': 'scripts/14_water_ground.py', 'results/water_ground.json': 'scripts/14_water_ground.py'}); return o
def imported(s): return sorted(x for x in glob.glob('scripts/[0-9]*.py') if x != s and re.search(r"(__import__\('|run_path\('scripts/)"+re.escape(os.path.basename(x)[:-3]), open(s).read()))
def inputs(s, P):
    """Result files whose name stands in quotes in the script, and the sizing envelope if the script sizes the wing."""
    t = open(s).read()+''.join(open(x).read() for x in imported(s)); q = [r for r in P if P[r] != s and re.search(r"['/]"+re.escape(os.path.basename(r).rsplit('.', 1)[0])+r"(\.json|\.csv)?'", t)]; return sorted(q+(['data/m_env.npz'] if 'use_phase4_sizing' in t and P['data/m_env.npz'] != s else []))
def entry(r, P): s = P[r]; return dict(script=s, script_sha=sha(s), result_sha=sha(r), solver_sha=sha('tests/pins.json'), inputs={i: sha(i) for i in inputs(s, P)+imported(s)})
def stale(M=None):
    P = pairs(); M = json.load(open(F)) if M is None else M; return {r: [k for k, v in entry(r, P).items() if M.get(r, {}).get(k) != v] for r in P if M.get(r) != entry(r, P)}
if __name__ == '__main__':
    P = pairs(); M = json.load(open(F)) if os.path.exists(F) else {}; a = sys.argv[1:]
    if a: M = {r: entry(r, P) if a == ['all'] or os.path.basename(P[r]).split('_')[0] in a or P[r].startswith(tuple(a)) else M.get(r) for r in P}; json.dump({k: v for k, v in M.items() if v}, open(F, 'w'), indent=1)
    s = stale(); print(len(P)-len(s), 'results current,', len(s), 'out of date'); [print(' ', r, 'made by', P[r], 'changed:', ', '.join(w)) for r, w in s.items()]
