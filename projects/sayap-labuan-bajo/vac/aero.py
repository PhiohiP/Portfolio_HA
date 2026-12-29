import numpy as np
from panelaero import DLM
K_TAB = np.array([.001, .05, .1, .2, .3, .45, .6, .8, 1., 1.4, 2.])
K_FL = np.r_[K_TAB, 2.8, 4., 5.5]      # flutter needs air loads up to the frequency of the highest mode kept, not an extrapolation


def aics(g, Ma, k=K_TAB, b=1.0):
    return np.array(DLM.calc_Qjjs(g, Ma=np.array([Ma]), k=np.asarray(k)/b))[0]


def gafs(g, Q, D1, D2, F, P, b, k=K_TAB):
    """Generalised air loads per unit dynamic pressure for mode matrix P (nodal)."""
    d1, d2, f = D1@P, D2@P, F@P
    return np.array([f.T@(g['A'][:, None]*(q@(d1+1j*x/b*d2))) for q, x in zip(Q, k)])
