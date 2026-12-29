"""Plants one realistic error at a time in the code or the data flow and runs the tests. PYTHONPATH=. python tests/mutation.py [first] [last]
Works on a temporary copy, never on this folder. About 1 to 2 minutes per error."""
import json, os, shutil, subprocess, sys, tempfile
M = json.load(open('tests/mutations.json')); a, b = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, len(M)); d = tempfile.mkdtemp(); R = os.path.join(d, 'r'); out = []
shutil.copytree('.', R, ignore=shutil.ignore_patterns('*.step', 'qjj*', 'lk_out', '.git', 'run', '*.png', '__pycache__')); env = dict(os.environ, PYTHONPATH='.', OPENBLAS_NUM_THREADS='1')
T = [f'tests/test_phase{k}.py' for k in ('10_recompute', '12_dataflow', '11_documents', '1', '2', '4', '5', '6', '6b', '7', '8_model', '14_rules_and_tables')]
run = lambda: subprocess.run([sys.executable, '-m', 'pytest', '-x', '-q', '-p', 'no:cacheprovider', *T], cwd=R, env=env, capture_output=True, text=True)
r = run(); assert r.returncode == 0, 'the unchanged copy must pass first, or every error would look caught:\n'+r.stdout[-1500:]
for m in M[a:b]:
    p = f"{R}/{m['file']}" if '/' in m['file'] else f"{R}/vac/{m['file']}.py"; raw = open(p, 'rb').read()
    if m['file'].endswith('.npz'): subprocess.run([sys.executable, '-c', f"import numpy as np; z = dict(np.load({p!r})); z['M'] = z['M']*{m['new']}; np.savez({p!r}, **z)"], check=True)
    else: s = raw.decode(); assert m['old'] in s, m; open(p, 'w').write(s.replace(m['old'], m['new'], 1))
    r = run(); open(p, 'wb').write(raw)
    out.append(r.returncode != 0); print('caught ' if out[-1] else 'MISSED ', m['file'], m['change'], flush=True)
print('caught', sum(out), 'of', len(out)); shutil.rmtree(d)
