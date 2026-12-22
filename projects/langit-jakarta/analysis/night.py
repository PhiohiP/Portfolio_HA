# Evening traffic only (18:00-01:00 WIB = 11-18 UTC). Aircraft ids are replaced by a throwaway number.
import sys,subprocess,tarfile,gzip,orjson,json,os,random,collections
from concurrent.futures import ProcessPoolExecutor
STRONG='03.02 03.06 03.16 03.19 03.27 03.31 04.01 04.09 04.15 04.17'.split(); QUIET='03.07 03.14 03.21 03.24 03.29 04.03 04.05 04.11 04.14 04.19'.split()
def one(md):
    day='2026.'+md; out=f'nights/{day}.json'
    if os.path.exists(out): return day
    for inst in('prod-0','staging-0'):
        T=f'v{day}-planes-readsb-{inst}'; U=f'https://github.com/adsblol/globe_history_2026/releases/download/{T}/{T}.tar'
        p=subprocess.Popen(['bash','-c',f'curl -sfL --retry 3 {U}.aa && {{ curl -sfL --retry 3 {U}.ab && curl -sfL --retry 3 {U}.ac; }} || curl -sfL {U} ; true'],stdout=subprocess.PIPE,bufsize=1<<22); rows={}; n=0; nid=0
        try:
            tar=tarfile.open(fileobj=p.stdout,mode='r|')
            for m in tar:
                if 'trace_full_' not in m.name: continue
                b=tar.extractfile(m).read(); n+=1; b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
                if not b: continue
                d=orjson.loads(b); base=d['timestamp']; q=None; used=False
                for r in d['trace']:
                    a=r[8] if len(r)>8 else None
                    if a and 'nic' in a: q=(r[0],a.get('nic') or 0,a.get('nac_p') or 0,a.get('version'))
                    la,lo=r[1],r[2]
                    if la is None or not(-11<la<6 and 95<lo<141): continue
                    s=(base+r[0])%86400
                    if not 39600<=s<64800 or not q or r[0]-q[0]>60 or not str(r[9] if len(r)>9 else '').startswith('adsb') or r[3]=='ground': continue
                    if not used: nid+=1; used=True
                    x=rows.setdefault((nid,int(s//1800),int(la//2)*2,int(lo//2)*2),[0,0,0,11,d.get('t','')]); x[0]+=1; x[1]+=q[1]<7; x[2]+=q[2]<8; x[3]=min(x[3],q[1])
        except tarfile.TarError as e: 
            if n<1000: continue
            print(day,inst,'tar ended early',e,flush=True)
        if n<1000: continue
        json.dump({'day':day,'inst':inst,'files':n,'aircraft':nid,'rows':[[*k,*v] for k,v in rows.items()]},open(out,'w')); print(day,inst,n,nid,flush=True); return day
    print(day,'MISSING',flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as ex: list(ex.map(one,[x for p in zip(STRONG,QUIET) for x in p]))
    print('DONE',flush=True)
