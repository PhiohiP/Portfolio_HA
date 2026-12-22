# One Bali day for the simulator: hours from the rebuilt timetable, totals from the airport's own count (19-21 Dec 2026).
import json,glob,collections,random
S={}
for f in sorted(glob.glob('d/bali-*.json')):
    for o in json.load(open(f))[0]: S.setdefault(o[2],[]).append(((o[0]/3600+8)%24,o[1],o[3]))
W={'A333','A332','A339','A359','A35K','B789','B788','B78X','B77W','B772','A388','B763','B744'}
random.seed(4); out=[]; prof={}
for k,N,P in(('i',112,169),('d',105,129)):
    h=[0]*24; w=n=0
    for v in S.values():
        if (v[0][1]=='ID')!=(k=='d'): continue
        x=sorted(q[0] for q in v)[len(v)//2]; h[int(x)]+=1; n+=1; w+=v[0][2] in W
    sm=[h[i]*.5+(h[i-1]+h[(i+1)%24])*.25 if 6<=i or i<3 else 0 for i in range(24)]; sm[6]*=.4; t=sum(sm); prof[k]=[n,h]; acc=0; j=0
    for i in list(range(6,24))+[0,1,2]:
        q=sm[i]/t*N; a,b=acc,acc+q; acc=b
        while j+.5<b and j<N: out.append([round((i+(24 if i<6 else 0)+(j+.5-a)/q)*60/5)*5+random.choice((0,0,5)),k,0,0]); j+=1
    L=[f for f in out if f[1]==k]; share=w/n; big=set(random.sample(range(len(L)),round(share*len(L)))); small=1; r=1.62
    base=P*len(L)/(len(L)-len(big)+r*len(big))
    for i,f in enumerate(L): f[3]=int(i in big); f[2]=round(base*(r if i in big else 1)*random.uniform(.88,1.12))
    print(k,len(L),'traced',n,'wide',round(share,2),'pax',sum(f[2] for f in L),h)
import sys
random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1); blk=[random.uniform(-1,1)*22 for _ in range(70)]
for f in out: f[0]=max(365,min(1595,round((f[0]+blk[f[0]//30]*.8+random.uniform(-10,10))/5)*5)) # timetables come in clumps, not evenly spread
out.sort(); json.dump({'flights':out,'traced':{k:v[0] for k,v in prof.items()}},open('site/day.json','w'),separators=(',',':'))
