"""1000 futures from the published last orbit. perigee 1 km (1 sigma), drag 10%. Breakup at 78 km, then a helium tank falls on its own drag."""
from real import *
import json
N=1000;g=np.random.default_rng(26)
dh=g.normal(0,1,N);B=B0*np.exp(g.normal(0,.1,N))
ra=SMA*(1+ECC);rp=SMA*(1-ECC)+dh;s=kep((ra+rp)/2,(ra-rp)/(ra+rp))
F,Fa=85.4,86.1
def dens(h,la,lo,t):
    d=np.zeros(len(h));k=h<450
    if k.any():
        n=k.sum();T=t64+np.timedelta64(int(t),'s');ap=float(sw[str(T)[:10]][f"AP{int(str(T)[11:13])//3+1}"]);d[k]=np.nan_to_num(pymsis.calculate(np.full(n,T),lo[k],la[k],np.maximum(h[k],0),np.full(n,F),np.full(n,Fa),np.full((n,7),ap),version=0)[...,0].ravel())
    return d
def acc(s,rho,B):
    x,v=s[:3],s[3:];r=np.linalg.norm(x,axis=0);z=x[2]/r;q=mu/r**2;a2=1.5*J2*q*(Re/r)**2
    G=(-q+a2*(5*z*z-1))*x/r;G[2]+=-2*a2*z;vr=v-np.stack([-we*x[1],we*x[0],0*x[0]]);V=np.linalg.norm(vr,axis=0);return np.concatenate([v,G-.5*rho*B*V*vr*1000])
def step(s,t,dt,B):
    h,la,lo=geo(s[:3],t);k1=acc(s,dens(h,la,lo,t),B);m=s+dt/2*k1;h,la,lo=geo(m[:3],t+dt/2);r=dens(h,la,lo,t+dt/2);k2=acc(m,r,B);k3=acc(s+dt/2*k2,r,B);e=s+dt*k3;h,la,lo=geo(e[:3],t+dt);k4=acc(e,dens(h,la,lo,t+dt),B);return s+dt/6*(k1+2*k2+2*k3+k4)
t=0.;alive=np.arange(N);trk=[[] for _ in range(N)];brk=np.full(N,np.nan);imp=np.full((N,3),np.nan);tail=[None]*N;S=s
nomTr=[]
nom=int(np.argmin(abs(dh)+abs(np.log(B/B0))*10))
while len(alive) and t<9*3600:
    h,la,lo=geo(S[:3],t)
    if int(t)%20==0:
        for j,k in enumerate(alive):trk[k].append((round(t),la[j],lo[j],h[j]))
    dn=h<78
    if dn.any():
        for j in np.where(dn)[0]:
            k=alive[j];brk[k]=t;ss=S[:,j:j+1].copy();tt=t;tl=[(tt,la[j],lo[j],h[j])];n=0
            while True:
                ss=step(ss,tt,1.,np.array([.0085]));tt+=1.;n+=1;hh,l1,l2=geo(ss[:3],tt)
                if n%8==0 or hh[0]<=0:tl.append((tt,l1[0],l2[0],max(hh[0],0)))
                if hh[0]<=0 or n>2500:break
            imp[k]=(tt,l1[0],l2[0]);tail[k]=tl
        S=S[:,~dn];alive=alive[~dn]
        if not len(alive):break
    S=step(S,t,5.,B[alive]);t+=5.
np.savez('ens.npz',brk=brk,imp=imp,B=B,dh=dh);json.dump(dict(trk=trk,tail=tail),open('ens_tracks.json','w'))
f=lambda h:str(t64+np.timedelta64(int(h),'s'))[11:16]
print('breakup UTC p5/50/95',[f(x) for x in np.nanpercentile(brk,[5,50,95])],'last',f(np.nanmax(brk)),'tank flight s',np.nanmedian(imp[:,0]-brk))
d=np.hypot((imp[:,1]+7.21)*110.6,(imp[:,2]-113.84)*109.7)
for r in(25,50,100,200,500):print('tank within',r,'km of Giliraja:',int((d<r).sum()))
i=int(np.argmin(d));print('closest',i,d[i].round(1),'break',f(brk[i]),'impact',f(imp[i,0]),dh[i].round(2),(B[i]/B0).round(3))
ind=(imp[:,1]>-11)&(imp[:,1]<6)&(imp[:,2]>95)&(imp[:,2]<141);print('Indonesia box',ind.mean())
