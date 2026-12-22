import numpy as np,collections
from impact import *
near=lambda d,k=16:[c for c in ctrl if abs((dt.date.fromisoformat(c)-dt.date.fromisoformat(d)).days)<=k]
def boot(per,name):
    k=np.array(list(per.values()),float); est=(k[:,0]*k[:,1]).sum()/k[:,1].sum(); b=[]; g=np.random.default_rng(3)
    for _ in range(10000): i=g.integers(0,len(k),len(k)); b.append((k[i,0]*k[i,1]).sum()/k[i,1].sum())
    print(f"{name}: {est:+.2f} [{np.percentile(b,2.5):+.2f},{np.percentile(b,97.5):+.2f}] naik {int((k[:,0]>0).sum())}/{len(k)}",{d[5:]:round(float(v[0]),1) for d,v in per.items()})
TR={d:pickle.load(open(f'tracks/{d}.pkl','rb')) for d in have}
# landing direction in use, per half hour, from which side aircraft came at 10 to 20 km on descent
def side(day):
    n=collections.defaultdict(lambda:[0,0])
    for ty,P in TR[day]:
        z=[p for p in P if isinstance(p[3],(int,float)) and not p[7]]
        for a,b in zip(z,z[4:]):
            r=hypot(a[1],a[2]); 
            if 9<r<20 and 1000<a[3]<4500 and b[3]<a[3]-100 and hypot(b[1],b[2])<r-.3: n[int(a[0]//1800)][int(a[1]>0)]+=1
    return {h:(1 if v[1]>4*v[0] else 0 if v[0]>4*v[1] else None) for h,v in n.items()}
SD={d:side(d) for d in have}
def loss(day,hh,s):
    L=[0,0]
    for ty,P in TR[day]:
        for a,b in zip(P,P[1:]):
            h=int(a[0]//1800); d=b[0]-a[0]
            if h in hh and SD[day].get(h)==s and d<600 and not a[7] and hypot(a[1],a[2])<40 and hypot(b[1],b[2])<40: L[0]+=d; L[1]+=d if d>30 else 0
    return L
def goaround(day):
    out=[]
    for ty,P in TR[day]:
        z=[p for p in P if isinstance(p[3],(int,float)) and not p[7]]; last=-1e9
        for i in range(2,len(z)-2):
            p=z[i]
            if p[3]>2200 or hypot(p[1],p[2])>16 or p[0]-last<900 or p[3]>min(z[i-1][3],z[i+1][3]): continue
            pre=[q[3] for q in z[max(0,i-400):i] if p[0]-600<q[0]]; post=[q for q in z[i:i+200] if q[0]<p[0]+240 and q[3]>=p[3]+1200]
            if pre and max(pre)>=p[3]+2500 and post and max(b[0]-a[0] for a,b in zip(z[i:],z[i+1:i+60]) if b[0]<=post[0][0]+1)<60:
                again=[q for q in z[i:] if p[0]+300<q[0]<p[0]+3600 and q[3]<1500 and hypot(q[1],q[2])<16]
                if again: out.append((p[0],p[3])); last=p[0]
    return out
if __name__=='__main__':
    ev=sorted(have&bad); print('hari gangguan',len(ev),'pembanding',len(ctrl))
    per={}
    for d in ev:
        x=w=0
        for s in(0,1):
            e=loss(d,act[d],s); c=[loss(k,act[d],s) for k in near(d)]; c=[100*v[1]/v[0] for v in c if v[0]>1800]
            if e[0]>1800 and c: x+=e[0]*(100*e[1]/e[0]-np.median(c)); w+=e[0]
        if w: per[d]=(x/w,1)
    boot(per,'posisi hilang, per arah (poin)')
    pl={}
    for d in ctrl:
        hh=set(range(4,28)); x=w=0
        for s in(0,1):
            e=loss(d,hh,s); c=[loss(k,hh,s) for k in near(d) if k!=d]; c=[100*v[1]/v[0] for v in c if v[0]>1800]
            if e[0]>1800 and c: x+=e[0]*(100*e[1]/e[0]-np.median(c)); w+=e[0]
        if w: pl[d]=(x/w,1)
    boot(pl,'plasebo hari normal')
    G={d:goaround(d) for d in have}; N={d:sum(1 for v in fl20.arrivals(d)) for d in have}
    e=[(d,t) for d in ev for t,_ in G[d] if int(t//1800) in act[d]]; print('batal mendarat pas gangguan',len(e),e,'| total semua hari',sum(map(len,G.values())),'dari',sum(N.values()),{d:len(v) for d,v in G.items() if v})
    ta=sum(sum(int(v['t']//1800) in act[d] for v in fl20.arrivals(d)) for d in ev); print('pendaratan pas gangguan',ta)
