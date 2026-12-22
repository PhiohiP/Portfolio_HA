# ROTI: how rough the ionosphere is above a ground GPS receiver. 30 s data, 5 min windows, satellites above 30 degrees.
import sys,re,os,json,subprocess,datetime as dt,numpy as np,hatanaka,gzip,urllib.request,concurrent.futures as cf
BKG='https://igs.bkg.bund.de/root_ftp/IGS/'; ST={'NTUS':('NTUS00SGP_R','_30S_MO'),'JOG2':('JOG200IDN_R','_30S_MO'),'XMIS':('XMIS00AUS_R','_30S_MO'),'BAKO':('BAKO00IDN_R','')}
def get(u,f):
    if os.path.exists(f) and os.path.getsize(f)>1000: return True
    r=subprocess.run(['curl','-sSfL','--retry','2','-m','180','-o',f,u],capture_output=True); return r.returncode==0
def fetch(st,d):
    y,doy=d.year,d.timetuple().tm_yday; f=f'gnss/{st}_{y}{doy:03d}.gz'
    if st!='BAKO': n,s=ST[st]; return f if get(f'{BKG}obs/{y}/{doy:03d}/{n}_{y}{doy:03d}0000_01D{s}.crx.gz',f) else None
    try:
        j=json.load(urllib.request.urlopen(f'https://data.gnss.ga.gov.au/api/rinexFiles?stationId=BAKO&startDate={d}T00:00:00Z&endDate={d}T23:59:59Z&filePeriod=01D&fileType=obs',timeout=60)); j=[x for x in j if x['fileType']=='obs' and x['rinexVersion']=='3']; return f if j and get(j[0]['fileLocation'],f) else None
    except Exception as e: return None
def nav(d):
    y,doy=d.year,d.timetuple().tm_yday; f=f'gnss/nav_{y}{doy:03d}.gz'
    if not get(f'{BKG}BRDC/{y}/{doy:03d}/BRDC00WRD_R_{y}{doy:03d}0000_01D_MN.rnx.gz',f): get(f'{BKG}BRDC/{y}/{doy:03d}/BRDC00WRD_S_{y}{doy:03d}0000_01D_MN.rnx.gz',f)
    E={}; L=gzip.open(f,'rt').read().split('\n'); i=next(k for k,l in enumerate(L) if 'END OF HEADER' in l)+1
    while i<len(L):
        if re.match(r'G\d\d ',L[i]):
            v=[]; 
            for k in range(8): l=L[i+k][4 if k else 23:]; v+=[float((l[j:j+19].replace('D','E').strip() or '0')) for j in range(0,len(l.rstrip()) if k else 57,19)][:4 if k else 3]+([0]*(4-len(range(0,len(l.rstrip()),19))) if k else [])
            E.setdefault(L[i][:3],[]).append(v); i+=8
        else: i+=1
    return E
def sat(v,t): # GPS broadcast orbit to ECEF
    _,_,_,iode,crs,dn,m0,cuc,e,cus,sqa,toe,cic,om0,cis,i0,crc,w,omd,idot=v[:20]; a=sqa*sqa; tk=(t-toe+302400)%604800-302400; M=m0+(np.sqrt(3.986005e14/a**3)+dn)*tk; Ek=M
    for _ in range(8): Ek=M+e*np.sin(Ek)
    ph=np.arctan2(np.sqrt(1-e*e)*np.sin(Ek),np.cos(Ek)-e)+w; u=ph+cus*np.sin(2*ph)+cuc*np.cos(2*ph); r=a*(1-e*np.cos(Ek))+crs*np.sin(2*ph)+crc*np.cos(2*ph); i=i0+cis*np.sin(2*ph)+cic*np.cos(2*ph)+idot*tk; O=om0+(omd-7.2921151467e-5)*tk-7.2921151467e-5*toe; x,y=r*np.cos(u),r*np.sin(u)
    return np.array([x*np.cos(O)-y*np.cos(i)*np.sin(O),x*np.sin(O)+y*np.cos(i)*np.cos(O),y*np.sin(i)])
def run(a):
    try: return run_(a)
    except Exception as e: print(a,repr(e),flush=True); return None
def run_(a):
    st,d=a; out=f'roti/{st}_{d}.json'
    if os.path.exists(out): return out
    f=fetch(st,d)
    if not f: return None
    try: T=hatanaka.decompress(open(f,'rb').read()).decode('ascii','replace').split('\n'); N=nav(d)
    except Exception as e: print(a,repr(e)); return None
    ty=None; i=0; pos=None; cur=None
    while 'END OF HEADER' not in T[i]:
        l=T[i]
        if 'APPROX POSITION' in l: pos=np.array([float(x) for x in l[:60].split()])
        if 'SYS / # / OBS TYPES' in l:
            if l[0]!=' ': cur=l[0]
            if cur=='G': ty=(ty or [])+l[7:60].split()
        i+=1
    i1=ty.index('L1C'); c2=[c for c in('L2W','L2X','L2L','L2S','L2P') if c in ty]; s1=ty.index('S1C') if 'S1C' in ty else None
    sow0=((d-dt.date(1980,1,6)).days%7)*86400; X={}; cn={}
    def val(l,k): 
        s=l[3+16*k:17+16*k].strip(); return float(s) if s else np.nan
    for l in T[i+1:]:
        if l[:1]=='>':
            p=l.split()
            if len(p)<8 or p[7] not in '01': t=-1; continue
            t=int(p[4])*3600+int(p[5])*60+int(float(p[6]))
            continue
        if l[:1]=='G' and t>=0 and t%30==0:
            l1=val(l,i1); l2=np.nan
            for c in c2:
                l2=val(l,ty.index(c))
                if l2==l2: break
            X.setdefault(l[:3],{})[t]=(l1,l2,val(l,s1) if s1 is not None else np.nan)
    up=pos/np.linalg.norm(pos); f1,f2=1575.42e6,1227.6e6; K=f1*f1*f2*f2/(40.3e16*(f1*f1-f2*f2)); R=[[] for _ in range(48)]; C=[[] for _ in range(48)]; 
    for s,o in X.items():
        if s not in N: continue
        t=np.array(sorted(o)); L1,L2,S=np.array([o[k] for k in t]).T; te=K*(L1*299792458/f1-L2*299792458/f2); rot=np.full(len(t),np.nan); ok=np.diff(t)==30; q=np.diff(te)*2; q[~ok]=np.nan; q[np.abs(q)>30]=np.nan; rot[1:]=q # large jumps are cycle slips
        for w in range(0,86400,300):
            m=(t>=w)&(t<w+300)
            if m.sum()<8: continue
            v=min(N[s],key=lambda v:abs((v[11]-sow0-w+302400)%604800-302400)); p=sat(v,sow0+w+150)-pos
            if p@up/np.linalg.norm(p)<.5: continue
            C[w//1800].append(np.nanmean(S[m])); z=rot[m]; z=z[z==z]
            if len(z)>=7: R[w//1800].append(float(np.std(z)))
    json.dump({'st':st,'d':str(d),'roti':[[len(r),float(np.mean(r)) if r else None,float(np.percentile(r,90)) if r else None,float(np.mean(np.array(r)>.5)) if r else None] for r in R],'cn0':[float(np.nanmean(c)) if c else None for c in C]},open(out,'w')); os.remove(f); return out
if __name__=='__main__':
    a,b=map(dt.date.fromisoformat,sys.argv[1:3]); D=[a+dt.timedelta(k) for k in range((b-a).days+1)]
    for d in D: 
        try: nav(d)
        except Exception as e: print('nav',d,repr(e))
    with cf.ProcessPoolExecutor(2) as ex: r=list(ex.map(run,[(s,d) for d in D for s in ST]))
    print(sum(x is not None for x in r),'of',len(r))
