# usual time and time on the attack day for every matched flight; no callsigns leave this step
import json,numpy as np,sys
from compare import *
SE={'A388':480,'B77W':350,'B772':300,'A359':315,'A35K':350,'B789':290,'B788':240,'B78X':320,'A333':290,'A332':250,'A339':290,'B763':220,'B764':240,'A343':270,'A346':300,'B744':400,'B748':360,'A321':200,'A21N':215,'A320':175,'A20N':180,'B738':185,'B38M':189,'B39M':200,'B739':200,'B737':145,'A319':140,'A318':110,'BCS3':145,'BCS1':115,'E190':100,'E195':118,'E290':110,'E295':134,'E170':76,'E75L':78,'E75S':78,'CRJ9':90,'CRJX':100,'DH8D':76,'AT76':72,'AT75':68,'AT72':70,'AT45':48}
WB={k for k,v in SE.items() if v>=220 and k not in('B764',)}|{'B763','B764'}
OFF={'BRU':120,'BER':120,'LHR':60,'AMS':120,'FRA':120}
out={}
for n,(a,r) in G.items():
    if not day(a) or not any(day(x) for x in r): continue
    out[n]={}
    for k in OFF:
        X=tab(a,k); R=[tab(q,k) for q in r if day(q)]; ty={c:t for t,c,t2 in day(a)[0][k] for t in [t2]}; 
        for q in r:
            if day(q):
                for t,c,t2 in day(q)[0][k]: ty.setdefault(c,t2)
        L=[]
        for c in set().union(*R):
            v=[q[c] for q in R if c in q]; s=SE.get(ty.get(c,''),0)
            if not s: continue # business jets, freighters without a passenger type
            u=float(np.median(v))
            if len(R)==2 and len(v)==1 and c not in X: continue # not a weekly flight
            L.append([round(u/60+OFF[k],1),round(X[c]/60+OFF[k],1) if c in X and abs(X[c]-u)<8*3600 else None,s,1 if ty.get(c) in WB else 0])
        L.sort(key=lambda x:(x[0],x[1] or 0)); out[n][k]=L; m=[x[1]-x[0] for x in L if x[1] is not None]; print(n,k,len(L),'missing',sum(x[1] is None for x in L),'median',round(float(np.median(m)),1),'mean',round(float(np.mean(np.clip(m,-60,600))),1),'>30',round(100*np.mean(np.array(m)>30)))
json.dump(out,open('matched.json','w'),separators=(',',':'))
