import sys,json,struct,pickle,datetime as dt,re,collections,numpy as np,os
from math import hypot
# run inside this folder, after extract.py and event.py
from tl import E,L
S='../site/flights/'; have={f[:10] for f in os.listdir('tracks')}
AIR=re.compile(r'^(A3[0-9]{2}|A[23][0-9][NK]|A19N|A20N|A21N|B7[0-9]{2}|B3[789]M|B3XM|B73[0-9]|B74[0-9FSR]|B75[0-9]|B76[0-9]|B77[0-9LWF]|B78[0-9X]|B77W|B77L|AT[47][0-9]|E[17][0-9]{2}|E29[05]|CRJ.|BCS.|MD11|DH8.|AT7.)$'); WIDE=re.compile(r'^(A3[3-8]|B7[4678]|MD11)'); PROP=re.compile(r'^(AT|DH)')
def load(d,num=None): # (type, points, running number of the aircraft)
    return [(t,[p for p in P if isinstance(p[3],(int,float))],num[k] if num else k) for k,(t,P) in enumerate(pickle.load(open(f'tracks/{d}.pkl','rb'))) if AIR.match(t or '')]
def clean(P):
    Q=[P[0]]
    for p in P[1:]:
        d=max(p[0]-Q[-1][0],.5)
        if hypot(p[1]-Q[-1][1],p[2]-Q[-1][2])/d<.36 or d>300: Q.append(p)
    return Q
def simp(P): # keep state changes, otherwise only points that a straight line in time would miss by 100 m or 80 ft
    keep=[0]; i=0
    while i<len(P)-1:
        j=i+1; best=i+1
        while j<len(P) and j-i<60 and P[j][0]-P[i][0]<150:
            if st(P[j])!=st(P[i]) or P[j][0]-P[j-1][0]>30: best=max(best,j-1 if j-1>i else j); break
            t0,t1=P[i][0],P[j][0]; ok=True
            for k in range(i+1,j):
                f=(P[k][0]-t0)/max(t1-t0,1e-6)
                if hypot(P[i][1]+f*(P[j][1]-P[i][1])-P[k][1],P[i][2]+f*(P[j][2]-P[i][2])-P[k][2])>.1 or abs(P[i][3]+f*(P[j][3]-P[i][3])-P[k][3])>80: ok=False; break
            if not ok: break
            best=j; j+=1
        keep.append(best); i=best
    return [P[k] for k in keep]
st=lambda p:p[8] # state of the stretch that starts at this point: 0 good, 1 poor, 2 nothing received for over 30 s, 3 position received but no quality, or on the ground
def mark(P): return [(*p[:8],2 if q and q[0]-p[0]>30 else 3 if p[7] or p[6] is None else 1 if p[6]<7 else 0) for p,q in zip(P,P[1:]+[None])]
def window(files,off,a,b): # seconds since 00:00 UTC of the first file
    same=pickle.load(open(f'same_{files[1]}.pkl','rb')) if len(files)>1 else {} # which records on both sides of 07:00 WIB are one aircraft, see same.py
    by={}
    for f,o in zip(files,off):
        for t,P,n in load(f,same.get(f)): by.setdefault(n,(t,[]))[1].extend((p[0]+o,*p[1:]) for p in P)
    out=list(by.values())
    F=[]; R=[]
    for ac,(t,P) in enumerate(out):
        P=[p for p in P if a<=p[0]<=b and hypot(p[1],p[2])<168]
        Q=[(p[0]-a,p[6]<7) for p in P if p[6] is not None and not p[7]] # every report in the air that came with a quality value
        if Q: R.append(Q)
        if len(P)<8: continue
        P=mark(clean(P)); s=[P[0]]
        for p in P[1:]+[None]:
            if p is None or p[0]-s[-1][0]>420:
                if len(s)>=8 and max(hypot(q[1]-s[0][1],q[2]-s[0][2]) for q in s)>4: F.append((2 if WIDE.match(t) else 1 if PROP.match(t) else 0,ac,simp(s)))
                s=[]
            if p: s.append(p)
    return F,R
def write(name,F,a,b):
    buf=struct.pack('<4sHII',b'LJK2',len(F),int(a),int(b)); bins=[[set(),set()] for _ in range(int((b-a)//600)+1)]
    num={}
    for i,(c,ac,P) in enumerate(F): # aircraft are numbered 0, 1, 2 in this file only
        buf+=struct.pack('<BHH',c,num.setdefault(ac,len(num)),len(P))
        for p,q in zip(P,P[1:]+[P[-1]]):
            buf+=struct.pack('<HhhH',int((p[0]-a)/1),int(p[1]*100),int(p[2]*100),(min(int(max(p[3],0)/10),16383)<<2)|st(p))
    # share per 10 min straight from the full tracks
    open(S+name,'wb').write(buf); return len(buf)
def bins(R,n): # per ten minutes: aircraft heard, and aircraft with at least one poor report
    B=[[set(),set()] for _ in range(n)]
    for i,Q in enumerate(R):
        for t,bad in Q:
            k=int(t//600)
            if k<n: B[k][0].add(i); B[k][1].add(i) if bad else None
    return [[len(x),len(y)] for x,y in B]
def firsts(R): return [sorted(int(Q[0][0]) for Q in R),sorted(int(next(t for t,b in Q if b)) for Q in R if any(b for _,b in Q))] # when each aircraft was first heard, and first poor
if __name__=='__main__':
    ctrl=sorted(have-set(L['Jakarta'])-{'2026-03-19'}); idx=[]
    ev=[d for d in L['Jakarta'] if d!='2026-04-07']
    for d in ev:
        hh=E[d]['Jakarta']['hh']; act=[i for i,(x,y,*_) in enumerate(hh) if y>=4 and y/x>=.1]
        blocks=[] # the block with most degraded reports
        for i in act:
            if blocks and i-blocks[-1][-1]<=6: blocks[-1].append(i)
            else: blocks.append([i])
        run=max(blocks,key=lambda B:sum(hh[i][1] for i in B))
        if d=='2026-08-17' or not run: run=[i for i in act if i<14]
        a,b=max(0,run[0]*1800-3600),min(86399,(run[-1]+1)*1800+3600)
        D=dt.date.fromisoformat(d); c=sorted(ctrl,key=lambda c:(abs((dt.date.fromisoformat(c)-D).days)%7!=0,abs((dt.date.fromisoformat(c)-D).days)))[0]
        if d=='2026-04-08': fe=(['2026-04-07',d],(0,86400)); fc=(['2026-03-31','2026-04-01'],(0,86400)); a,b=20.5*3600,86400+6*3600; base='2026-04-07'
        else: fe=([d],(0,)); fc=([c],(0,)); base=d
        (x,rx),(y,ry)=window(*fe,a,b),window(*fc,a,b); n=int((b-a)//600); n1=write(d+'.bin',x,a,b); n2=write(d+'-n.bin',y,a,b)
        idx.append(dict(day=d,normal='2026-04-01' if d=='2026-04-08' else c,start=int(a+25200-(86400 if d=='2026-04-08' else 0)),len=int(b-a),bins=bins(rx,n),heard=firsts(rx),nheard=firsts(ry))); print(d,idx[-1]['normal'],'WIB',f"{idx[-1]['start']/3600:.1f}",f"{(b-a)/3600:.1f} jam",len(x),len(y),n1//1000,n2//1000,'KB',[round(100*v/max(u,1)) for u,v in idx[-1]['bins']][::3])
    cal=[[d if d!='2026-04-07' else '2026-04-07',[round(100*y/x) if x>=8 else -1 for x,y,*_ in E[d]['Jakarta']['hh']]] for d in L['Jakarta']]
    json.dump(dict(days=idx,cal=cal),open(S+'index.json','w'),separators=(',',':'))
