"""Pull low-level flight over Indonesia from the adsb.lol daily archive (ODbL 1.0).
Keeps every position below 6500 ft pressure altitude inside the box, for all
aircraft that are not on the ground. Aircraft addresses are dropped; the type is kept, and
a number that is the same for the same aircraft on every day (a salted hash).
Usage: extract.py OUTDIR 2026-07-10 ..."""
import sys, os, io, zlib, tarfile, pickle, time, urllib.request, urllib.error
import orjson as json, hashlib
SALT = os.environ.get('SALT', 'set your own')      # the salt used is not published
from concurrent.futures import ProcessPoolExecutor
class Join(io.RawIOBase):
    """Archive parts read as one stream; resumes at the same byte after a drop."""
    def __init__(s, us): s.us = list(us); s.c = None; s.pos = 0; s.size = None; s.tries = 0
    def readable(s): return True
    def readinto(s, b):
        while s.us:
            try:
                if s.c is None:
                    s.c = urllib.request.urlopen(urllib.request.Request(s.us[0], headers={'Range': f'bytes={s.pos}-'}), timeout=60)
                    cr = s.c.headers.get('Content-Range'); s.size = int(cr.split('/')[1]) if cr else None
                d = s.c.read(len(b))
                if d: b[:len(d)] = d; s.pos += len(d); s.tries = 0; return len(d)
                if s.size and s.pos < s.size: raise OSError('short')
            except Exception as e:
                if not (isinstance(e, urllib.error.HTTPError) and e.code == 404):
                    s.c = None; s.tries += 1
                    if s.tries > 8: raise
                    time.sleep(3 * s.tries); continue
            s.us.pop(0); s.c = None; s.pos = 0; s.tries = 0
        return 0
def go(a):
    out, day = a; f = f'{out}/{day}.pkl'
    if os.path.exists(f): return
    y = day.replace('-', '.'); T = f'v{y}-planes-readsb-prod-0'
    U = f'https://github.com/adsblol/globe_history_{day[:4]}/releases/download/{T}/{T}.tar.'
    keep, n, t0 = [], 0, time.time()
    try:
        tar = tarfile.open(fileobj=io.BufferedReader(Join([U + x for x in ('aa', 'ab', 'ac')]), 1 << 22), mode='r|')
        for m in tar:
            if not m.isfile() or 'trace_full' not in m.name or m.size > 1 << 25: continue
            raw = tar.extractfile(m).read(); n += 1; tar.members = []; raw = zlib.decompressobj(31).decompress(raw, 1 << 27) if raw[:2] == b'\x1f\x8b' else raw
            if not raw: continue
            j = json.loads(raw); P = []
            for p in j['trace']:
                if not (-11.2 < p[1] < 6.2 and 94.8 < p[2] < 141.05) or not isinstance(p[3], (int, float)) or p[3] > 6500: continue
                P.append((round(j['timestamp'] + p[0], 1), p[1], p[2], p[3], p[4], p[5], p[7], p[10] if len(p) > 10 else None, str(p[9])[:6]))
            if len(P) > 10: keep.append((j.get('icao', '')[:2] == '8a', j.get('t', ''), j.get('desc', ''), (j['trace'][0][8] or {}).get('category') if j['trace'][0][8] else None, P, hashlib.sha256((SALT + j.get('icao', '')).encode()).hexdigest()[:12]))
    except Exception as e: print(day, 'stopped', repr(e)[:100], n, flush=True)
    if n > 1000: pickle.dump(keep, open(f, 'wb')); print(day, 'files', n, 'kept', len(keep), round(time.time() - t0), 's', flush=True)

if __name__ == '__main__':
    with ProcessPoolExecutor(2) as ex: list(ex.map(go, [(sys.argv[1], d) for d in sys.argv[2:]]))
