# When did flights leave Bali? No receiver covers the island, so work back from the first place each flight was heard.
# Routes by callsign: vradarserver/standing-data (CC0). Check: the same method on Jakarta departures, whose real take-off is heard.
import sys,tarfile,io,gzip,orjson,json,glob,csv,os
import importlib.util as iu; sp=iu.spec_from_file_location('lj','../../langit-jakarta/analysis/extract.py'); lj=iu.module_from_spec(sp); sp.loader.exec_module(lj)
Join=lj.Join
import numpy as np
R={}; ALL={}
for f in glob.glob('sd/standing-data-main/routes/**/*.csv',recursive=True):
    for r in csv.reader(open(f,encoding='utf-8-sig')):
        if len(r)>4 and ('WADD' in r[4] or 'WIII' in r[4]): ALL[r[0]]=r[4].split('-')
AP={}
for r in csv.DictReader(open('airports.csv',encoding='utf-8')): AP[r['ident']]=(float(r['latitude_deg']),float(r['longitude_deg']),r['iso_country'])
def gc(a,b):
    a,b=np.radians(a[:2]),np.radians(b[:2]); return 6371*2*np.arcsin(np.sqrt(np.sin((b[0]-a[0])/2)**2+np.cos(a[0])*np.cos(b[0])*np.sin((b[1]-a[1])/2)**2))
B=(-8.7482,115.1672); J=(-6.1256,106.6559)
def est(d,alt,to): # minutes from take-off to a point d km away: slower first 200 km
    return d/13.6+9 if d>200 else d/8.5+2
def run(day):
    y=day.replace('-','.'); T=f"v{y}-planes-readsb-prod-0"; U=f'https://github.com/adsblol/globe_history_{day[:4]}/releases/download/{T}/{T}.tar.'; O=[]; I=[]; C=[]; n=0
    tar=tarfile.open(fileobj=io.BufferedReader(Join([U+x for x in('aa','ab','ac')]),1<<22),mode='r|')
    for m in tar:
        if not m.isfile() or 'trace_full' not in m.name: continue
        raw=tar.extractfile(m).read(); raw=gzip.decompress(raw) if raw[:2]==b'\x1f\x8b' else raw
        if b'"flight"' not in raw: continue
        n+=1; j=orjson.loads(raw); t0=j['timestamp']%86400; cs=None; seg={}
        for p in j['trace']:
            if p[8] and p[8].get('flight'): cs=p[8]['flight'].strip()
            if cs in ALL and p[1] is not None: seg.setdefault(cs,[]).append(p)
        for c,P in seg.items():
            rt=ALL[c]; air=[p for p in P if p[3] not in(None,'ground') and p[3]>3000]
            if len(air)<4: continue
            for i,x in enumerate(rt):
                if x=='WADD' and i+1<len(rt) and rt[i+1] in AP:
                    to=AP[rt[i+1]]; p=air[0]; d=gc(B,p[1:3]); D=gc(B,to); q=air[min(len(air)-1,30)]
                    if d+gc(p[1:3],to)<D*1.12+120 and gc(B,q[1:3])>=d-5 and d<D*.97: O.append((round(t0+p[0]-60*est(d,0,0)),to[2],c,j.get('t',''),round(d),rt[i+1]))
                if x=='WADD' and i>0 and rt[i-1] in AP:
                    fr=AP[rt[i-1]]; p=air[-1]; d=gc(B,p[1:3]); D=gc(B,fr); q=air[max(0,len(air)-30)]
                    if d+gc(p[1:3],fr)<D*1.12+120 and gc(B,q[1:3])>=d-5: I.append((round(t0+p[0]+60*(est(d,0,0)+4)),fr[2],c,j.get('t',''),round(d),rt[i-1]))
                if x=='WIII' and i+1<len(rt) and rt[i+1] in AP: # check
                    low=[p for p in P if gc(J,p[1:3])<8 and (p[3]=='ground' or (p[3] or 9e9)<900)]; far=[p for p in air if low and p[0]>low[-1][0] and gc(J,p[1:3])>500]
                    if low and far and far[0][0]-low[-1][0]<7200: d=gc(J,far[0][1:3]); C.append((round((far[0][0]-low[-1][0])/60-est(d,0,0),1),round(d)))
    json.dump([O,I,C],open(f'd/bali-{day}.json','w')); e=np.array([c[0] for c in C]); print(day,n,'out',len(O),'in',len(I),'dom',sum(o[1]=='ID' for o in O),'check',len(e),np.percentile(e,[10,50,90]) if len(e) else '',flush=True)
for d in sys.argv[1:]:
    try: run(d)
    except Exception as e: print(d,'GAGAL',repr(e),flush=True)
