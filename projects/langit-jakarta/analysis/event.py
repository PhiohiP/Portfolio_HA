# Half-hour counts around Jakarta and Singapore for flagged days and matched controls. No identities, no emitter location.
import sys,subprocess,tarfile,gzip,orjson,json,os,datetime as dt
from concurrent.futures import ProcessPoolExecutor
BOX={'Jakarta':(-7.3,-4.8,105.4,108.2),'Singapore':(.4,2.4,103,105)}
def one(day):
    out=f'events/{day}.json'; os.makedirs('events',exist_ok=True)
    if os.path.exists(out): return
    v=day.replace('-','.')
    for inst in('prod-0','staging-0'):
        T=f'v{v}-planes-readsb-{inst}'; U=f'https://github.com/adsblol/globe_history_2026/releases/download/{T}/{T}.tar'
        p=subprocess.Popen(['bash','-c',f'curl -sfL --retry 3 {U}.aa && {{ curl -sfL --retry 3 {U}.ab && curl -sfL --retry 3 {U}.ac; }} || curl -sfL {U} ; true'],stdout=subprocess.PIPE,bufsize=1<<22); n=0
        S={k:[[set() for _ in range(6)] for _ in range(48)] for k in BOX}; W={k:[set(),set(),set(),set()] for k in BOX}
        try:
            tar=tarfile.open(fileobj=p.stdout,mode='r|')
            for m in tar:
                if 'trace_full_' not in m.name: continue
                b=tar.extractfile(m).read(); n+=1; b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
                if not b: continue
                d=orjson.loads(b); base=d['timestamp']; q=None; h=d['icao']
                for r in d['trace']:
                    a=r[8] if len(r)>8 else None
                    if a and 'nic' in a: q=(r[0],a.get('nic') or 0,a.get('nac_p') or 0)
                    la,lo,al=r[1],r[2],r[3]
                    if la is None or not(-7.3<la<2.4 and 103<lo<108.2) or al=='ground' or not q or r[0]-q[0]>60 or not str(r[9] if len(r)>9 else '').startswith('adsb'): continue
                    for k,(a0,a1,o0,o1) in BOX.items():
                        if a0<la<a1 and o0<lo<o1:
                            s=S[k][int((base+r[0])%86400//1800)]; low=isinstance(al,(int,float)) and al<10000; bad=q[1]<7; s[0].add(h); W[k][0].add(h)
                            if low: s[2].add(h); W[k][2].add(h)
                            if bad: s[1].add(h); W[k][1].add(h)
                            if bad and low: s[3].add(h); W[k][3].add(h)
                            if q[2]<8: s[4].add(h)
        except tarfile.TarError as e: print(day,inst,e,n,flush=True)
        if n>1000: json.dump({'day':day,'files':n,**{k:{'hh':[[len(x) for x in s[:5]] for s in S[k]],'day':[len(x) for x in W[k]]} for k in BOX}},open(out,'w')); print(day,n,[len(x) for x in W['Jakarta']],[len(x) for x in W['Singapore']],flush=True); return
    print(day,'MISSING',flush=True)
if __name__=='__main__':
    L=json.load(open('screen.json'))['list']; F=sorted(set(L['Jakarta']+L['Singapore'])); C=[str(dt.date.fromisoformat(d)-dt.timedelta(7)) for d in F]; C=[c for c in C if c not in F]
    with ProcessPoolExecutor(2) as ex: list(ex.map(one,F+C[::2]))
    print('DONE',flush=True)
