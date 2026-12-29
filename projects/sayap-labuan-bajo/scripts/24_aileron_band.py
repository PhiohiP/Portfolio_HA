"""Phase 6b: hinge-frequency band where a balanced aileron still flutters, and checks of the control model. About 5 minutes."""
import json, sys, numpy as np; sys.path.insert(0, 'scripts'); import importlib
from multiprocessing import Pool
s = importlib.import_module('22_controls'); from vac.controls import *
AIL = ('aileronR', 'aileronL')
def job(a): (fq, ba, gs, gj), kw = a, {}; return a, s.worst((a, dict(ctl={q: (fq, ba) for q in AIL}, gs=gs, gj=gj), 200.))[1:]
if __name__ == '__main__':
    J = [(f, b, .01, .8) for b in (.9, 1.) for f in (1.5, 3.25, 5., 6.5, 8., 10., 13., 16., 19., 22., 25., 30.)]+[(f, 1., .03, .8) for f in (6.5, 10., 16.)]+[(f, 1., .01, 1.) for f in (6.5, 10., 16.)]
    with Pool(2) as P: R = [(print(a, '%.0f' % b[0], b[1:], sh, flush=True), dict(f=a[0], bal=a[1], gs=a[2], gj=a[3], V=b[0], case=b[2], shape=sh))[1] for a, (b, sh) in P.imap(job, J)]
    json.dump(R, open('results/aileron_band.json', 'w'), indent=1, default=float)
