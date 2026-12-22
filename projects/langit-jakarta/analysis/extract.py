# Tracks within 100 NM of Soekarno-Hatta. Aircraft ids are replaced by a number that is only valid inside one file.
import json,gzip,tarfile,orjson,pickle,os,io,datetime as dt
from math import radians,cos,hypot
from concurrent.futures import ProcessPoolExecutor
import urllib.request,urllib.error,time
class Join(io.RawIOBase):
    """Reads the archive parts in a row; after a dropped connection it resumes at the same byte."""
    def __init__(s,us): s.us=list(us); s.c=None; s.pos=0; s.size=None; s.tries=0
    def readable(s): return True
    def readinto(s,b):
        while s.us:
            try:
                if s.c is None:
                    s.c=urllib.request.urlopen(urllib.request.Request(s.us[0],headers={'Range':f'bytes={s.pos}-'}),timeout=60); cr=s.c.headers.get('Content-Range'); s.size=int(cr.split('/')[1]) if cr else None
                d=s.c.read(len(b))
                if d: b[:len(d)]=d; s.pos+=len(d); s.tries=0; return len(d)
                if s.size and s.pos<s.size: raise OSError('short')
            except urllib.error.HTTPError as e:
                if e.code!=404:
                    s.tries+=1; s.c=None
                    if s.tries>8: raise
                    time.sleep(4*s.tries); continue
            except Exception:
                s.c=None; s.tries+=1
                if s.tries>8: raise
                time.sleep(3*s.tries); continue
            s.us.pop(0); s.c=None; s.pos=0; s.tries=0
        return 0
A=(-6.1256,106.6559); K=cos(radians(A[0]))
def xy(la,lo): return (lo-A[1])*111.32*K,(la-A[0])*110.57
def go(day):
    f=f'tracks/{day}.pkl'
    if os.path.exists(f): return
    y=day.replace('-','.')
    for inst in('prod-0','staging-0'):
        T=f"v{y}-planes-readsb-{inst}"; U=f'https://github.com/adsblol/globe_history_2026/releases/download/{T}/{T}.tar.'; out=[]; n=0
        try:
            tar=tarfile.open(fileobj=io.BufferedReader(Join([U+x for x in('aa','ab','ac')]),1<<22),mode='r|')
            for m in tar:
                if not m.isfile() or 'trace_full' not in m.name: continue
                n+=1; raw=tar.extractfile(m).read(); raw=gzip.decompress(raw) if raw[:2]==b'\x1f\x8b' else raw
                if not raw: continue
                j=orjson.loads(raw); t0=j['timestamp']%86400; P=[]; nic=None; tq=-1e9
                for p in j['trace']:
                    i=p[8]
                    if i and 'nic' in i: nic=i['nic']; tq=p[0]
                    if not(-7.9<p[1]<-4.3 and 104.9<p[2]<108.4): continue
                    x,z=xy(p[1],p[2])
                    if hypot(x,z)>185: continue
                    P.append((t0+p[0],round(x,2),round(z,2),0 if p[3]=='ground' else p[3],p[4],str(p[9])[:4],nic if p[0]-tq<=60 else None,p[3]=='ground'))
                if len(P)>5: out.append((j.get('t',''),P))
        except tarfile.TarError as e: print(day,inst,e,n,flush=True)
        if n>1000: pickle.dump(out,open(f,'wb')); print(day,n,len(out),flush=True); return
    print(day,'MISSING',flush=True)
def safe(d):
    try: go(d)
    except Exception as e: print(d,'GAGAL',repr(e),flush=True)
if __name__=='__main__':
    import sys
    with ProcessPoolExecutor(2) as ex: list(ex.map(safe,sys.argv[1:]))
