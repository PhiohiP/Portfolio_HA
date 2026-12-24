"""Neural drag-field pilot, 120-400 km. Rules fixed before running.
Learn: log rho_true = log rho_NRLMSISE00 + g(h, F10.7, F81, ap now, ap 24h mean, |inc|), with one drag number per object-segment eliminated in closed form.
Data: public TLE snapshots (fallen repo). Train on TLEs with epoch < 28 Nov 2026. Test: reentries on/after 1 Dec, forecasts issued 24/48/72 h before the reference time; test objects removed from training.
Reference time: last TLE (must be <175 km) + physics from there. Forecasts use TLEs with commit time <= issue and space weather up to the previous day.
Compared: physics, physics+neural, and the repo author's own published forecast (SGP4 corrected) at the same issue time."""
import json,csv,datetime as D,numpy as np,torch,pymsis,sys,re
from sgp4.api import Satrec
torch.manual_seed(0);np.random.seed(0);torch.set_num_threads(2)
mu,Re=398600.4418,6378.135;E0=D.datetime(2026,10,20);H=lambda t:(t-E0).total_seconds()/3600
sw={r['DATE']:r for r in csv.DictReader(open('data/sw.csv'))}
days=[(E0+D.timedelta(days=i)) for i in range(68)]
def swd(d):
    k=d.strftime('%Y-%m-%d')
    while k not in sw or not sw[k]['AP_AVG'] or not sw[k]['F10.7_OBS']:
        d-=D.timedelta(days=1);k=d.strftime('%Y-%m-%d')
    r=sw[k];return float(r['F10.7_OBS']),float(r['F10.7_OBS_LAST81']),float(r['AP_AVG'])
SW=np.array([swd(d) for d in days])
hg=np.concatenate([np.arange(80,200,5),np.arange(200,461,10)]).astype(float);latg=np.array([-85,-65,-45,-25,-8,8,25,45,65,85.]);lst=np.arange(0,360,45.)
# table of zonal-mean log density, one per day and per (F,Fa,Ap) of that day
tab=np.zeros((len(days),len(hg),len(latg)))
for i,d in enumerate(days):
    hh,la,lo=np.meshgrid(hg,latg,lst,indexing='ij');n=hh.size;F,Fa,Ap=SW[i];Fp=SW[max(i-1,0)][0]
    r=pymsis.calculate(np.full(n,np.datetime64(d+D.timedelta(hours=12))),lo.ravel()-180,la.ravel(),hh.ravel(),np.full(n,Fp),np.full(n,Fa),np.full((n,7),Ap),version=0)[...,0].reshape(hh.shape);tab[i]=np.log(r.mean(-1))
u=np.linspace(0,2*np.pi,48,endpoint=False)
def wts(inc):
    l=np.degrees(np.arcsin(np.clip(np.sin(inc)*np.sin(u),-1,1)));W=np.zeros(len(latg));j=np.clip(np.searchsorted(latg,l)-1,0,len(latg)-2);f=np.clip((l-latg[j])/(latg[j+1]-latg[j]),0,1);np.add.at(W,j,1-f);np.add.at(W,j+1,f);return W/len(u)
def lrho(h,di,W):  # h array, day idx array -> log orbit-mean density
    j=np.clip(np.searchsorted(hg,h)-1,0,len(hg)-2);f=(h-hg[j])/(hg[j+1]-hg[j]);r=(1-f)[:,None]*tab[di,j]+f[:,None]*tab[di,j+1];return np.log((np.exp(r)*W).sum(-1))
def feat(h,di,inc):
    a1=SW[np.maximum(di-1,0)];a=SW[di];return np.stack([(h-220)/80,((h-220)/80)**2,(a1[:,0]-150)/40,(a1[:,1]-150)/40,np.log1p(a[:,2])-2.3,np.log1p(a1[:,2])-2.3,np.full(len(h),np.sin(inc))],-1)
T=json.load(open('fallen_tles.json'));tr=json.load(open('repo_fallen/docs/data/track.json'))['objects']
ep=lambda l:D.datetime(2000+int(l[18:20]),1,1)+D.timedelta(days=float(l[20:32])-1)
def series(k):
    S={}
    for a,b,c in T.get(k,[]):
        s=Satrec.twoline2rv(a,b);t=H(ep(a));ct=H(D.datetime.fromisoformat(c).astimezone(D.timezone.utc).replace(tzinfo=None))
        if t not in S or ct<S[t][3]:S[t]=(t,s.a*Re,s.inclo,ct,s.ecco)
    return np.array(sorted(S.values()))
low={}
for k in T:
    s=Satrec.twoline2rv(*sorted(T[k],key=lambda x:x[0][18:32])[-1][:2])
    if (s.a-1)*6378.135<430 and s.ecco<.02 and s.a>1.01:
        z=series(k)
        if len(z)>=4:low[k]=z
print('low near-circular objects',len(low))
# reference reentry
def roll(a,inc,t,lB,g=None,stop=90.,freeze=None,tmax=24*40):
    """vectorised over lB samples"""
    lB=np.atleast_1d(lB).astype(float);n=len(lB);A=np.full(n,a);tt=np.full(n,t);W=wts(inc);out=np.full(n,np.nan);live=np.ones(n,bool)
    while live.any() and (tt[live].min()-t)<tmax:
        h=A[live]-Re;di=np.clip((tt[live]//24).astype(int),0,len(days)-1)
        if freeze is not None:di=np.minimum(di,freeze)
        l=lrho(h,di,W)
        if g is not None:l=l+g(h,di,inc)
        rate=np.sqrt(mu*A[live])*np.exp(l+lB[live])*1000*3600;dt=np.clip(np.minimum(.6,.03*(h-70))/rate,1/120,4)
        A[live]-=rate*dt;tt[live]+=dt;dn=np.where(live)[0][A[live]-Re<stop];out[dn]=tt[dn];live[dn]=False
    return out
def fit(z0,z1,seg,inc,g=None,freeze=None):
    """log B from observed path between two epochs"""
    q=np.linspace(z0[0],z1[0],40);a=np.interp(q,seg[:,0],seg[:,1]);di=np.clip((q//24).astype(int),0,len(days)-1)
    if freeze is not None:di=np.minimum(di,freeze)
    l=lrho(a-Re,di,wts(inc))
    if g is not None:l=l+g(a-Re,di,inc)
    I=np.trapezoid(np.sqrt(mu*a)*np.exp(l)*1000*3600,q);return np.log((z0[1]-z1[1])/I)
ref={}
for k,o in tr.items():
    if o.get('final') and k in low and (z:=low[k])[-1,1]-Re<175:
        p=z[(z[-1,0]-z[:,0]>6)&(z[-1,0]-z[:,0]<30)]
        if len(p) and p[-1,1]>z[-1,1]:
            b=fit(p[0],z[-1],z,z[-1,2]);t=roll(z[-1,1],z[-1,2],z[-1,0],b)[0];fd=H(D.datetime.fromisoformat(o['final']['t'][:10]))
            if fd-3<=t<=fd+27:ref[k]=(t,t-z[-1,0],o['type'],o['name'])
print('reentries with hour-level reference',len(ref),'median hours from last TLE to reference',round(np.median([v[1] for v in ref.values()]),1))
cutT=H(D.datetime(2026,11,28));test=[k for k,v in ref.items() if v[0]>=H(D.datetime(2026,12,1))];print('test objects',len(test),{t:sum(ref[k][2]==t for k in test) for t in('R/B','DEB','PAY')})
