import json,csv,numpy as np,datetime as dt,glob,collections,pickle
from math import hypot
import flights,fl20
from tl import E
F=json.load(open('screen.json'))['list']['Jakarta']; have={f[7:17] for f in glob.glob('tracks/*.pkl')}
C=json.load(open('controls.json')); D0=lambda d,k:str(dt.date.fromisoformat(d)+dt.timedelta(k))
act={d:{i for i,(a,b,*_) in enumerate(E[d]['Jakarta']['hh']) if b>=4 and b/a>=.1} for d in F}
bad=set(F); ctrl=[d for d in have if d not in bad]
# weather: any thunderstorm, cumulonimbus, rain with visibility under 3 miles in that half hour
W=collections.defaultdict(bool)
for r in csv.DictReader(open('metar.csv')):
    t=r['valid']; h=int(t[11:13])*2+(int(t[14:16])>=30); m=r['metar'].split(' TEMPO ')[0].split(' BECMG ')[0]; v=float(r['vsby'] or 9)
    if 'TS' in r['wxcodes'] or 'CB' in m or ('RA' in r['wxcodes'] and v<3): W[(t[:10],h)]=True
rng=np.random.default_rng(1)
def pool(mod):
    X={d:mod.arrivals(d) for d in sorted(have)}; ev=[];co=[]
    for d in F:
        if d not in have: continue
        cs=[c for c in ctrl if abs((dt.date.fromisoformat(c)-dt.date.fromisoformat(d)).days)<=16]
        for v in X[d]:
            h=int(v['t']//1800)
            if h in act[d]: ev.append((d,v,W[(d,h)]))
        for c in cs:
            for v in X[c]:
                h=int(v['t']//1800)
                if h in act[d]: co.append((c,d,v,W[(c,h)]))
    return X,ev,co
def comp(name,ev,co,f,wx=True):
    # within event day x landing side x hour block; weather hours removed; bootstrap over event days
    per={}
    for d in sorted({e[0] for e in ev}):
        num=den=0
        for s in(0,1):
            a=[f(v) for x,v,w in ev if x==d and v['east']==s and not(wx and w)]; b=[f(v) for c,x,v,w in co if x==d and v['east']==s and not(wx and w)]
            if len(a)>=3 and len(b)>=5: num+=len(a)*(np.mean(a)-np.mean(b)); den+=len(a)
        if den: per[d]=(num/den,den)
    if len(per)<3: print(name,'kurang data',per); return
    k=np.array(list(per.values())); est=(k[:,0]*k[:,1]).sum()/k[:,1].sum(); bs=[]
    for _ in range(10000): i=rng.integers(0,len(k),len(k)); bs.append((k[i,0]*k[i,1]).sum()/k[i,1].sum())
    print(f"{name}: selisih {est:+.3f} [{np.percentile(bs,2.5):+.3f},{np.percentile(bs,97.5):+.3f}] hari {len(k)} n {int(k[:,1].sum())}",{d[5:]:round(v[0],2) for d,v in per.items()})
if __name__=='__main__':
    print('hari gangguan',sorted(have&bad),'pembanding',len(ctrl))
    for nm,mod in(('20NM',fl20),('40NM',flights)):
        X,ev,co=pool(mod); print('\n==',nm,'pendaratan pas gangguan',len(ev),'cuaca buruk',sum(e[2] for e in ev),'| pembanding',len(co),'cuaca buruk',sum(c[3] for c in co))
        comp('menit',ev,co,lambda v:v['mins']); comp('menit termasuk cuaca buruk',ev,co,lambda v:v['mins'],False); comp('km',ev,co,lambda v:v['km'])
        g=lambda L,j:(sum(e[j]['ga'] for e in L),sum(e[j]['turn']>330 for e in L)); uc={(c,v['t']):(c,v) for c,d,v,w in co}
        print('batal mendarat, putaran penuh: gangguan',g(ev,1),'dari',len(ev),'pembanding',(sum(v['ga'] for _,v in uc.values()),sum(v['turn']>330 for _,v in uc.values())),'dari',len(uc))
        A=[v for d,v,w in ev if v['anybad']>0]; B=[v for d,v,w in ev if v['anybad']==0]; print('pas gangguan: pernah buruk',len(A),'median',round(np.median([v['mins'] for v in A]),1),'tidak',len(B),round(np.median([v['mins'] for v in B]),1),'| buruk >=50%',sum((v['bad'] or 0)>=.5 for d,v,w in ev))
