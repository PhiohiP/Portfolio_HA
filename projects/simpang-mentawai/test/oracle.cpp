/* Back-to-back comparison with NASA DAIDALUS v2.0.4 (used as a library, not
 * copied). A: conflict prediction. B: which headings are unsafe. */
#include "Daidalus.h"
#include "CDCylinder.h"
#include <random>
#include <cstdio>
#include <cmath>
extern "C" {
#define static
#include "daa.c"
#undef static
}
using namespace larcfm;
static double edge(const daa_state_t&r,double T,double D,double H){ /* closest approach in units of the cylinder, dense time scan */
  double m=1e9; auto f=[&](double t){return fmax(hypot(r.e+r.ve*t,r.n+r.vn*t)/D,fabs(r.u+r.vu*t)/H);}; double b=0; for(int i=0;i<=600;i++){double t=T*i/600,x=f(t); if(x<m){m=x;b=t;}} double h=T/600; for(int k=0;k<60;k++){ for(double t:{b-h,b+h}) if(t>=0&&t<=T&&f(t)<m){m=f(t);b=t;} h/=1.6;} return fabs(m-1);}
int main(int c,char**v){ long NA=atol(v[1]); int NB=atoi(v[2]); std::mt19937_64 g(2027); auto U=[&](double a,double b){return std::uniform_real_distribution<double>(a,b)(g);};
  CDCylinder cyl=CDCylinder::mk(DAA_WC_D,DAA_WC_H); long hit=0,dis=0; double worst=0;
  for(long i=0;i<NA;i++){ double T=U(5,60),R=U(0,6000),a=U(0,2*M_PI); daa_state_t r={(float)(R*sin(a)),(float)(R*cos(a)),(float)U(-400,400),(float)U(-110,110),(float)U(-110,110),(float)(i%4?U(-15,15):0)};
    bool mine=daa_conflict(&r,DAA_WC_D,DAA_WC_H,(float)T); T=(float)T; Vect3 O(0,0,0),s(-(double)r.e,-(double)r.n,-(double)r.u),w(-(double)r.ve,-(double)r.vn,-(double)r.vu);
    bool ref=cyl.conflictDetection(s,w,O,O,0,T).conflict(); hit+=ref; if(mine!=ref){dis++; double e=edge(r,T,DAA_WC_D,DAA_WC_H); if(e>worst)worst=e; if(e>1e-4) printf("  far miss mine %d ref %d edge %g T %g s %g %g %g v %g %g %g\n",mine,ref,e,T,r.e,r.n,r.u,r.ve,r.vn,r.vu);} }
  printf("A conflict: cases %ld, NASA says conflict %ld, disagreements %ld, farthest from the boundary %.2e of the volume\n",NA,hit,dis,worst);
  Daidalus d; d.clearAlerters(); CDCylinder cb=CDCylinder::mk(DAA_WC_D*DAA_BUF_D,DAA_WC_H*DAA_BUF_H); d.addAlerter(Alerter::SingleBands(cb,DAA_HORIZON,DAA_HORIZON)); d.setLookaheadTime(DAA_HORIZON); d.setTurnRate(10,"deg/s"); d.setHorizontalDirectionStep(1,"deg"); d.setRecoveryHorizontalDirectionBands(false); d.setCollisionAvoidanceBands(false);
  d.setMinHorizontalSpeed(5,"m/s"); d.setMaxHorizontalSpeed(200,"m/s");
  long n=0,unsafe=0,agree=0,optim=0,cons=0,optfar=0; double wo=0,wc=0;
  for(int i=0;i<NB;i++){ double R=U(800,3200),a=U(0,2*M_PI),sp=U(20,85),h=U(0,2*M_PI),z=U(-150,150),vz=i%3?0:U(-4,4); int od=(int)U(0,36); picture_t p; p.wind_e=0; p.wind_n=0; p.dir=od; p.speed=25.72F; p.alt=100; p.n=1; p.t[0]={(float)(R*sin(a)),(float)(R*cos(a)),(float)(100+z),(float)(sp*sin(h)),(float)(sp*cos(h)),(float)vz};
    d.setOwnshipState("own",Position::makeXYZ(0,"m",0,"m",100,"m"),Velocity::makeTrkGsVs(od*10.,"deg",25.72,"m/s",0,"m/s"),0); d.addTrafficState("ac",Position::makeXYZ(p.t[0].e,"m",p.t[0].n,"m",p.t[0].u,"m"),Velocity::makeVxyz(p.t[0].ve,p.t[0].vn,"m/s",p.t[0].vu,"m/s"));
    for(int k=0;k<36;k++){ if(std::abs(daa_dir_diff(od,k))==18) continue; double s=sqrt((double)score_candidate(&p,k,100,DAA_HORIZON,STRAIGHT)); bool mu=s<1, nu=d.regionOfHorizontalDirection(k*10.+1e-6,"deg")!=BandsRegion::NONE; n++; unsafe+=nu; if(mu==nu) agree++; else if(nu){optim++; if(s-1>wo)wo=s-1; if(s>1.05)optfar++;} else { cons++; if(1-s>wc)wc=1-s; } } }
  printf("B headings: compared %ld, NASA unsafe %ld, agree %ld (%.2f %%), we call safe but NASA unsafe %ld (of these %ld by more than 5 %%, largest %.3f), we call unsafe but NASA safe %ld (largest %.3f)\n",n,unsafe,agree,100.*agree/n,optim,optfar,wo,cons,wc); return 0; }
