"""1000 futures for 101070. Drag prior = three estimates that do not use the landing: the TLE's own decay rate (.0033), the 2016 Falcon stage scaled by diameter and mass (.0061*(3.35/3.66)*(4/5)=.0045), and the drag that reproduces Aerospace Corp's 08:37 UTC (.0125). Mean and spread are taken from those three, not tuned."""
from zq import *
import json,time
est=np.log([.0033,.0061*3.35/3.66*.8,.0125]);m,sd=est.mean(),est.std(ddof=1);print('prior median',np.exp(m).round(5),'sigma',sd.round(3))
N=1000;g_=np.random.default_rng(18);B=np.exp(g_.normal(m,sd,N)).clip(.0012,.04);dv=g_.normal(0,.00025,N)
S=np.repeat(X0[:,None],N,1);S[3:]*=1+dv/7.8
t=0.;alive=np.arange(N);trk=[[] for _ in B];brk=np.full(N,np.nan);bs=[None]*N;c=time.time();DT=10.
while len(alive) and t<40*3600:
    h,la,lo=geo(S[:3],t)
    if int(t)%60==0:
        for j,k in enumerate(alive):trk[k].append((round(t),la[j],lo[j],h[j]))
    dn=h<78
    if dn.any():
        for j in np.where(dn)[0]:k=alive[j];brk[k]=t;bs[k]=(t,S[:,j].copy())
        S=S[:,~dn];alive=alive[~dn]
        if not len(alive):break
    S=step(S,t,DT,B[alive],0);t+=DT
print('sim s',time.time()-c,'left',len(alive))
ok=~np.isnan(brk);imp=np.full((N,3),np.nan);tail=[None]*N
# a light torn sheet after breakup, all together, own clock each
idx=np.where(ok)[0];Q=np.stack([bs[k][1] for k in idx],1);tt=np.array([bs[k][0] for k in idx]);live=np.ones(len(idx),bool);tl=[[] for _ in idx];n=0
from collections import defaultdict
while live.any() and n<4000:
    w=np.where(live)[0];x_=Q[:,w];T=tt[w];R=np.linalg.norm(x_[:3],axis=0);sl=x_[2]/R;h=R-Re*(1-sl**2/298.257);la=np.degrees(np.arctan(x_[2]/np.hypot(x_[0],x_[1])/(1-1/298.257)**2));lo=(np.degrees(np.arctan2(x_[1],x_[0])-we*T)+180)%360-180
    if n%20==0 or (h<=0).any():
        for a,j in enumerate(w):
            if n%20==0 or h[a]<=0:tl[j].append((T[a],la[a],lo[a],max(h[a],0)))
    d=h<=0
    for a in np.where(d)[0]:j=w[a];imp[idx[j]]=(T[a],la[a],lo[a]);live[j]=0
    w=w[~d];x_=x_[:,~d];h=h[~d]
    if not len(w):break
    rho=np.interp(h,[0,5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80],[1.17,.74,.41,.20,.088,.040,.0184,.0085,.0040,.0020,.00103,.00057,.00031,.000163,8.3e-5,4.0e-5,1.85e-5])
    A=lambda s:acc(s,rho,.05);dt=.5
    k1=A(x_);k2=A(x_+dt/2*k1);k3=A(x_+dt/2*k2);k4=A(x_+dt*k3);Q[:,w]=x_+dt/6*(k1+2*k2+2*k3+k4);tt[w]+=dt;n+=1
for a,j in enumerate(idx):tail[j]=tl[a]
np.savez('zq_ens.npz',brk=brk,imp=imp,B=B);json.dump(dict(trk=trk,tail=tail),open('zq_tracks.json','w'),default=float)
q=lambda p:hm(np.nanpercentile(brk,p));print('78 km p5/25/50/75/95',[q(p) for p in(5,25,50,75,95)],'fall s',np.nanmedian(imp[:,0]-brk))
ut=lambda H:H*3600-(6*3600+56*60+31)
i=imp[:,0];print('in 07:37-09:37:',((i>ut(7+37/60))&(i<ut(9+37/60))).sum(),' after 09:37:',(i>=ut(9+37/60)).sum(),'after 10:05',(i>ut(10+5/60)).sum())
d=np.hypot((imp[:,1]+2.53)*110.6,(imp[:,2]-112.95)*111.2)
for r in(25,50,100,200,500):print('within',r,'km of Sampit',(d<r).sum())
k=np.nanargmin(d);print('closest',k,d[k].round(1),'78km',hm(brk[k]),'ground',hm(imp[k,0]),imp[k],B[k].round(5))
b=(imp[:,1]>-11)&(imp[:,1]<6)&(imp[:,2]>95)&(imp[:,2]<141);print('Indonesia box',b.sum())
