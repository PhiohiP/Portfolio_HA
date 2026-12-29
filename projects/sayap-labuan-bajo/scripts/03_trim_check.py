import json, sys, numpy as np, scipy.sparse as sp, loadskernel.io_functions.data_handling as dh
from vac.vlm import cp_matrix
o = sys.argv[1]; m = dh.load_hdf5(o+'model_jcl_dc3_maneuvers.hdf5'); r = dh.load_hdf5(o+'response_jcl_dc3_maneuvers.hdf5'); ms = dh.load_hdf5(o+'monstations_jcl_dc3_maneuvers.hdf5')
ag, M = m['aerogrid'], m['mass']['M3']; n = 1056
N, A, l = ag['N'][:], ag['A'][:], ag['l'][:]; Ma = 70/340.294; beta = np.sqrt(1-Ma**2)
# --- flat-plate sanity: elliptic-ish wing against lifting-line theory
def rect(AR, ny=40, nx=6):
    y = AR/2*np.sin(np.linspace(-np.pi/2, np.pi/2, ny+1)); P1=[];P2=[];C=[];L=[];W=[]
    for i in range(ny):
        for j in range(nx):
            x=(j)/nx; P1.append([x+.25/nx,y[i],0]);P2.append([x+.25/nx,y[i+1],0]);C.append([x+.75/nx,(y[i]+y[i+1])/2,0]);L.append(1/nx);W.append(y[i+1]-y[i])
    return map(np.array,(P1,P2,C,L,W))
for AR in (2.0, 6.0):
    p1,p2,c,L,W = rect(AR); Q = cp_matrix(p1,p2,c,np.tile([0,0,1.],(len(L),1)),L,1.0); print('rect wing AR',AR,'CLa own VLM %.4f'%((Q.sum(1)*L*W).sum()/(L*W).sum()),'Helmbold %.4f'%(2*np.pi*AR/(2+np.sqrt(4+AR**2))))
Q = cp_matrix(ag['offset_P1'][:], ag['offset_P3'][:], ag['offset_j'][:], N, l, beta)
if (Q @ N[:,2] * A * N[:,2]).sum() < 0: Q = -Q; print('orientation flipped')
LKQ = m['aero']['VC']['Qjj'][:]; aa = N[:,2]
print('lift slope own VLM / LK VLM (LK at M0.27):', (Q@aa*A*aa).sum()/91.7, (LKQ@aa*A*aa).sum()/91.7)
hs = lambda g, sh: next(k for k in [sp.csc_matrix((g['data'][:],g['indices'][:],g['indptr'][:]),shape=sh)])
Nm = np.zeros((n, 6*n)); Rm = hs(ag['Rmat'], (6*n,6*n)); 
for i in range(n): Nm[i, 6*i:6*i+3] = N[i]
Phj, Phl = M['PHIjf'][:], M['PHIlf'][:]; w_f = Nm@(Rm@Phj); F_f = Nm@Phl      # slope and normal displacement per mode
cam = m['camber_twist']['cam_rad'][:]; sgn = np.sign((Q@cam*A*aa).sum()); xcg = M['cggrid']['offset'][0,0]; xl = ag['offset_l'][:,0]; zl = ag['offset_l'][:,2]; zcg = M['cggrid']['offset'][0,2]
ele = np.zeros(n)
for i,key in enumerate(m['x2grid']['key'][:]):
    if b'ELE' in key: ele[m['x2grid'][str(i)]['set_j'][:,0]//6] = 1
q = .5*1.225*70**2; W0 = 11883.983*9.80665; K = np.diag(M['Kff'][:])
out = {}
for case, nz in (('0',1.),('1',-1.),('2',2.5)):
    for flex in (0,1):
        nf = len(K)*flex; w = np.c_[aa, ele, w_f[:,:nf]]; cp = Q@w; cp0 = Q@(sgn*cam)*1.0
        fn = lambda c: q*A*c
        eq = np.vstack([aa, -aa*(xl-xcg)+N[:,0]*(zl-zcg), F_f[:,:nf].T])
        LHS = eq@(q*A[:,None]*cp); LHS[2:,2:] -= np.diag(K[:nf]); rhs = -eq@fn(cp0); rhs[0] += nz*W0
        s = np.linalg.solve(LHS, rhs); f = fn(cp@s+cp0)
        # wing-root bending: aero from this solver, inertia = -nz g m from the mass model (left wing and left engine nodes)
        ID=m['strcgrid']['ID'][:]; of=m['strcgrid']['offset'][:]; g=M['MGG']; MG=sp.csc_matrix((g['data'][:],g['indices'][:],g['indptr'][:]),shape=(1668,1668))
        L=np.isin(ID//100000,[540,541]); mn=np.array(MG.diagonal()).reshape(-1,6)[:,2]
        yw=ag['offset_l'][:,1]; z=ag['offset_l'][:,2]; ID_a=ag['ID'][:]; wl=(yw<0)&(xl<14)
        Mx = (f*aa*yw)[wl].sum() - (f*N[:,1]*(z-.1973))[wl].sum() - nz*9.80665*(mn*of[:,1])[L].sum()
        if flex: tip = float(F_f[np.argmin(yw)] @ s[2:])
        out[f'{case}{flex}']=dict(nz=nz,flex=flex,alpha=np.rad2deg(s[0]),eta=np.rad2deg(s[1]),Mx=Mx)
    a = float(np.rad2deg(r[case]['alpha'][0,0])); e = float(np.rad2deg(r[case]['Ux2'][0,1])); mx=float(ms['WL01']['loads'][int(case),3])
    d=out[f'{case}1']; d.update(alpha_lk=a,eta_lk=e,Mx_lk=mx); print(case, 'rigid a=%.2f'%out[f'{case}0']['alpha'],'| flex a=%.2f eta=%.2f Mx=%.0f tip=%.2f'%(d['alpha'],d['eta'],d['Mx'],tip),'| LK a=%.2f eta=%.2f Mx=%.0f'%(a,e,mx))
json.dump(out, open('results/trim.json','w'), indent=1, default=float)
