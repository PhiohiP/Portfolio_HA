import aerosandbox as asb,numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
n=np.loadtxt('airfoil/n219_section.csv',delimiter=',',skiprows=1); import json; J=json.load(open('results/airfoil.json')); c0=J['chord']
U=n[:,[0,1]]*c0; L=n[:,[0,2]]*c0; P=np.r_[U[(U[:,0]<1.6)&(U[:,0]>.35)],L[(L[:,0]<1.5)&(L[:,0]>.4)]]   # metres; nose and flap cove excluded from the fit
def dens(a): 
    q=a.repanel(200).coordinates; return q
out={}
for nm in ('ls417mod','ls417','ls421mod','ls421','ms317','naca4417'):
    try: C=dens(asb.Airfoil(nm))
    except Exception as e: print(nm,e); continue
    C=np.c_[np.interp(np.linspace(0,len(C)-1,3000),range(len(C)),C[:,0]),np.interp(np.linspace(0,len(C)-1,3000),range(len(C)),C[:,1])]; T=cKDTree(C)
    def f(p): c,a,x,y=p; R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); q=(P-[x,y])@R/c; return T.query(q)[0]*c
    b=min((least_squares(f,[c,a,0,0]) for c in(2.0,2.2,2.5) for a in(0,-.05,.05)),key=lambda r:r.cost); e=f(b.x); out[nm]=b.x; print(nm,'chord %.3f m, angle %.2f deg, shift %.3f %.3f, rms %.1f mm, max %.1f mm'%(b.x[0],np.degrees(b.x[1]),*b.x[2:],1e3*np.sqrt((e**2).mean()),1e3*e.max()))
p=out['ls417mod']; C=dens(asb.Airfoil('ls417mod')); c,a,x,y=p; R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); Q=C@R.T*c+[x,y]

fig,ax=plt.subplots(figsize=(9.6,3.9),constrained_layout=True); F=np.r_[U[::-1],L]; ax.fill(F[:,0],F[:,1],color='#fde3d3',zorder=1); ax.plot(F[:,0],F[:,1],color='#f47230',lw=2,label='Contour in your STEP file'); ax.plot(*Q.T,color='#257de0',lw=1.6,ls=(0,(5,2)),label='LS(1)-0417 MOD, fitted chord %.2f m'%c)
ax.set_aspect('equal'); ax.set_xlabel('m'); ax.set_ylim(-.33,.52); ax.legend(frameon=False,loc='upper right',ncols=2)
for s in('top','right'): ax.spines[s].set_visible(False)
fig.savefig('figures/airfoil_fit.png',dpi=160)
T=cKDTree(np.c_[np.interp(np.linspace(0,1,9000),np.linspace(0,1,len(Q)),Q[:,0]),np.interp(np.linspace(0,1,9000),np.linspace(0,1,len(Q)),Q[:,1])])
for nm,S in(('upper',U),('lower',L)):
    d=T.query(S)[0]*1e3
    for lo,hi in((0,.1),(.1,.35),(.35,.8),(.8,1.2),(1.2,1.6),(1.6,1.9),(1.9,2.01)): m=(S[:,0]>=lo)&(S[:,0]<hi); print(nm,lo,hi,'max deviation %.1f mm'%d[m].max())
print('max thickness: file %.3f m, 17%% of fitted chord %.3f m'%((n[:,1]-n[:,2]).max()*c0,.17*c)); print('fitted section LE/TE',Q[Q[:,0].argmin()],Q[Q[:,0].argmax()])
