/* Closed-loop encounter simulation around the flight code in src/daa.c.
 * sim FILE MODE [key=value ...]   MODE: none | adsb | sensor
 *
 * Assumed errors (one standard deviation) and options:
 *   adsb    position 38 m, speed 4 m/s, height 12 m, correlated over 60 s; 90 % reception per second, 1 s old
 *   sensor  ang, ele (bearing and elevation, deg), rng_err (share of range), rng_abs (m), pdet per second inside `range`,
 *           falling linearly over the outer `soft` share of the range; range varies between encounters by rsd (m)
 *           ghost: false tracks per minute, each a random aircraft-like track inside the range lasting 5 to 10 s
 *   wind    mean wind from a random direction, with gusts; the drone's own estimate of it is off by 1 m/s on each axis
 *   delay   seconds from decision to the start of the manoeuvre
 *   hb      traffic height reads high by this many metres
 *   die     the sensor goes silent this many seconds after the first advisory (-1: never)
 *   equip   share of aircraft seen by ADS-B; the others only by the sensor (mode sensor)
 *   lost    every track is dropped this many seconds after the first advisory, while the sensor says it works
 *   bad     the drone's own data are unusable for this many seconds, from 5 s after the first advisory
 *   mute    1: another sensor goes silent at the first advisory, while these tracks go on
 *   slow    share of the variance of the bearing, elevation and range errors that changes slowly (60 s)
 *   sdx     the accuracy the tracker claims for its climb rate, as a multiple of the true one
 *   miss    share of aircraft the sensor never picks up
 *   two=1   a second aircraft, taken from the next encounter in the file; the weight is the product of both weights
 *   wing    a second aircraft flies this far (m) to the right of the first and 100 m behind; with `lost` only the first is lost
 *   polite  the other pilot turns right by 30 degrees when the drone is ahead and closer than this (m)
 *   renew   with `lost`: the tracker gives the aircraft a new number this many seconds before it is lost
 *   steal   with `wing` and `lost`: the second aircraft gets the number of the lost one
 *   both    every aircraft is tracked twice, by ADS-B and by the sensor, under two numbers; drop: the sensor loses it this many seconds after the first advisory
 *   floor   lowest allowed height, m; the highest is 122 m, the mission flies at 100 m, the ground is flat
 *   policy  0: the flight code; others: sim/baseline.cpp
 * Writes one record of NOUT floats per encounter to stdout. */
#include "daa.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define SUB 5
#define NOUT 24
extern void baseline_reset(void); extern void baseline_step(int policy, const daa_input_t *in, daa_output_t *o);
typedef struct { unsigned long long s; } rng_t;
static double u01(rng_t *r){ r->s += 0x9E3779B97F4A7C15ULL; unsigned long long z=r->s; z=(z^(z>>30))*0xBF58476D1CE4E5B9ULL; z=(z^(z>>27))*0x94D049BB133111EBULL; return (double)((z^(z>>31))>>11)*0x1.0p-53; }
static double g01(rng_t *r){ double a=u01(r)+1e-300; return sqrt(-2*log(a))*cos(6.283185307179586*u01(r)); }
#define DEG 57.29577951308232
#define D10 0.17453292519943295
typedef struct { double bx,by,bvx,bvy,bh,X[6],mt[6],last,sz; int nd,coop,blind; double sl[3]; unsigned id; } trk_t;
/* fixed-memory straight-line fit (alpha-beta); heights use a longer memory */
static void fit(double *x, double *v, double z, int n, double kmax){ double k=n>kmax?kmax:n, al=2*(2*k-1)/(k*(k+1)), be=n==1?0:6/(k*(k+1)); double res=z-*x; if(n==1){ *x=z; res=0; } *x+=al*res; *v+=be*res; }
int main(int c, char **v){
  double range=2000, delay=1, pdet=0.9, ang=1.5, ele=1.5, rng_err=0.03, rng_abs=0, soft=0, rsd=0, ghost=0, fov=360, sig_p=38, sig_v=4, sig_h=12, maxr=15000, vs=DAA_VS, wind=0, two=0, kmax=9, kz=25, mature=4, policy=0, hb=0, die=-1, equip=0, miss=0, lost=-1, bad=0, mute=0, slow=0, sdx=1, turn=10, wing=0, polite=0, floor=18.3, both=0, drop=-1, renew=0, steal=0, trace=-1;
  for(int i=3;i<c;i++){ char*e=strchr(v[i],'='); if(!e) return 2; double x=atof(e+1); *e=0; int ok=0;
#define K(n) if(!strcmp(v[i],#n)) { n=x; ok=1; }
    K(range)K(delay)K(pdet)K(ang)K(ele)K(rng_err)K(rng_abs)K(soft)K(rsd)K(ghost)K(fov)K(sig_p)K(sig_v)K(sig_h)K(maxr)K(vs)K(wind)K(two)K(kmax)K(kz)K(mature)K(policy)K(hb)K(die)K(equip)K(miss)K(lost)K(bad)K(mute)K(slow)K(sdx)K(turn)K(wing)K(polite)K(floor)K(both)K(drop)K(renew)K(steal)K(trace) if(!ok) return 3; }
  int mode = !strcmp(v[2],"none")?0:!strcmp(v[2],"adsb")?2:3, NI=two>0||wing>0||both>0?2:1; double wmax=turn/DEG;
  FILE*f=fopen(v[1],"rb"); int h[2]; if(!f||fread(h,4,2,f)!=2) return 1; int N=h[0],T=h[1];
  float*w=malloc(4UL*N),*ty=malloc(4UL*N),*P=malloc(24UL*T),*Q=malloc(24UL*T),*F0=malloc(24UL*T),*Qw=malloc(24UL*T),*S=0; if(fread(w,4,N,f)+fread(ty,4,N,f)!=2UL*N) return 1;
  if(fread(P,24,T,f)!=(size_t)T) return 1; memcpy(F0,P,24UL*T);
  for(int q=0;q<N;q++){ int q2=(q+1)%N; if(q<N-1){ if(fread(Q,24,T,f)!=(size_t)T) return 1; } else memcpy(Q,F0,24UL*T);
    if(wing>0) for(int t=0;t<T;t++){ float*a=P+6*t,*b=Qw+6*t; double s=hypot(a[3],a[4])+1e-6; memcpy(b,a,24); b[0]+=(float)(( a[4]*wing-a[3]*100)/s); b[1]+=(float)((-a[3]*wing-a[4]*100)/s); }
    rng_t r={1234567ULL*(unsigned)(q+1)+99}, rw={7654321ULL*(unsigned)(q+1)+5}, rg={555ULL*(unsigned)(q+1)+7};
    double wa=6.283185307179586*u01(&rw), wx=wind*sin(wa), wy=wind*cos(wa), gx=0,gy=0, ex=wind>0?g01(&rw):0, ey=wind>0?g01(&rw):0;
    S=wing>0?Qw:both>0?P:Q; int turned=0; double low=0; double x=0,y=0,z=100,psi=0,om=0,vz=0,V=25.72; int cmd_on=0; double cpsi=0,calt=100; double myr=range+rsd*g01(&rg); if(myr<200) myr=200;
    struct{int on;double psi,alt;} pipe[64]; memset(pipe,0,sizeof pipe);
    daa_ctx_t ctx; daa_init(&ctx); baseline_reset(); float mscore=100; int side1=0,head=0; int active=0,changes=0,rec=0,ld=-1,side=0,flips=0,jumps=0,hf=0,dead=0,starts=0,was=0; float la=-1; double first=-1,devd=0;
    trk_t K2[2]; memset(K2,0,sizeof K2); unsigned nid=1; for(int k=0;k<NI;k++){ trk_t*t=K2+k; t->bx=g01(&r)*sig_p;t->by=g01(&r)*sig_p;t->bvx=g01(&r)*sig_v;t->bvy=g01(&r)*sig_v;t->bh=g01(&r)*sig_h+hb; t->last=-99; t->coop=mode==2||u01(&rg)<equip; if(both>0) t->coop=k; t->id=nid++; t->blind=!t->coop&&u01(&rg)<miss; }
    double gX[6]={0}; int glife=0; unsigned gid=0;
    float lowc=0,nmac=0; double mins=1e9,devmax=0,minh=1e9,sx=wx*150,sy=wy*150;   /* keep the planned crossing at second 150 */
    double nx=0,ny=0;
    for(int t=0;t<T-1;t++){ daa_input_t in; memset(&in,0,sizeof in); gx+=(-gx)/10+0.45*wind/6*g01(&rw); gy+=(-gy)/10+0.45*wind/6*g01(&rw); double Wx=wx+gx,Wy=wy+gy;
      if(polite>0&&!turned&&NI==1){ float*p=P+6*t; double dx=x-p[0]-sx,dy=y-p[1]-sy,b=atan2(dx,dy)-atan2(p[3],p[4]); if(hypot(dx,dy)<polite&&cos(b)>.5){ turned=1; double X=p[0],Y=p[1]; for(int u=t+1;u<T;u++){ double th=fmin(3*(u-t),30)/DEG; float*k=P+6*u; double a=k[3]*cos(th)+k[4]*sin(th),e=-k[3]*sin(th)+k[4]*cos(th); X+=a; Y+=e; k[0]=(float)X;k[1]=(float)Y;k[3]=(float)a;k[4]=(float)e; } } }
      if(mode>0){ if(die>=0&&first>=0&&t-first>=die) dead=1; if(wing<=0&&lost>=0&&first>=0&&t-first>=lost) dead=2;
        for(int k=0;k<NI;k++){ trk_t*o=K2+k; float*p=(k?S:P)+6*t; int have=0; double age=0,sd=0; double dx=p[0]+sx-x,dy=p[1]+sy-y,dz=p[2]-z,R=sqrt(dx*dx+dy*dy+dz*dz);
          if(o->coop){ double a=exp(-1/60.),b=sqrt(1-a*a); o->bx=a*o->bx+b*g01(&r)*sig_p; o->by=a*o->by+b*g01(&r)*sig_p; o->bvx=a*o->bvx+b*g01(&r)*sig_v; o->bvy=a*o->bvy+b*g01(&r)*sig_v;
            if(!dead&&R<maxr&&t>0&&u01(&r)<pdet){ float*u=p-6; o->mt[0]=u[0]+sx+o->bx;o->mt[1]=u[1]+sy+o->by;o->mt[2]=u[2]+o->bh;o->mt[3]=u[3]+o->bvx;o->mt[4]=u[4]+o->bvy;o->mt[5]=u[5]+0.5*g01(&r); o->last=t-1; } age=t-o->last; have=!dead&&o->last>=0&&age<=5; sd=0.5; }
          else { if(slow>0){ double a6=exp(-1/60.),b6=sqrt((1-a6*a6)*slow); for(int i=0;i<3;i++) o->sl[i]=t==0?sqrt(slow)*g01(&rg):a6*o->sl[i]+b6*g01(&rg); } double az=atan2(dx,dy)-psi; az=atan2(sin(az),cos(az));
            if(o->nd>0) for(int i=0;i<3;i++) o->X[i]+=o->X[i+3];
            double pd=pdet; if(soft>0&&R>myr*(1-soft)) pd*=(myr-R)/(myr*soft);
            if(!dead&&!o->blind&&R<myr&&fabs(az)*DEG<=fov/2&&u01(&r)<pd){ double gh=sqrt(dx*dx+dy*dy),fa=sqrt(1-slow),e1=fa*g01(&r)+o->sl[0],e2=fa*g01(&r)+o->sl[1],e3=fa*g01(&r)+o->sl[2],a=atan2(dx,dy)+e1*ang/DEG,el=atan2(dz,gh)+e2*ele/DEG,rr=R*(1+rng_err*e3); rr+=rng_abs*g01(&r);
              double z3[3]={x+rr*cos(el)*sin(a),y+rr*cos(el)*cos(a),z+rr*sin(el)+hb}; o->nd++; for(int i=0;i<3;i++) fit(&o->X[i],&o->X[i+3],z3[i],o->nd,i==2?kz:kmax); o->sz=R*ele/DEG; o->last=t; }
            else if(o->nd>0&&t-o->last>5){ o->nd=0; memset(o->X,0,sizeof o->X); o->id=nid++; }
            have=!dead&&o->nd>=mature; { double k=o->nd>kz?kz:o->nd; sd=k>1?sdx*o->sz*sqrt(12/(k*(k*k-1))):99; } if(sd>99) sd=99; for(int i=0;i<6;i++) o->mt[i]=o->X[i]; if(fabs(o->mt[5])>99) o->mt[5]=o->mt[5]>0?99:-99; }
          if(wing>0&&k==0&&lost>=0&&first>=0&&t-first>=lost) have=0;
          if(renew>0&&lost>=0&&first>=0&&t-first==lost-renew) o->id=nid++;
          if(both>0&&k==0&&drop>=0&&first>=0&&t-first>=drop) have=0;
          if(have){ daa_track_t*d=&in.traffic[in.n_traffic++]; d->id=steal>0&&wing>0&&k==1&&lost>=0&&first>=0&&t-first>=lost?K2[0].id:o->id; d->vu_sd=(float)sd; d->s=(daa_state_t){(float)o->mt[0],(float)o->mt[1],(float)o->mt[2],(float)o->mt[3],(float)o->mt[4],(float)o->mt[5]}; d->age=(float)age; } }
        if(ghost>0&&!dead){ if(glife>0){ glife--; for(int i=0;i<3;i++) gX[i]+=gX[i+3]; } else if(u01(&rg)<ghost/60){ double a=6.283185*u01(&rg),d=myr*sqrt(u01(&rg)),b=6.283185*u01(&rg),s=20+40*u01(&rg); gX[0]=x+d*sin(a);gX[1]=y+d*cos(a);gX[2]=20+180*u01(&rg);gX[3]=s*sin(b);gX[4]=s*cos(b);gX[5]=0; glife=5+(int)(6*u01(&rg)); gid=100000+nid++; }
          if(glife>0){ daa_track_t*d=&in.traffic[in.n_traffic++]; d->id=gid; d->vu_sd=1; d->s=(daa_state_t){(float)gX[0],(float)gX[1],(float)gX[2],(float)gX[3],(float)gX[4],0}; } }
        in.surv_age=dead==1||(mute>0&&first>=0)?9:0;
        in.own=(daa_state_t){(float)x,(float)y,(float)z,(float)(V*sin(psi)+Wx),(float)(V*cos(psi)+Wy),(float)vz}; in.wind_e=(float)(Wx+ex); in.wind_n=(float)(Wy+ey);
        in.mission_ve=0; in.mission_vn=(float)V; in.mission_alt=100; in.alt_min=(float)floor; in.alt_max=121.9F;
        int nav=bad>0&&first>=0&&t-first>=5&&t-first<5+bad; if(nav) in.own.e=NAN; daa_output_t o; daa_step(&ctx,&in,&o); if(o.status==DAA_FAIL&&!nav) return 9; if(policy>0){ in.n_traffic=ctx.n_mem; for(unsigned i=0;i<ctx.n_mem;i++){ in.traffic[i].id=ctx.mem[i].id; in.traffic[i].s=ctx.mem[i].s; in.traffic[i].age=0; } baseline_step((int)policy,&in,&o); }
        if(o.active&&o.alt<=floor+.1) low=1; if(o.active){ int now=((int)lround(psi/D10)%36+36)%36, dd=daa_dir_diff(now,o.dir), sd2=dd>1?1:dd<-1?-1:0; if(first<0){ first=t; int d1=daa_dir_diff(0,o.dir); side1=d1>0?1:d1<0?-1:0; float*p1=P+6*t; double br=atan2(p1[0]+sx-x,p1[1]+sy-y)*DEG, cr=atan2(p1[3],p1[4])*DEG; head=fabs(br)<25&&fabs(cr)>150; } if(o.score<mscore&&!nav) mscore=o.score; if(!was) starts++; active++; rec+=o.recovery; if(o.dir!=ld||o.alt!=la) changes++; if(ld>=0){ int j=daa_dir_diff(ld,o.dir); if(abs(j)>=9) jumps++; if((la<30&&o.alt>110)||(la>110&&o.alt<30)) hf++; } if(sd2&&side&&sd2!=side) flips++; if(sd2) side=sd2; ld=o.dir; la=o.alt; } else {ld=-1;la=-1;side=0;} was=o.active;
        if(trace==q) fprintf(stderr,"%d own %.0f %.0f %.0f hdg %.0f | true %.0f %.0f %.0f v %.0f %.0f %.1f | trk %d vu %.1f sd %.1f | st %d act %d rec %d dir %d alt %.0f sc %.2f dist %.0f\n",t,x,y,z,psi*DEG,P[6*t]+sx,P[6*t+1]+sy,P[6*t+2],P[6*t+3],P[6*t+4],P[6*t+5],in.n_traffic,in.traffic[0].s.vu,in.traffic[0].vu_sd,o.status,o.active,o.recovery,o.dir*10,o.alt,o.score,hypot(P[6*t]+sx-x,P[6*t+1]+sy-y));
        pipe[t%64].on=o.active; pipe[t%64].psi=o.dir*D10; pipe[t%64].alt=o.alt; }
      int d=(int)delay; if(t>=d){ cmd_on=pipe[(t-d)%64].on; cpsi=pipe[(t-d)%64].psi; calt=pipe[(t-d)%64].alt; }
      for(int s=0;s<SUB;s++){ double dt=1./SUB, tp=cmd_on?cpsi:0, ta=cmd_on?calt:100; double e=atan2(sin(tp-psi),cos(tp-psi));
        double wc=e*0.8; wc=wc>wmax?wmax:wc<-wmax?-wmax:wc; om+=(wc-om)*dt/0.8; psi+=om*dt;
        double vc=(ta-z)*0.5; vc=vc>vs?vs:vc<-vs?-vs:vc; vz+=(vc-vz)*dt/0.8; z+=vz*dt; x+=(V*sin(psi)+Wx)*dt; y+=(V*cos(psi)+Wy)*dt; nx+=Wx*dt; ny+=(V+Wy)*dt;
        double a=(s+1.)/SUB; for(int k=0;k<NI;k++){ float*p=(k?S:P)+6*t,*pn=p+6; double ix=p[0]+(pn[0]-p[0])*a+sx,iy=p[1]+(pn[1]-p[1])*a+sy,iz=p[2]+(pn[2]-p[2])*a; double hh=hypot(ix-x,iy-y),vv=fabs(iz-z);
          if(hh<609.6&&vv<76.2) lowc=1; if(hh<152.4&&vv<30.48) nmac=1; double sm=fmax(hh/152.4,vv/30.48); if(sm<mins) mins=sm; if(hh<minh) minh=hh; } if(fabs(x-nx)>devmax) devmax=fabs(x-nx); }
      if(fabs(x-nx)>50) devd++; }
    float out[NOUT]={w[q]*(two>0?w[q2]:1),ty[q],lowc,nmac,(float)mins,(float)active,(float)changes,(float)rec,(float)first,(float)devmax,(float)minh,NI>1?ty[q2]:-1,(float)flips,(float)jumps,(float)hf,(float)starts,(float)devd,(float)side1,(float)head,mscore,(float)low,0,0,0}; fwrite(out,4,NOUT,stdout);
    float*tmp=P;P=Q;Q=tmp; }
  return 0; }
