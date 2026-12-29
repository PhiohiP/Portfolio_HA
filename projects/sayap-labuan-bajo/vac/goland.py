"""Goland wing: uniform cantilever, the classic flutter benchmark. Assumed-mode beam + strip theory."""
import numpy as np
from .flutter import ModalModel, strip_gaf
G = dict(L=6.096, c=1.8288, m=35.71, I_ea=8.64, EI=9.77e6, GJ=0.987e6, ea=0.33, cg=0.43)


def goland(rho, nb=4, nt=4, ns=200, ref=G):
    L, c = ref['L'], ref['c']; y = (np.arange(ns)+.5)*L/ns; dy = L/ns
    br = np.array([1.87510407, 4.69409113, 7.85475744, 10.99554073, 14.13716839])[:nb]
    W, W2 = [], []
    for B in br:                                   # clamped-free beam shapes and their curvature
        s = (np.cosh(B)+np.cos(B))/(np.sinh(B)+np.sin(B)); x = B*y/L
        W.append(np.cosh(x)-np.cos(x)-s*(np.sinh(x)-np.sin(x))); W2.append((B/L)**2*(np.cosh(x)+np.cos(x)-s*(np.sinh(x)+np.sin(x))))
    e = (np.arange(nt)+.5)*np.pi/L; T, T1 = np.sin(np.outer(e, y)), e[:,None]*np.cos(np.outer(e, y))
    W, W2 = np.array(W), np.array(W2); Z0 = np.zeros((nb, ns)); Z1 = np.zeros((nt, ns))
    z_ea, th = np.vstack([W, Z1]), np.vstack([Z0, T])         # up at elastic axis, nose-up twist
    x_cg = (ref['cg']-ref['ea'])*c                           # cg aft of elastic axis
    M = dy*(ref['m']*z_ea@z_ea.T + ref['I_ea']*th@th.T - ref['m']*x_cg*(z_ea@th.T + th@z_ea.T))
    K = np.zeros_like(M); K[:nb,:nb] = ref['EI']*dy*W2@W2.T; K[nb:,nb:] = ref['GJ']*dy*T1@T1.T
    z_mid = z_ea - (0.5-ref['ea'])*c*th
    S = [dict(b=c/2, dy=dy, z=z_mid[:,i], th=th[:,i]) for i in range(ns)]
    k = np.array([.001,.05,.1,.15,.2,.3,.4,.5,.6,.8,1.,1.5,2.,3.])
    return ModalModel(M, K, 0., c/2, k, np.array([strip_gaf(S, x, c/2, 1.) for x in k]), rho)
