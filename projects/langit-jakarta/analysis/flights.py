# Turn tracks into arrivals at Soekarno-Hatta and measure the last 40 NM.
import pickle,numpy as np
from math import hypot
R40,R=74.08,11.0
def segs(P):
    s=[P[0]]
    for a in P[1:]:
        if a[0]-s[-1][0]>1500: yield s; s=[]
        s.append(a)
    yield s
def arrivals(day):
    out=[]; lost=0
    for typ,P in pickle.load(open(f'tracks/{day}.pkl','rb')):
        # reported position can be wrong under interference: drop points that need more than 700 kt from the last good one
        Q=[P[0]]
        for p in P[1:]:
            dt=max(p[0]-Q[-1][0],1)
            if hypot(p[1]-Q[-1][1],p[2]-Q[-1][2])/dt<.36 or dt>300: Q.append(p)
        for s in segs(Q):
            t=np.array([p[0] for p in s]); x=np.array([p[1] for p in s]); y=np.array([p[2] for p in s]); r=np.hypot(x,y); al=np.array([p[3] if isinstance(p[3],(int,float)) else np.nan for p in s],float); g=np.array([p[7] for p in s])
            near=np.where((r<R)&((al<2600)|g))[0]
            if not len(near) or r[:near[0]+1].max(initial=0)<R40: 
                continue
            # last entry into the 40 NM circle before the final landing
            stop=near[-1]; 
            # split off a departure that follows: landing is the first ground contact or the lowest point before a climb-out that leaves the circle
            gr=np.where(g&(r<8))[0]; gr=gr[gr>=near[0]]
            low=near[0]; land=None
            if len(gr): land=gr[0]
            else:
                k=near[0]; a=al[near]; land=near[int(np.nanargmin(a))]
                if al[land]>1500: continue
            ent=np.where(r[:land]>=R40)[0]
            if not len(ent): continue
            e=ent[-1]; w=slice(e,land+1); hole=t[e+1]-t[e]
            if hole>300: continue
            te=t[e]+hole*(r[e]-R40)/max(r[e]-r[e+1],.01) # time at which it crossed 40 NM
            if t[land]-te>7200 or land-e<8: continue
            if al[e]<4000: continue
            dx,dy=np.diff(x[w]),np.diff(y[w]); dist=float(np.hypot(dx,dy).sum()); gap=float(np.diff(t[w]).max())
            # go-around: below 2,000 ft within 15 km, then up at least 1,200 ft, before landing
            a=al[w]; rr=r[w]; ga=False; mn=1e9
            for q,z in zip(a,rr):
                if q!=q: continue
                if q<2000 and z<15: mn=min(mn,q)
                if mn<1e8 and q>mn+1200: ga=True; break
            hd=np.unwrap(np.arctan2(dx,dy)[np.hypot(dx,dy)>.15]); turn=0.
            if len(hd)>5: # largest net rotation in one direction: a full holding orbit is 360
                c=np.degrees(hd); turn=float(max((c-np.minimum.accumulate(c)).max(),(np.maximum.accumulate(c)-c).max()))
            nic=[p[6] for p in s[e:land+1] if p[6] is not None and p[5].startswith('adsb')]
            brg=float(np.degrees(np.arctan2(x[e],y[e]))%360); fin=np.where(rr>10)[0]; k=e+fin[-1] if len(fin) else e
            out.append(dict(day=day,t=float(t[land]),te=float(te),mins=float(t[land]-te)/60,km=dist,gap=gap,ga=ga,turn=turn,brg=brg,east=bool(x[k]>0),bad=sum(n<7 for n in nic)/len(nic) if nic else None,anybad=sum(n<7 for n in nic),n=len(nic),typ=typ,wrong=len(P)-len(Q),ground=bool(len(gr))))
    return out
if __name__=='__main__':
    import sys,glob
    for f in sorted(glob.glob('tracks/*.pkl')):
        a=arrivals(f[7:17]); m=np.array([v['mins'] for v in a]); print(f[7:17],'arr',len(a),'min med',np.round(np.percentile(m,[10,50,90]),1),'km',round(np.median([v['km'] for v in a]),0),'GA',sum(v['ga'] for v in a),'turn>330',sum(v['turn']>330 for v in a),'ground',sum(v['ground'] for v in a),'gap>120s',sum(v['gap']>120 for v in a),'pernah buruk',sum(v['anybad']>0 for v in a),'east',sum(v['east'] for v in a))
