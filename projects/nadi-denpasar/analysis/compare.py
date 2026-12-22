# Each flight number against its own usual time: the median of the same weekday in the reference weeks.
import pickle,os,sys,numpy as np
G={'Sat':('2025-09-20',['2025-09-13','2025-09-06']),'Sun':('2025-09-21',['2025-09-14','2025-09-07']),'Mon':('2025-09-22',['2025-09-15','2025-09-08'])}
D={}
def day(d):
    if d not in D: D[d]=pickle.load(open(f'd/{d}.pkl','rb')) if os.path.exists(f'd/{d}.pkl') else None
    return D[d]
def tab(d,k,w=0):
    o={}
    for t,c,ty in day(d)[w][k]:
        if c and len(c)>3: o.setdefault(c,t)
    return o
def cmpday(a,refs,k,w=0):
    X=tab(a,k,w); R=[tab(r,k,w) for r in refs if day(r)]; o=[]
    for c,t in X.items():
        v=[r[c] for r in R if c in r and abs(r[c]-t)<8*3600]
        if v: o.append((np.median(v)/60,(t-np.median(v))/60,c))
    return np.array([x[:2] for x in o]),len(day(a)[w][k]),[len(day(r)[w][k]) for r in refs if day(r)]
if __name__=='__main__':
    for n,(a,r) in G.items():
        if not day(a) or not any(day(x) for x in r): continue
        print(n,a)
        for k in('BRU','BER','LHR','DUB','AMS','FRA'):
            for w,wn in((0,'dep'),(1,'arr')):
                o,na,nb=cmpday(a,r,k,w); y=o[:,1]; print(f"  {k} {wn} {na} vs {nb} matched {len(y)} median {np.median(y):+.0f} mean {np.clip(y,-60,480).mean():+.0f} >30min {100*np.mean(y>30):.0f}% >120 {100*np.mean(y>120):.0f}%",end=' ' if w==0 else '\n')
            o,_,_=cmpday(a,r,k); h=o[:,0]//120; print('     by 2h UTC',[f"{int(b*2)}h:{np.median(o[h==b,1]):+.0f}({(h==b).sum()})" for b in range(12) if (h==b).sum()>3])
