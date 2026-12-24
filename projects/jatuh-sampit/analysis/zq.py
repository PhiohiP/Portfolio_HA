"""ZQ-2E second stage 101070: last public orbit (epoch 2026-10-18 06:56:31 UTC) -> impact. J2-J4 + NRLMSIS drag."""
import numpy as np,pymsis,csv,warnings;warnings.filterwarnings('ignore')
from sgp4.api import Satrec
from astropy.time import Time;from astropy.coordinates import TEME,ITRS,CartesianRepresentation as CR,CartesianDifferential as CD
import astropy.units as u
from astropy.utils import iers;iers.conf.auto_download=False;iers.conf.iers_degraded_accuracy='warn'
mu,Re,J2,J3,J4,we=398600.4418,6378.137,1.08263e-3,-2.5327e-6,-1.6196e-6,7.292115e-5
sw={r['DATE']:r for r in csv.DictReader(open('data/sw.csv'))}
def L(s):s=s.ljust(68);return s[:68]+str(sum(int(c) if c.isdigit() else c=='-' for c in s[:68])%10)
l1=L('1 A1070U 26234L   26291.28925219  .28011237  40938-5  22324-3 0  999');l2=L('2 A1070  98.0322 118.6228 0076313   0.7240 359.4155 16.42756169   61')
S0=Satrec.twoline2rv(l1,l2);e,r_,v_=S0.sgp4(S0.jdsatepoch,S0.jdsatepochF);assert e==0,e
T0=Time(S0.jdsatepoch,S0.jdsatepochF,format='jd',scale='utc');t64=np.datetime64(T0.isot)
g=TEME(CR(np.array(r_)*u.km,differentials=CD(np.array(v_)*u.km/u.s)),obstime=T0).transform_to(ITRS(obstime=T0))
x=g.cartesian.xyz.to_value(u.km);v=g.velocity.d_xyz.to_value(u.km/u.s);X0=np.concatenate([x,v+np.array([-we*x[1],we*x[0],0])])
def geo(r,t):
    R=np.linalg.norm(r,axis=0);sl=r[2]/R;f=1/298.257;h=R-Re*(1-f*sl**2);lat=np.degrees(np.arctan(r[2]/np.hypot(r[0],r[1])/(1-f)**2));lon=(np.degrees(np.arctan2(r[1],r[0])-we*t)+180)%360-180;return h,lat,lon
def dens(h,la,lo,t,ver):
    d=np.zeros(len(h));k=h<600
    if k.any():
        n=k.sum();T=t64+np.timedelta64(int(t),'s');D=str(T)[:10];r=sw[D];p=sw[str(np.datetime64(D)-1)];ap=float(r[f"AP{int(str(T)[11:13])//3+1}"])
        d[k]=np.nan_to_num(pymsis.calculate(np.full(n,T),lo[k],la[k],np.maximum(h[k],0),np.full(n,float(p['F10.7_OBS'])),np.full(n,float(r['F10.7_OBS_CENTER81'])),np.full((n,7),ap),version=ver)[...,0].ravel())
    return d
def acc(s,rho,B):
    x,v=s[:3],s[3:];r=np.linalg.norm(x,axis=0);z=x[2]/r;q=mu/r**2;a2=1.5*J2*q*(Re/r)**2;a3=.5*J3*q*(Re/r)**3;a4=.625*J4*q*(Re/r)**4
    c=-q+a2*(5*z*z-1)+a3*5*(7*z**3-3*z)+a4*(3-42*z*z+63*z**4);g=c*x/r;g[2]+=-2*a2*z+a3*(3-15*z*z)+a4*(12*z-28*z**3)
    vr=v-np.stack([-we*x[1],we*x[0],0*x[0]]);V=np.linalg.norm(vr,axis=0);return np.concatenate([v,g-.5*rho*B*V*vr*1000])
def step(s,t,dt,B,ver):
    h,la,lo=geo(s[:3],t);k1=acc(s,dens(h,la,lo,t,ver),B);m=s+dt/2*k1;h,la,lo=geo(m[:3],t+dt/2);r=dens(h,la,lo,t+dt/2,ver);k2=acc(m,r,B);k3=acc(s+dt/2*k2,r,B);e=s+dt*k3;h,la,lo=geo(e[:3],t+dt);k4=acc(e,dens(h,la,lo,t+dt,ver),B);return s+dt/6*(k1+2*k2+2*k3+k4)
hm=lambda t:str(t64+np.timedelta64(int(t),'s'))[11:19]
def shift(dv,dr=None):
    s=np.repeat(X0[:,None],len(dv),1);s[3:]*=(1+dv/7800/1.);return s
