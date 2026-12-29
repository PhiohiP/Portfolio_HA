"""Float layout that meets 23.751(a)(2): ten equal compartments per float, closed-cell foam in the aft one. About 8 minutes on two cores."""
import json, itertools, sys, numpy as np
from multiprocessing import Pool
from vac.hydro import *; from vac.ground import STEP; from vac.aircraft import PUB
N, RHO_FOAM, BULKHEAD_KG = 10, 32., 3.0                                        # foam density and bulkhead mass are typical values, assumed
ZCG = 2.75; LIM = dict(heel=10., arm=.10); HE = np.radians(np.arange(0, 17, 1.)); _F = {}
def lay(f): a = np.zeros(N); a[-len(f):] = f; return a
def fl(q, fine): k = (q, fine); _F[k] = _F.get(k) or Floats(lines=q, **(dict(nx=80, ny=10, nz=16) if fine else dict(nx=50, ny=8, nz=12))); return _F[k]
def case(a):
    tag, q, fine, W, dx, z, foam, pr = a; return a, verdict(fl(q, fine).curve(W, (-STEP+dx, z), pr, N, heel=HE, foam=lay(foam)))
def ok(v): return bool(v['floats'] and v['heel'] <= LIM['heel'] and v['max_arm'] >= LIM['arm'])
PR = list(itertools.combinations(range(N), 2))
if __name__ == '__main__':
    M = PUB['mtow']; J = []
    for foam in ((.6,), (.7,), (.3, .7), (.3, .8)):
        fine = foam == (.3, .7); xs = (-.154, -.077, 0., .077, .154) if fine else (.154, -.154)
        J += [('base', 'balanced', fine, M, x, ZCG, foam, p) for x in xs for p in PR]
        J += [('CG 0.2 m higher', 'balanced', False, M, x, ZCG+.2, foam, p) for x in (.154, -.154) for p in PR]
        J += [('light, 5,100 kg', 'balanced', False, 5100., x, ZCG, foam, p) for x in (.154, -.154) for p in PR]
        J += [('bow-heavy lines', 'full_bow', False, M, x, ZCG, foam, p) for x in (.154,) for p in PR]
        J += [('bow-heavy lines, float 0.31 m further aft', 'full_bow', False, M, x-.31, ZCG, foam, p) for x in (.154, -.154) for p in PR]
    with Pool(2) as P: R = P.map(case, J, chunksize=10)
    T = {}
    for (tag, q, fine, W, dx, z, foam, pr), v in R:
        d = T.setdefault(f'{foam}|{tag}', dict(n=0, capsize=[], short=[], heel=0., arm=9., trim=0.)); d['n'] += 1
        if not v['floats']: d['capsize'].append([dx, *pr]); continue
        if not ok(v): d['short'].append([dx, *pr])
        d['heel'] = max(d['heel'], v['heel']); d['arm'] = min(d['arm'], v['max_arm']); d['trim'] = max(d['trim'], abs(v['trim']))
    kg = {str(f): 2*sum(f)*FLOAT['volume']/N*RHO_FOAM for f in ((.6,), (.7,), (.3, .7), (.3, .8))}
    for k, d in T.items(): print(k, d['n'], 'capsize', len(d['capsize']), 'below margin', len(d['short']), d['short'][:4], 'heel %.1f arm %.2f trim %.1f' % (d['heel'], d['arm'], d['trim']))
    print('foam kg', kg, 'extra bulkheads kg', 2*(N-4)*BULKHEAD_KG); json.dump(dict(table=T, foam_kg=kg, bulkhead_kg=2*(N-4)*BULKHEAD_KG, limits=LIM), open('results/float_fix.json', 'w'), indent=1, default=float)
