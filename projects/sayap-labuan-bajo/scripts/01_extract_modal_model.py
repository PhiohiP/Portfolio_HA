"""Reduce the Loads Kernel DC-3 model to small modal matrices; recompute DLM at several Mach numbers."""
import sys, time, numpy as np, scipy.sparse as sp
import loadskernel.io_functions.data_handling as dh
from panelaero import DLM
m = dh.load_hdf5(sys.argv[1]); M = m['mass']['M3']; ag = m['aerogrid']; c = m['macgrid']['c_ref'][()]
R = lambda g: sp.csc_matrix((g['data'][:], g['indices'][:], g['indptr'][:]))
def mat(g, shape):
    for cls in (sp.csc_matrix, sp.csr_matrix):
        try: return cls((g['data'][:], g['indices'][:], g['indptr'][:]), shape=shape)
        except ValueError: pass
    raise ValueError
n = 1056
N, Rm = mat(ag['Nmat'], (n, 6*n)), mat(ag['Rmat'], (6*n, 6*n))
A = ag['A'][:]; Pj, Pl = M['PHIjh'][:], M['PHIlh'][:]
D1, D2 = N @ (Rm @ Pj), -(N @ Pj)
def gaf(Qjj, k):  # downwash for harmonic motion, load at l-set
    return Pl.T @ (N.T @ (A[:, None] * (Qjj @ (D1 + 1j * k / (c/2) * D2))))
k_lk = m['aero']['VC']['k_red'][:]
out = dict(M=M['Mhh'][:], K=M['Khh'][:], c_ref=c, k_lk=k_lk,
           Q_lk=np.array([gaf(q, k) for q, k in zip(m['aero']['VC']['Qjj_unsteady'], k_lk)]))
grid = {q: ag[q][:] for q in ('offset_j','offset_l','offset_k','offset_P1','offset_P3','r','N','A','l','cornerpoint_grids','cornerpoint_panels','ID','set_j','set_l','set_k')}
grid['n'] = n
k_f = np.array([.001,.05,.1,.2,.3,.4,.5,.6,.8,1.,1.5,2.,3.]); out['k_fine'] = k_f
for Ma in (0.2, 0.5, 0.6):
    t = time.time(); Q = DLM.calc_Qjjs(grid, Ma=np.array([Ma]), k=k_f/(c/2))
    Q = np.squeeze(np.array(Q[0] if isinstance(Q, tuple) else Q)); print(Ma, Q.shape, round(time.time()-t), 's', flush=True)
    out[f'Q_M{int(Ma*100):03d}'] = np.array([gaf(q, k) for q, k in zip(Q, k_f)])
# chordwise strips for the independent strip-theory check
cp = {int(g[0]): g[1:] for g in ag['cornerpoint_grids'][:]}; pan = ag['cornerpoint_panels'][:]
Nn = ag['N'][:]; oj = ag['offset_j'][:]; ok = ag['offset_k'][:]
key = [tuple(np.round([*(ok[i,1:] ), *Nn[i]], 3)) for i in range(n)]
P = np.array([[cp[int(g)] for g in p] for p in pan]); x_le, x_te = P[:,:,0].min(1), P[:,:,0].max(1)
zn = np.einsum('ij,ijm->im', Nn, Pj.reshape(n,6,-1)[:, :3]); xj = oj[:,0]
S = {}
for i,q in enumerate(key): S.setdefault(q, []).append(i)
b,dy,z,th,xm = [],[],[],[],[]
for q,ii in S.items():
    ii = np.array(ii)
    if len(ii) < 3: continue
    lc, tc = P[ii][:,:,0].min(), P[ii][:,:,0].max(); Atot = A[ii].sum(); chord = ag['l'][:][ii].sum()
    X = np.c_[np.ones(len(ii)), xj[ii]]; co = np.linalg.lstsq(X, zn[ii], rcond=None)[0]
    xle = xj[ii].min() - 0.75*ag['l'][:][ii][np.argmin(xj[ii])]; mid = xle + chord/2
    b.append(chord/2); dy.append(Atot/chord); z.append(co[0]+co[1]*mid); th.append(-co[1]); xm.append(mid)
out.update(s_b=b, s_dy=dy, s_z=np.array(z), s_th=np.array(th)); print('strips', len(b), 'area', 2*np.dot(b,dy), 'panels', A.sum())
np.savez_compressed('data/dc3_modal.npz', **out)
