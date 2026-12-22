import os,csv,glob,h3,collections,numpy as np,json
M={r['date']:r for r in csv.DictReader(open('manifest.csv'))}
R={'Jakarta':(-6.13,106.65,170),'Bali':(-8.75,115.17,150),'Surabaya':(-7.38,112.78,150),'Medan':(3.6,98.9,170),'Singapore':(1.36,103.99,120),'Makassar':(-5.06,119.55,170),'Kualanamu-Malacca':(3.5,100.6,120)}
from math import radians,sin,cos,asin,sqrt
def km(a,b,c,d): a,b,c,d=map(radians,(a,b,c,d)); return 12742*asin(sqrt(sin((c-a)/2)**2+cos(a)*cos(c)*sin((d-b)/2)**2))
C={}; BAD=collections.Counter()
def reg(h):
    if h not in C: la,lo=h3.cell_to_latlng(h); C[h]=(la,lo,[k for k,(a,b,r) in R.items() if km(a,b,la,lo)<r])
    return C[h]
T={k:{} for k in R}; other=collections.defaultdict(dict)
for f in sorted(glob.glob('gj/*.csv')):
    d=f[3:13]; s=collections.defaultdict(lambda:[0,0])
    for r in csv.DictReader(open(f)):
        if not h3.is_valid_cell(r['hex']): BAD[f]+=1; continue
        la,lo,k=reg(r['hex']); g,b=int(r['count_good_aircraft']),int(r['count_bad_aircraft'])
        for q in k: s[q][0]+=g; s[q][1]+=b
        if -11<la<6 and 95<lo<141 and not k and b>=4 and 100*(b-1)/(g+b)>10: other[d][r['hex']]=(round(la,1),round(lo,1),g,b)
    for q in s: T[q][d]=s[q]
LIST={}
if __name__=='__main__':
    print('broken rows',dict(BAD),'empty files',[f for f in glob.glob('gj/*') if os.path.getsize(f)<5000])
    print('suspect days',[d for d in M if d>='2026' and M[d]['suspect']=='true'])
    for k in R:
        if not T[k]: continue
        n=np.array([sum(v) for v in T[k].values()]); p={d:100*max(0,b-1)/(g+b) for d,(g,b) in T[k].items() if g+b}; v=np.array(list(p.values()))
        if len(v)==0: continue
        LIST[k]=[d for d,x in p.items() if x>=2]
        print(f"\n{k}: days {len(v)} hex-aircraft/day median {np.median(n):.0f} | bad% median {np.median(v):.2f} p95 {np.percentile(v,95):.2f} | days>=2% {np.sum(v>=2)} >=5% {np.sum(v>=5)} >=10% {np.sum(v>=10)}")
        print('  top',[(d,round(x,1),T[k][d]) for d,x in sorted(p.items(),key=lambda t:-t[1])[:12]])
    print('\nother hexes',{d:list(v.values())[:3] for d,v in list(other.items())[:40]},len(other))
    json.dump({'list':LIST,'T':T},open('screen.json','w'))
