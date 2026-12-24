import numpy as np,pymsis,csv
from astropy.time import Time;from astropy.coordinates import GCRS,ITRS,CartesianRepresentation as CR,CartesianDifferential as CD
import astropy.units as u
from astropy.utils import iers;iers.conf.auto_download=False;iers.conf.iers_degraded_accuracy='warn'
import warnings;warnings.filterwarnings('ignore')
mu,Re,J2,J3,J4,we=398600.4418,6378.137,1.08263e-3,-2.5327e-6,-1.6196e-6,7.292115e-5
sw={r['DATE']:r for r in csv.DictReader(open('data/sw.csv'))}
T0=Time(27657.4947222222+2430000,format='jd',scale='utc');t64=np.datetime64(T0.isot)
SMA,ECC,INC,RA,AOP,TA=6822.52008671266,.04962479751,20.812472793674,174.723445927276,288.933128646949,180.997813429728
B0=2.2*.00276
def kep(a,e):
    i,O,w,n=map(np.radians,(INC,RA,AOP,TA));p=a*(1-e*e);r=p/(1+e*np.cos(n))
    P=np.array([np.cos(O)*np.cos(w)-np.sin(O)*np.sin(w)*np.cos(i),np.sin(O)*np.cos(w)+np.cos(O)*np.sin(w)*np.cos(i),np.sin(w)*np.sin(i)])
    Q=np.array([-np.cos(O)*np.sin(w)-np.sin(O)*np.cos(w)*np.cos(i),-np.sin(O)*np.sin(w)+np.cos(O)*np.cos(w)*np.cos(i),np.cos(w)*np.sin(i)])
    R=P[:,None]*(r*np.cos(n))+Q[:,None]*(r*np.sin(n));V=(P[:,None]*(-np.sin(n))+Q[:,None]*(e+np.cos(n)))*np.sqrt(mu/p)
    g=GCRS(CR(R*u.km,differentials=CD(V*u.km/u.s)),obstime=T0).transform_to(ITRS(obstime=T0))
    x=g.cartesian.xyz.to_value(u.km);v=g.velocity.d_xyz.to_value(u.km/u.s);v=v+np.stack([-we*x[1],we*x[0],0*x[0]])
    return np.concatenate([x,v])
def geo(r,t):
    R=np.linalg.norm(r,axis=0);sl=r[2]/R;f=1/298.257;h=R-Re*(1-f*sl**2)
    lat=np.degrees(np.arctan(r[2]/np.hypot(r[0],r[1])/(1-f)**2));lon=(np.degrees(np.arctan2(r[1],r[0])-we*t)+180)%360-180
    return h,lat,lon
def go(dhp,B,stop=80.,dt=5.,tmax=30,track=False,ver=2.1,apmode='3h'):
    N=len(B);ra=SMA*(1+ECC);rp=SMA*(1-ECC)+dhp;s=kep((ra+rp)/2,(ra-rp)/(ra+rp))
    def sp(t):
        d=t64+np.timedelta64(int(t),'s');day=str(d)[:10];h=int(str(d)[11:13]);r=sw[day];p=sw[str(np.datetime64(day)-1)]
        return d,float(p['F10.7_OBS']),float(r['F10.7_OBS_CENTER81']),float(r[f'AP{h//3+1}'])
    def dens(s,t):
        h,la,lo=geo(s[:3],t);d=np.zeros(N);k=h<450
        if k.any():
            T,F,Fa,Ap=sp(t);n=k.sum();d[k]=np.nan_to_num(pymsis.calculate(np.full(n,T),lo[k],la[k],np.maximum(h[k],0),np.full(n,F),np.full(n,Fa),np.full((n,7),Ap if apmode=='3h' else float(sw[str(T)[:10]]['AP_AVG'])),version=ver)[...,0].ravel())
        return d
    def acc(s,rho):
        x,v=s[:3],s[3:];r=np.linalg.norm(x,axis=0);z=x[2]/r;q=mu/r**2;a2=1.5*J2*q*(Re/r)**2;a3=.5*J3*q*(Re/r)**3;a4=.625*J4*q*(Re/r)**4
        c=-q+a2*(5*z*z-1)+a3*5*(7*z**3-3*z)+a4*(3-42*z*z+63*z**4)
        ez=-2*a2*z+a3*(3-15*z*z)+a4*(12*z-28*z**3)
        g=c*x/r;g[2]+=ez
        vr=v-np.stack([-we*x[1],we*x[0],0*x[0]]);V=np.linalg.norm(vr,axis=0);return np.concatenate([v,g-.5*rho*B*V*vr*1000])
    t=0.;out=np.full((3,N),np.nan);tr=[]
    while t<tmax*3600 and np.isnan(out[0]).any():
        k1=acc(s,dens(s,t));m=s+dt/2*k1;r2=dens(m,t+dt/2);k2=acc(m,r2);k3=acc(s+dt/2*k2,r2);e=s+dt*k3;k4=acc(e,dens(e,t+dt))
        s=s+dt/6*(k1+2*k2+2*k3+k4);t+=dt;h,la,lo=geo(s[:3],t);nw=np.isnan(out[0])&(h<stop);out[:,nw]=np.stack([np.full(N,t/3600),la,lo])[:,nw]
        if track:tr.append((t,h[0],la[0],lo[0]))
        dead=~np.isnan(out[0]);s[:,dead]=np.array([42000,0,0,0,3.07,0])[:,None]
    return (out,tr) if track else out
