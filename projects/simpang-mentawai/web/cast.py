"""Find crossings worth flying: real recorded windows, placed to cross the drone."""
import sys, csv, numpy as np, subprocess; sys.path.insert(0,'sim'); from rr import *
z=np.load('traffic/tracks_id.npz'); D,L=z['data'].astype(float),z['length']; S=np.r_[0,L.cumsum()]; own=np.repeat(np.arange(len(L)),L); idx=np.arange(len(D)); agl=D[:,2]-D[:,6]; sp=np.hypot(D[:,3],D[:,4])
air=[(float(r['latitude_deg']),float(r['longitude_deg']),r['name'],r['municipality']) for r in csv.DictReader(open('/tmp/airports.csv')) if r['iso_country']=='ID' and r['type'] in('medium_airport','large_airport')]
T,TC=200,150; rng=np.random.default_rng(77); x=build(); W={}
want={'C208':'Cessna Caravan','DHC6':'Twin Otter','AS50':'Écureuil helicopter','R66':'Robinson R66 helicopter','A169':'AW169 helicopter','B190':'Beech 1900','P28A':'Piper trainer','AS32':'Super Puma','A139':'AW139 helicopter','N219':'N219'}
res=[]
for ty in want:
    ok=(z['type'][own]==ty)&(agl>45)&(agl<200)&(sp>18)&(idx-S[own]>=55)&(S[own+1]-idx>25); pool=idx[ok]
    if not len(pool): print(ty,'none'); continue
    c=rng.choice(pool,1500); k=own[c]; a=rng.random(1500)*2*np.pi; b=rng.uniform(-130,130,1500)
    i=c[:,None]+np.arange(T)-TC; j=np.clip(i,S[k][:,None],S[k+1][:,None]-1); dt=(i-j)[...,None]; Q=D[j,:6].copy(); Q[...,:3]+=Q[...,3:6]*dt*np.array([1,1,0]); Q[...,5]=np.where(dt[...,0]==0,Q[...,5],0)
    X=Q[...,0]-D[c,0][:,None]; Y=Q[...,1]-D[c,1][:,None]; ca,sa=np.cos(a)[:,None],np.sin(a)[:,None]; e=np.empty((1500,T,6),np.float32); e[...,0],e[...,1]=X*ca-Y*sa,X*sa+Y*ca; e[...,3],e[...,4]=Q[...,3]*ca-Q[...,4]*sa,Q[...,3]*sa+Q[...,4]*ca; e[...,2],e[...,5]=np.maximum(Q[...,2]-D[c,6][:,None],5),Q[...,5]
    rel=e[:,TC,3:5]-np.array([0,25.72]); vr=np.hypot(*rel.T); e[:,:,:2]+=(np.stack([-rel[:,1],rel[:,0]],1)/vr[:,None]*b[:,None]+np.array([0,25.72*TC]))[:,None]
    f=f'/tmp/c_{ty}.bin'
    with open(f,'wb') as g: np.array([1500,T],np.int32).tofile(g); np.ones(3000,np.float32).tofile(g); e.tofile(g)
    n,r=run(x,[f],'none'),run(x,[f],'sensor',range=2000)
    W[ty]=e
    for q in range(1500):
        if not n[q,3]: continue
        d=e[q,120,:2]-np.array([0,25.72*120]); br=np.degrees(np.arctan2(d[0],d[1])); h=np.unwrap(np.arctan2(e[q,100:160,3],e[q,100:160,4])); turn=np.degrees(np.ptp(h)); ap=min(air,key=lambda A:(A[0]-D[c[q],8])**2+(A[1]-D[c[q],9])**2)
        res.append((ty,q,round(br),round(float(np.hypot(*d))),round(turn),round(float(np.ptp(e[q,110:155,2]))),round(float(sp[c[q]]/.5144)),int(r[q,2]),int(r[q,3]),round(float(r[q,4]),2),round(float(r[q,10])),int(r[q,6]),z['day'][k[q]],ap[3],int(k[q])))
import pickle; pickle.dump((res,W,want),open('/tmp/cast.pkl','wb'))
from collections import Counter; print(Counter((a[0],a[7],a[8]) for a in res))
def show(t,f,n=6): print('\n',t); [print(a) for a in [a for a in res if f(a)][:n]]
show('head-on Caravan, saved',lambda a:a[0]=='C208' and abs(a[2])<25 and not a[7] and a[9]>4,8)
show('from behind, saved',lambda a:abs(a[2])>140 and not a[7],10)
show('descending',lambda a:a[5]>55 and not a[7] and a[0] in('DHC6','C208','B190','N219'),8)
show('turning heli',lambda a:a[4]>50 and a[0] in('AS50','R66','A169','A139','AS32') and not a[7],8)
show('lost well clear',lambda a:a[7] and not a[8],8); show('lost badly',lambda a:a[8],10); show('n219',lambda a:a[0]=='N219',5)
