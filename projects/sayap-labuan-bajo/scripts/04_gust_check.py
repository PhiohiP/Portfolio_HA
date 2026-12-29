"""Independent 1-cos gust response: frequency domain here vs Loads Kernel's time-domain integration with RFA lag states."""
import json, sys, numpy as np, scipy.sparse as sp, loadskernel.io_functions.data_handling as dh
from scipy.interpolate import CubicSpline
o, job = sys.argv[1], sys.argv[2]; Hs = [float(x) for x in sys.argv[3].split(',')]; tend = float(sys.argv[4])
m = dh.load_hdf5(o+f'model_{job}.hdf5'); r = dh.load_hdf5(o+f'response_{job}.hdf5')
ag, Mm = m['aerogrid'], m['mass']['M3']; n = 1056; g0 = 9.80665; V = 70.; rho = m['atmo']['FL000']['rho'][()]; q = .5*rho*V**2
N, A = ag['N'][:], ag['A'][:]; b = m['macgrid']['c_ref'][()]/2; xj = ag['offset_j'][:,0]
hs = lambda g, sh: sp.csc_matrix((g['data'][:],g['indices'][:],g['indptr'][:]),shape=sh)
Nm = sp.lil_matrix((n,6*n)); 
for i in range(n): Nm[i,6*i:6*i+3] = N[i]
Nm = Nm.tocsc(); Rm = hs(ag['Rmat'],(6*n,6*n)); Pj, Pl = Mm['PHIjh'][:], Mm['PHIlh'][:]
D1, D2, F = Nm@(Rm@Pj), -(Nm@Pj), Nm@Pl
kt = m['aero']['VC']['k_red'][:]
import os
from panelaero import DLM
if not os.path.exists('data/qjj_M027.npz'):      # Loads Kernel drops the AICs after its RFA fit: recompute them
    grid = {a: ag[a][:] for a in ('offset_j','offset_l','offset_k','offset_P1','offset_P3','r','N','A','l','set_j','set_l','set_k')}; grid['n'] = n
    np.savez('data/qjj_M027.npz', Q=np.squeeze(np.array(DLM.calc_Qjjs(grid, Ma=np.array([.27]), k=kt/b))))
Qt = np.load('data/qjj_M027.npz')['Q']
G1 = np.array([F.T@(A[:,None]*(Qk@D1)) for Qk in Qt]); G2 = np.array([F.T@(A[:,None]*(Qk@D2)) for Qk in Qt])
M, K, D = Mm['Mhh'][:], Mm['Khh'][:], Mm['Dhh'][:]
# wing-root bending functional: aero on left wing, inertia on left wing + left engine nodes
ID, of = m['strcgrid']['ID'][:], m['strcgrid']['offset'][:]; Ph = Mm['PHIh_strc'][:].T; MGG = hs(Mm['MGG'],(1668,1668))
y0, z0 = 0., .1973; L = np.where(np.isin(ID//100000,[540,541]))[0]; row = np.zeros(1668)
row[6*L+3] = 1; row[6*L+2] = of[L,1]-y0; row[6*L+1] = -(of[L,2]-z0); Bin = -(row@MGG)@Ph
ol = ag['offset_l'][:]; wl = (ol[:,1]<0)&(ol[:,0]<14); arow = np.where(wl, A*(N[:,2]*(ol[:,1]-y0)-N[:,1]*(ol[:,2]-z0)), 0.)
B1 = np.array([arow@(Qk@D1) for Qk in Qt]); B2 = np.array([arow@(Qk@D2) for Qk in Qt])
P = dict(Z=8046.72, MLW=11793.40, MTOW=11883.98, MZFW=10594.47)
Fg = .5*((1-P['Z']/76200)+np.sqrt(P['MZFW']/P['MTOW']*np.tan(np.pi*P['MLW']/P['MTOW']/4)))   # CS 25.341(a)(6), sea level
dt, nT = .005, 8192; t = np.arange(nT)*dt; f = np.fft.rfftfreq(nT, dt); w = 2*np.pi*f; k = w*b/V; act = k <= 3.0
USE_RFA = len(sys.argv) > 5 and sys.argv[5] == 'rfa'     # diagnostic: same lag-state fit as Loads Kernel
bet = kt.max()/np.arange(1, 5)
basis = lambda x: np.c_[np.ones_like(x), 1j*x, (1j*x[:,None])/(1j*x[:,None]+bet)]
def interp(X):
    X = np.asarray(X); x = np.maximum(k[act], kt[0])
    if not USE_RFA: return CubicSpline(kt, X, axis=0)(x)
    Bm = basis(kt); Y = X.reshape(len(kt), -1)
    C = np.linalg.lstsq(np.vstack([Bm.real, Bm.imag]), np.vstack([Y.real, Y.imag]), rcond=None)[0]
    return (basis(x)@C - C[0]).reshape((len(x),)+X.shape[1:]) + X[0].real   # steady part from k -> 0, as Loads Kernel does
g1, g2, b1, b2 = map(interp, (G1,G2,B1,B2)); res = {'Fg': Fg}
idx = np.array([i for i in range(len(f)) if act[i]])
def gust_at(T, sl):
    x = np.maximum(k[act], kt[0])[sl]
    if not USE_RFA: return np.tensordot(CubicSpline(kt, np.eye(len(kt)), axis=0)(x), T, 1)
    Bm = basis(kt); Y = T.reshape(len(kt), -1)
    C = np.linalg.lstsq(np.vstack([Bm.real, Bm.imag]), np.vstack([Y.real, Y.imag]), rcond=None)[0]
    return (basis(x)@C - C[0]).reshape((len(x),)+T.shape[1:]) + T[0].real
for c, H in enumerate(Hs):
    Uds = 17.07*Fg*(H/107)**(1/6); t0 = .5
    pulse = lambda tau: np.where((tau>0)&(tau<2*H/V), .5*Uds/V*(1-np.cos(np.pi*tau*V/H)), 0.)
    base = np.fft.rfft(pulse(t-t0))[act]
    ph = np.exp(-1j*w[act][:,None]*(xj/V)[None]); wj = base[:,None]*ph*N[:,2]            # penetration delay panel by panel
    fg = np.zeros((len(idx), len(M)), complex); bg = np.zeros(len(idx), complex)
    gt = np.array([(F.T*A)@Qk for Qk in Qt]); bt = np.array([arow@Qk for Qk in Qt])
    for i0 in range(0, len(idx), 200):                    # chunks keep memory small
        sl = slice(i0, i0+200)
        if c == 0 and i0 == 0: gtab, btab = gt, bt
        fg[sl] = np.einsum('kmn,kn->km', gust_at(gtab, sl), wj[sl]); bg[sl] = np.einsum('kn,kn->k', gust_at(btab, sl), wj[sl])
    X = np.zeros((len(idx), len(M)), complex); s = 1j*w[act]
    for i in range(1, len(idx)):
        Z = M*s[i]**2 + D*s[i] + K - q*(g1[i] + s[i]/V*g2[i]); X[i] = np.linalg.solve(Z, q*fg[i])
    acc = X*(s**2)[:,None]
    BM = q*(np.einsum('ij,ij->i', b1, X) + np.einsum('ij,ij->i', b2, X)*s/V + bg) + acc@Bin; BM[0] = 0
    full = lambda y: np.fft.irfft(np.r_[y, np.zeros(len(f)-len(idx))], nT)
    az, bm = full(acc[:,1]), full(BM); az -= az[:40].mean(); bm -= bm[:40].mean()
    R = r[str(c)]; tl = R['t'][:,0]; nl = R['Nxyz'][:,2]; pg = R['Pg'][:]; bl = pg@row; bl0 = bl[0]
    # LK gust front position: starts T1 ahead of x=0
    e = dict(H=H, Uds=Uds, dNz_max=float(az[t<t0+tend].max()/g0), dNz_max_lk=float(nl.max()-1), dMx_min=float(bm[t<t0+tend].min()), dMx_min_lk=float(bl.min()-bl0),
             dMx_max=float(bm[t<t0+tend].max()), dMx_max_lk=float(bl.max()-bl0), Mx0=float(bl0))
    sel = (t>=t0-.1)&(t<=t0+tend)
    shift = t[np.argmax(az)]-tl[np.argmax(nl)]
    e['curve'] = dict(t=(t[sel]-shift).tolist(), nz=(1+az[sel]/g0).tolist(), mx=(bl0+bm[sel]).tolist(), t_lk=tl.tolist(), nz_lk=nl.tolist(), mx_lk=bl.tolist())
    res[f'{H:g}'] = e; print({a: round(v,3) if abs(v)<100 else round(v) for a,v in e.items() if a!='curve'}, flush=True)
json.dump(res, open(f"results/gust_{job}{'_rfa' if USE_RFA else ''}.json",'w'), default=float)
