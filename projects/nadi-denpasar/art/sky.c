// Cumulus round the horizon, on a drum-shaped grid (azimuth, height, distance). Light is summed along each grid direction,
// giving six pictures: lit from the right, left, above, behind, in front, plus open sky. The page mixes them for any sun.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
#define NA 3072
#define NH 320
#define NR 88
#define W 4096
#define H 1024
static float *D; static float R0=1.f,R1=3.4f,HT=2.2f; 
static uint32_t sd=9; static float rnd(){sd=sd*1664525u+1013904223u;return (sd>>8)/16777216.f;}
static float hs(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffffff)/16777216.f;}
static float vn(float x,float y,float z){int i=floorf(x),j=floorf(y),k=floorf(z);float f=x-i,g=y-j,h=z-k;f=f*f*(3-2*f);g=g*g*(3-2*g);h=h*h*(3-2*h);float r=0;for(int a=0;a<8;a++)r+=hs(i+(a&1),j+((a>>1)&1),k+(a>>2))*((a&1)?f:1-f)*((a&2)?g:1-g)*((a&4)?h:1-h);return r;}
static float worl(float x,float y,float z){int i=floorf(x),j=floorf(y),k=floorf(z);float m=9;for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int c=-1;c<2;c++){int p=i+a,q=j+b,r=k+c;float dx=p+hs(p,q,r)-x,dy=q+hs(q+7,r,p)-y,dz=r+hs(r+3,p,q+5)-z,d=dx*dx+dy*dy+dz*dz;if(d<m)m=d;}return sqrtf(m);}
#define I(a,h,r) (((size_t)(r)*NH+(h))*NA+(a))
static void ball(float az,float y,float r,float R){ // union of soft balls: keep the greatest depth inside
  float ra=R/r; int a0=floorf((az-ra)/(2*M_PI)*NA),a1=ceilf((az+ra)/(2*M_PI)*NA),h0=fmaxf(0,(y-R)/HT*NH),h1=fminf(NH-1,(y+R)/HT*NH),r0=fmaxf(0,(r-R-R0)/(R1-R0)*NR),r1=fminf(NR-1,(r+R-R0)/(R1-R0)*NR);
  for(int k=r0;k<=r1;k++){float rr=R0+(k+.5f)/NR*(R1-R0);for(int h=h0;h<=h1;h++){float yy=(h+.5f)/NH*HT;for(int a=a0;a<=a1;a++){float da=(a+.5f)/NA*2*M_PI-az;float dx=da*r,d=sqrtf(dx*dx+(yy-y)*(yy-y)+(rr-r)*(rr-r));float v=(R-d)/R;v=v*R; int q=((a%NA)+NA)%NA;float*p=&D[I(q,h,k)];if(v>*p)*p=v;}}}}
static void tower(float az,float r,float base,float w,float ht,int n){
  for(int i=0;i<n;i++){float t=powf(rnd(),1.15f);float env=w*(1.f-.55f*powf(t,1.8f))*(.72f+.28f*sinf(t*9+az*5));float x=(rnd()*2-1);x=x*fabsf(x)*.5f+x*.5f;float z=(rnd()*2-1)*.55f;float R=(.10f+.13f*rnd())*w*(1.15f-.55f*t)*1.15f;float y=base+t*ht;if(y-R<base)y=base+R*.55f;ball(az+x*env/r,y,r+z*env,R);
    for(int j=0;j<3;j++){float a=rnd()*6.283f,b=rnd()*1.7f-.35f;float q=R*(.45f+.25f*rnd());ball(az+(x*env+cosf(a)*cosf(b)*R*.86f)/r,y+sinf(b)*R*.86f,r+z*env+sinf(a)*cosf(b)*R*.86f,q);}}}
int main(){ size_t N=(size_t)NA*NH*NR; D=malloc(N*4); for(size_t i=0;i<N;i++)D[i]=-1;
  // great towers, spaced out so that sky shows between them
  // banks: each is many heaps side by side under one swelling outline
  float az=.1f; int k=0; while(az<6.1f){int big=(k%2==0); float span=big?(.75f+.35f*rnd()):(.35f+.3f*rnd()), r=big?1.9f+rnd()*.7f:1.4f+rnd()*1.4f, top=big?(.34f+.16f*rnd()):(.10f+.10f*rnd()), lean=(rnd()-.5f)*.7f; int n=big?15:8;
    for(int i=0;i<n;i++){float u=(i+.5f+(rnd()-.5f)*.8f)/n*2-1, env=powf(fmaxf(0,1-powf(fabsf(u-lean*.5f)/(1+fabsf(lean)*.5f),1.7f)),.8f)*(.55f+.6f*rnd()); float h=fmaxf(.05f,top*env)*r, w=(.085f+.06f*rnd())*r*(big?1.35f:.95f); tower(az+span*.5f*(1+u),r+(rnd()-.5f)*.55f,.075f*r,w*1.25f,h,big?70:36);}
    az+=span*(big?.92f:1.05f)+.02f+.22f*rnd();k++;}
  for(int i=0;i<30;i++){float r=1.2f+rnd()*2.f,c=rnd()*6.283f;for(int j=0;j<4;j++)tower(c+j*.05f*(1+rnd()),r,(.06f+.03f*rnd())*r,(.03f+.05f*rnd())*r,(.015f+.03f*rnd())*r,16);}
  for(int i=0;i<5;i++){float r=1.2f+rnd()*.6f,c=rnd()*6.283f,y=(.38f+.30f*rnd())*r;for(int j=0;j<9;j++)tower(c+(j-4)*.035f+(rnd()-.5f)*.03f,r+(rnd()-.5f)*.2f,y+(rnd()-.5f)*.02f*r,(.03f+.035f*rnd())*r,(.01f+.03f*rnd()*(1-fabsf(j-4)/5.f))*r,12);}
  // carve the edges
  #pragma omp parallel for
  for(int r=0;r<NR;r++){float rr=R0+(r+.5f)/NR*(R1-R0);for(int h=0;h<NH;h++){float y=(h+.5f)/NH*HT;for(int a=0;a<NA;a++){float*p=&D[I(a,h,r)];if(*p<-.03f){*p=0;continue;}float t=(a+.5f)/NA*2*M_PI,x=cosf(t)*rr,z=sinf(t)*rr;
     float n=(1-worl(x*17,y*17,z*17))*.5f+(1-worl(x*36,y*36,z*36))*.28f+(1-worl(x*75,y*75,z*75))*.16f+vn(x*9,y*9,z*9)*.25f;float v=*p+(n-.62f)*.062f;*p=fmaxf(0,fminf(1,v*46.f));}}}
  fprintf(stderr,"density\n");
  // light: optical depth along each direction, softened as if scattered
  float *L[6]; for(int i=0;i<6;i++)L[i]=calloc(N,4); float dr=(R1-R0)/NR,dh=HT/NH; const float S=26.f;
  #define TR(t) (.74f*expf(-(t))+.26f*expf(-(t)*.18f))
  #pragma omp parallel for
  for(int r=0;r<NR;r++){float da=2*M_PI/NA*(R0+(r+.5f)/NR*(R1-R0));for(int h=0;h<NH;h++){float o=0;for(int i=-300;i<NA;i++){int a=(i+NA)%NA;o=o*.997f+D[I(a,h,r)]*da*S;if(i>=0)L[1][I(a,h,r)]=TR(o);}o=0;for(int i=NA+300;i>=0;i--){int a=i%NA;o=o*.997f+D[I(a,h,r)]*da*S;if(i<NA)L[0][I(a,h,r)]=TR(o);}}
    for(int a=0;a<NA;a++){float o=0;for(int h=NH-1;h>=0;h--){o=o*.995f+D[I(a,h,r)]*dh*S;L[2][I(a,h,r)]=TR(o);}}}
  #pragma omp parallel for
  for(int h=0;h<NH;h++)for(int a=0;a<NA;a++){float o=0;for(int r=0;r<NR;r++){int hh=h;o=o*.99f+D[I(a,hh,r)]*dr*S;L[4][I(a,h,r)]=TR(o);}o=0;for(int r=NR-1;r>=0;r--){o=o*.99f+D[I(a,h,r)]*dr*S;L[3][I(a,h,r)]=TR(o);}}
  fprintf(stderr,"light\n");
  uint8_t*A=malloc(W*H*4),*B=malloc(W*H*4);
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<H;y++){float e=(H-1-y+.5f)/H*46.f*M_PI/180.f,te=tanf(e);for(int x=0;x<W;x++){float af=(x+.5f)/W*NA-.5f;int a0=floorf(af);float fa=af-a0;float T=1,c[6]={0};
    for(int s=0;s<NR*2&&T>.01f;s++){float rf=s*.5f;int r=rf;float rr=R0+(rf+.5f)/NR*(R1-R0);float hf=rr*te/HT*NH-.5f;int h=floorf(hf);if(h<0){h=0;hf=0;}if(h>=NH-1)break;float fh=hf-h;float w[4]={(1-fa)*(1-fh),fa*(1-fh),(1-fa)*fh,fa*fh};size_t q[4]={I((a0+NA)%NA,h,r),I((a0+1)%NA,h,r),I((a0+NA)%NA,h+1,r),I((a0+1)%NA,h+1,r)};float d=0;for(int i=0;i<4;i++)d+=w[i]*D[q[i]];if(d<=.001f)continue;float al=1-expf(-d*dr*.5f*90.f);float ww=T*al;for(int l=0;l<5;l++){float v=0;for(int i=0;i<4;i++)v+=w[i]*L[l][q[i]];c[l]+=ww*v;}c[5]+=ww*(.45f+.55f*fminf(1,rr*te/(.55f*rr)));T*=1-al;}
    float al=1-T,k=al>1e-3?1/al:0;uint8_t*p=A+(y*W+x)*4,*q=B+(y*W+x)*4;for(int i=0;i<3;i++)p[i]=255*fminf(1,c[i]*k);p[3]=255*al;q[0]=255*fminf(1,c[3]*k);q[1]=255*fminf(1,c[4]*k);q[2]=255*fminf(1,c[5]*k);q[3]=255;}}
  FILE*f=fopen("a.raw","wb");fwrite(A,1,W*H*4,f);fclose(f);f=fopen("b.raw","wb");fwrite(B,1,W*H*4,f);fclose(f);return 0;}
