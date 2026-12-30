/* The browser build: the flight code itself (src/daa.c, included unchanged)
 * and the same sensor and drone model as sim/sim.c, advanced 0.2 s at a time.
 * web/check.mjs compares it with sim/sim.c on the same encounter. */
#include "daa.c"
extern double sin(double), cos(double), atan2(double, double), log(double), exp(double);
#define sqrt __builtin_sqrt
#define fabs __builtin_fabs
#define EX(n) __attribute__((export_name(n)))
#define DEG 57.29577951308232
#define D10 0.17453292519943295
typedef struct { unsigned long long s; } rng_t;
static double u01(rng_t *r){ r->s += 0x9E3779B97F4A7C15ULL; unsigned long long z=r->s; z=(z^(z>>30))*0xBF58476D1CE4E5B9ULL; z=(z^(z>>27))*0x94D049BB133111EBULL; return (double)((z^(z>>31))>>11)*0x1.0p-53; }
static double g01(rng_t *r){ double a=u01(r)+1e-300; return sqrt(-2*log(a))*cos(6.283185307179586*u01(r)); }
typedef struct { double bx,by,bvx,bvy,bh,X[6],mt[6],last,sz; int nd,have; unsigned id; } trk_t;
static float TR[2][200][6]; static float OUT[128];
static struct { rng_t r,rw; double wx,wy,gx,gy,ex,ey,x,y,z,psi,om,vz,sx,sy,Wx,Wy,range,delay,cpsi,calt,mins,minh; int mode,ni,t,s,cmd,manual,lowc,nmac,changes,active,ld; float la; trk_t K[2]; daa_ctx_t ctx; daa_output_t o; struct{int on;double psi,alt;} pipe[64]; double mturn,mclimb; daa_input_t in; unsigned nid; int die,first,dead; float fan[36],alts[3]; } S;
EX("tracks") float *w_tracks(void){ return &TR[0][0][0]; }
EX("out") float *w_out(void){ return OUT; }
EX("manual") void w_manual(int on,double turn,double climb){ S.manual=on; S.mturn=turn; S.mclimb=climb; }
EX("die") void w_die(int s){ S.die=s; }   /* the sensor goes silent s seconds after the first command */
EX("setup") void w_setup(int mode,int ni,double range,double delay,double wind){
  __builtin_memset(&S,0,sizeof S); S.die=-1; S.first=-1; S.r.s=1234567ULL+99; S.rw.s=7654321ULL+5; S.mode=mode; S.ni=ni; S.range=range; S.delay=delay;
  double wa=6.283185307179586*u01(&S.rw); S.wx=wind*sin(wa); S.wy=wind*cos(wa); S.ex=wind>0?g01(&S.rw):0; S.ey=wind>0?g01(&S.rw):0;
  S.z=100; S.calt=100; S.mins=1e9; S.minh=1e9; S.ld=-1; S.la=-1; S.sx=(float)(S.wx*150); S.sy=(float)(S.wy*150); daa_init(&S.ctx);
  for(int k=0;k<ni;k++){ trk_t*t=S.K+k; t->bx=g01(&S.r)*38;t->by=g01(&S.r)*38;t->bvx=g01(&S.r)*4;t->bvy=g01(&S.r)*4;t->bh=g01(&S.r)*12; t->last=-99; t->id=++S.nid; } }
static void sense(void){ int t=S.t; double w=0; (void)w; __builtin_memset(&S.in,0,sizeof S.in); if(S.die>=0&&S.first>=0&&t-S.first>=S.die) S.dead=1;
  for(int k=0;k<S.ni;k++){ trk_t*o=S.K+k; float*p=TR[k][t]; int have=0; double age=0,sd=0; double dx=p[0]+S.sx-S.x,dy=p[1]+S.sy-S.y,dz=p[2]-S.z,R=sqrt(dx*dx+dy*dy+dz*dz);
    if(S.mode==2){ double a=exp(-1/60.),b=sqrt(1-a*a); o->bx=a*o->bx+b*g01(&S.r)*38; o->by=a*o->by+b*g01(&S.r)*38; o->bvx=a*o->bvx+b*g01(&S.r)*4; o->bvy=a*o->bvy+b*g01(&S.r)*4;
      if(!S.dead&&R<15000&&t>0&&u01(&S.r)<0.9){ float*u=p-6; o->mt[0]=u[0]+S.sx+o->bx;o->mt[1]=u[1]+S.sy+o->by;o->mt[2]=u[2]+o->bh;o->mt[3]=u[3]+o->bvx;o->mt[4]=u[4]+o->bvy;o->mt[5]=u[5]+0.5*g01(&S.r); o->last=t-1; } age=t-o->last; have=!S.dead&&o->last>=0&&age<=5; sd=0.5; }
    else { if(o->nd>0) for(int i=0;i<3;i++) o->X[i]+=o->X[i+3];
      if(!S.dead&&R<S.range&&u01(&S.r)<0.9){ double gh=sqrt(dx*dx+dy*dy),a=atan2(dx,dy)+g01(&S.r)*1.5/DEG,el=atan2(dz,gh)+g01(&S.r)*1.5/DEG,rr=R*(1+0.03*g01(&S.r)); (void)g01(&S.r);
        double z3[3]={S.x+rr*cos(el)*sin(a),S.y+rr*cos(el)*cos(a),S.z+rr*sin(el)}; o->nd++; o->sz=R*1.5/DEG;
        for(int i=0;i<3;i++){ double km=i==2?25:9,kk=o->nd>km?km:o->nd,al=2*(2*kk-1)/(kk*(kk+1)),be=o->nd==1?0:6/(kk*(kk+1)); double res=z3[i]-o->X[i]; if(o->nd==1){ res=0; o->X[i]=z3[i]; } o->X[i]+=al*res; o->X[i+3]+=be*res; } o->last=t; }
      else if(o->nd>0&&t-o->last>5){ o->nd=0; __builtin_memset(o->X,0,sizeof o->X); o->id=++S.nid; }
      have=!S.dead&&o->nd>=4; { double k2=o->nd>25?25:o->nd; sd=k2>1?o->sz*sqrt(12/(k2*(k2*k2-1))):99; } if(sd>99) sd=99; for(int i=0;i<6;i++) o->mt[i]=o->X[i]; if(fabs(o->mt[5])>99) o->mt[5]=o->mt[5]>0?99:-99; }
    o->have=have; if(have){ daa_track_t*d=&S.in.traffic[S.in.n_traffic++]; d->s=(daa_state_t){(float)o->mt[0],(float)o->mt[1],(float)o->mt[2],(float)o->mt[3],(float)o->mt[4],(float)o->mt[5]}; d->id=o->id; d->vu_sd=(float)sd; d->age=(float)age; } }
  S.in.own=(daa_state_t){(float)S.x,(float)S.y,(float)S.z,(float)(25.72*sin(S.psi)+S.Wx),(float)(25.72*cos(S.psi)+S.Wy),(float)S.vz}; S.in.wind_e=(float)(S.Wx+S.ex); S.in.wind_n=(float)(S.Wy+S.ey);
  S.in.mission_ve=0; S.in.mission_vn=25.72F; S.in.mission_alt=100; S.in.alt_min=18.3F; S.in.alt_max=121.9F;
  S.in.surv_age=S.dead?9:0; daa_step(&S.ctx,&S.in,&S.o); if(S.o.active&&S.first<0) S.first=t;
  { picture_t p; float sp; p.wind_e=S.in.wind_e; p.wind_n=S.in.wind_n; p.dir=daa_nearest_dir(S.in.own.ve-S.in.wind_e,S.in.own.vn-S.in.wind_n,&p.speed); (void)daa_nearest_dir(0,1,&sp); p.alt=S.in.own.u; p.alts[0]=100; p.alts[1]=18.3F; p.alts[2]=121.9F; p.n=S.ctx.n_mem;   /* the aircraft as the flight code holds them now */
    for(uint32_t i=0;i<p.n;i++){ p.t[i]=S.ctx.mem[i].s; p.t[i].e-=S.in.own.e; p.t[i].n-=S.in.own.n; }
    float al=S.o.active?S.o.alt:100; for(int i=0;i<36;i++) S.fan[i]=score_candidate(&p,i,al,DAA_HORIZON,MAY_TURN); for(int j=0;j<3;j++) S.alts[j]=score_candidate(&p,S.o.active?S.o.dir:0,p.alts[j],DAA_HORIZON,MAY_TURN); }
  if(S.o.active){ S.active++; if(S.o.dir!=S.ld||S.o.alt!=S.la) S.changes++; S.ld=S.o.dir; S.la=S.o.alt; } else { S.ld=-1; S.la=-1; }
  S.pipe[t%64].on=S.o.active; S.pipe[t%64].psi=S.o.dir*D10; S.pipe[t%64].alt=S.o.alt; }
EX("step") int w_step(void){ if(S.t>=199) return 0;
  if(S.s==0){ S.gx+=(-S.gx)/10+0.45*sqrt(S.wx*S.wx+S.wy*S.wy)/6*g01(&S.rw); S.gy+=(-S.gy)/10+0.45*sqrt(S.wx*S.wx+S.wy*S.wy)/6*g01(&S.rw); S.Wx=S.wx+S.gx; S.Wy=S.wy+S.gy; if(S.mode>0) sense(); int d=(int)S.delay; if(S.t>=d){ int i=(S.t-d)%64; S.cmd=S.pipe[i].on; S.cpsi=S.pipe[i].psi; S.calt=S.pipe[i].alt; } }
  double dt=1./5, V=25.72, wc, vc;
  if(S.manual){ wc=S.mturn*D10; vc=S.mclimb*DAA_VS; if((S.z>121.9&&vc>0)||(S.z<18.3&&vc<0)) vc=0; }
  else { double tp=S.cmd?S.cpsi:0, ta=S.cmd?S.calt:100, e=atan2(sin(tp-S.psi),cos(tp-S.psi)); wc=e*0.8; vc=(ta-S.z)*0.5; }
  wc=wc>D10?D10:wc<-D10?-D10:wc; S.om+=(wc-S.om)*dt/0.8; S.psi+=S.om*dt; vc=vc>DAA_VS?DAA_VS:vc<-DAA_VS?-DAA_VS:vc; S.vz+=(vc-S.vz)*dt/0.8; S.z+=S.vz*dt; S.x+=(V*sin(S.psi)+S.Wx)*dt; S.y+=(V*cos(S.psi)+S.Wy)*dt;
  double a=(S.s+1.)/5; float*O=OUT; O[0]=(float)S.x;O[1]=(float)S.y;O[2]=(float)S.z;O[3]=(float)S.psi;O[4]=(float)S.om;O[5]=(float)S.vz;O[6]=(float)(S.t+a);
  double nh=1e9,nv=0; for(int k=0;k<S.ni;k++){ float*p=TR[k][S.t],*q=p+6; double ix=p[0]+(q[0]-p[0])*a+S.sx,iy=p[1]+(q[1]-p[1])*a+S.sy,iz=p[2]+(q[2]-p[2])*a; double hh=sqrt((ix-S.x)*(ix-S.x)+(iy-S.y)*(iy-S.y)),vv=fabs(iz-S.z);
    if(hh<609.6&&vv<76.2) S.lowc=1; if(hh<152.4&&vv<30.48) S.nmac=1; double sm=hh/152.4>vv/30.48?hh/152.4:vv/30.48; if(sm<S.mins) S.mins=sm; if(hh<S.minh) S.minh=hh; if(hh<nh){nh=hh;nv=iz-S.z;} float*I=O+20+12*k; I[0]=(float)ix;I[1]=(float)iy;I[2]=(float)iz;I[3]=p[3]+(q[3]-p[3])*(float)a;I[4]=p[4]+(q[4]-p[4])*(float)a;I[5]=p[5]; I[6]=(float)S.K[k].have; for(int i=0;i<3;i++) I[7+i]=(float)S.K[k].mt[i]; }
  O[7]=(float)S.lowc;O[8]=(float)S.nmac;O[9]=(float)S.mins;O[10]=(float)S.minh;O[11]=(float)nh;O[12]=(float)nv;O[13]=(float)S.o.active;O[14]=(float)S.o.recovery;O[15]=(float)S.o.dir;O[16]=S.o.alt;O[17]=S.o.score;O[18]=(float)S.changes;O[19]=(float)S.cmd;
  O[44]=(float)S.o.alert[0];O[45]=(float)S.o.status;O[46]=(float)S.Wx;O[47]=(float)S.Wy;O[48]=(float)S.active;O[49]=(float)S.dead; for(int i=0;i<36;i++) O[50+i]=S.fan[i]; for(int j=0;j<3;j++) O[90+j]=S.alts[j];
  if(++S.s==5){ S.s=0; S.t++; } return S.t<199; }
void *memset(void*d,int c,unsigned long n){ unsigned char*p=d; while(n--) *p++=(unsigned char)c; return d; }
void *memcpy(void*d,const void*s,unsigned long n){ unsigned char*p=d; const unsigned char*q=s; while(n--) *p++=*q++; return d; }
