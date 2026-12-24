"""Rules fixed before running: all R/B and DEB (Starlink etc. excluded: they manoeuvre). Issue time = 24 h and 72 h before 00 UTC of decay day.
Only TLEs whose git commit precedes issue time. Drag fitted from the last ~2 days of TLEs. 1-sigma 20% on remaining time (protocol middle row).
Baseline: last mean decay rate continued in a straight line to 120 km, +/-25%. Truth is a day, so score vs 12 UTC and count overlap with the day."""
import json,csv,datetime as D,numpy as np,pymsis
from sgp4.api import Satrec
sw={r['DATE']:r for r in csv.DictReader(open('data/sw.csv'))}
tr=json.load(open('repo_fallen/docs/data/track.json'))['objects'];T=json.load(open('fallen_tles.json'))
ep=lambda l:D.datetime(2000+int(l[18:20]),1,1)+D.timedelta(days=float(l[20:32])-1)
mu,Re=398600.4418,6378.135;u=np.linspace(0,2*np.pi,24,endpoint=False)
def drag(a,inc,raan,day):   # orbit-mean rho (kg/m3)
    r=sw[(day-D.timedelta(days=1)).strftime('%Y-%m-%d')];F,Fa,Ap=(float(r[k]) for k in('F10.7_OBS','F10.7_OBS_LAST81','AP_AVG'))
    lat=np.degrees(np.arcsin(np.sin(inc)*np.sin(u)));gm=2*np.pi*((day-D.datetime(2000,1,1,12)).total_seconds()/86400*1.00273790935+.7790572732640)
    lon=np.degrees(raan+np.arctan2(np.cos(inc)*np.sin(u),np.cos(u))-gm);lon=(lon+180)%360-180
    h=a-Re*(1-np.sin(np.radians(lat))**2/298.257);n=len(u)
    return np.nanmean(pymsis.calculate(np.full(n,np.datetime64(day)),lon,lat,h,np.full(n,F),np.full(n,Fa),np.full((n,7),Ap),version=0)[...,0])
def decay(a,inc,raan,t,B,issue,stop,tmax=60):
    t0=t
    while a-Re>stop and (t-t0).total_seconds()<tmax*86400:
        rate=np.sqrt(mu*a)*drag(a,inc,raan,min(t,issue))*B*1000 # km/s
        dt=min(3*3600,max(60,.5/rate));a-=rate*dt;t+=D.timedelta(seconds=dt)
        if stop<0:break
    return t,a
def fitB(x0,x1,issue):
    lo,hi=1e-4,1.
    for _ in range(22):
        B=np.sqrt(lo*hi);a,t=x0[1],x0[0]
        while t<x1[0] and a>Re+100:
            dt=min(3*3600,(x1[0]-t).total_seconds());a-=np.sqrt(mu*a)*drag(a,x0[2],x0[3],min(t,issue))*B*1000*dt;t+=D.timedelta(seconds=dt+1e-3)
        lo,hi=(B,hi) if a>x1[1] else(lo,B)
    return B
def iscore(l,h,y,al=.1):return (h-l)+2/al*(max(l-y,0)+max(y-h,0))
res=[]
for lead in(24,72):
    for k,o in tr.items():
        f=o.get('final')
        if not f or o['type'] not in('R/B','DEB'):continue
        day=D.datetime.fromisoformat(f['t'][:10]);iss=day-D.timedelta(hours=lead)
        L=[]
        for a,b,c in T.get(k,[]):
            if D.datetime.fromisoformat(c).astimezone(D.timezone.utc).replace(tzinfo=None)<=iss:
                s=Satrec.twoline2rv(a,b);L.append((ep(a),s.a*Re,s.inclo,s.nodeo))
        L=sorted(set(L))
        if len(L)<2:continue
        x1=L[-1];prev=[x for x in L if .8<=(x1[0]-x[0]).total_seconds()/86400<=4]
        if not prev or x1[1]>=prev[-1][1]:continue
        x0=min(prev,key=lambda x:abs((x1[0]-x[0]).total_seconds()/86400-2));B=fitB(x0,x1,iss)
        te,_=decay(x1[1],x1[2],x1[3],x1[0],B,iss,90);R=(te-x1[0]).total_seconds()/3600
        rate=(x0[1]-x1[1])/((x1[0]-x0[0]).total_seconds()/3600);R0=(x1[1]-Re-120)/rate
        y=(day+D.timedelta(hours=12)-x1[0]).total_seconds()/3600
        l,h=R*np.exp(-1.645*.2),R*np.exp(1.645*.2);l0,h0=R0*.75,R0*1.25
        res.append(dict(lead=lead,id=k,name=o['name'],y=y,R=R,R0=R0,hit=l<=y+12 and h>=y-12,hit0=l0<=y+12 and h0>=y-12,s=iscore(l,h,y),s0=iscore(l0,h0,y),err=(R-y)/y))
for lead in(24,72):
    q=[r for r in res if r['lead']==lead];print(f'\nLEAD {lead}h n={len(q)}')
    for r in q:print(f"{r['id']} {r['name'][:22]:22} true {r['y']:.0f}±12h model {r['R']:.0f} base {r['R0']:.0f} hit {r['hit']} {r['hit0']}")
    if q:print('hits model',sum(r['hit'] for r in q),'base',sum(r['hit0'] for r in q),'median|rel err|',round(float(np.median([abs(r['err']) for r in q])),2),'mean interval score model/base',round(np.mean([r['s'] for r in q])),round(np.mean([r['s0'] for r in q])))
