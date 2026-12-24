import numpy as np
from PIL import Image,ImageDraw
W,H=2048,1600;R=np.random.default_rng(16)
def ns(w,h,p,ax=1,ay=1,lo=0,hi=1e9,s=0):
    g=np.random.default_rng(s).standard_normal((h,w));f=np.fft.rfft2(g);ky=np.fft.fftfreq(h)[:,None]*h*ay;kx=np.fft.rfftfreq(w)[None]*w*ax;k=np.hypot(kx,ky);k[0,0]=1;a=k**-p*(k>lo)*(k<hi);a[0,0]=0;n=np.fft.irfft2(f*a,(h,w));n/=n.std();return n
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
y=np.arange(H)[:,None]/H*np.ones((1,W));m=9.2*y  # metres from top
big=ns(W,H,1.7,s=1);mid=ns(W,H,1.35,s=2);fine=ns(W,H,.9,s=3);st=ns(W,H,1.15,ax=.9,ay=9,s=4);st2=ns(W,H,.8,ax=1,ay=22,s=5)
seams=[.02,1.55,3.1,4.65,6.2,7.75,9.18];d=np.min([abs(m-q) for q in seams],0)
A=np.stack([np.full((H,W),q) for q in(205,199,183)],2).astype(float)
yel=np.clip(.5+.28*big+.18*st,0,1.4)[...,None];A=A*(1-yel*np.array([.05,.105,.24]))
A*=(1-.085*np.clip(st+.2,0,3)-.05*np.clip(st2,0,3))[...,None]
soot=np.clip(sm(m,6.4,9.4)*(.75+.35*mid+.35*st),0,1);A=A*(1-.62*soot[...,None])+np.array([34,28,20])*.62*soot[...,None]
for u,v,rx,ry in((.12,8.4,150,420),(.62,8.6,170,480),(.37,.5,90,260),(.86,3.4,60,300)):
    dx=(np.arange(W)/W-u+.5)%1-.5;g=np.exp(-((dx*W/rx)**2)-((m-v)*174/ry)**2)*(.7+.3*mid);A=A*(1-.55*np.clip(g,0,1)[...,None])+np.array([70,44,20])*.55*np.clip(g,0,1)[...,None]
fl=ns(W,H,1.05,s=7)+.75*np.exp(-(d/.10)**2)+.55*sm(m,6.5,9.2)+.35*mid;F=sm(fl,2.05,2.12);ed=sm(fl,1.93,2.05)*(1-F)
bare=np.stack([112+9*fine+8*st2,110+9*fine+8*st2,103+8*fine+7*st2],2);A=A*(1-F[...,None])+bare*F[...,None];A*=(1-.34*ed)[...,None]
gr=np.exp(-(d/.022)**2);A*=(1-.32*gr)[...,None];A*=(1-.16*np.exp(-(d/.12)**2)*np.clip(.6+.5*st,0,1.5))[...,None]
h=1.1*np.exp(-(d/.018)**2)+.35*big+.10*mid-.35*F+.015*fine
for q in np.arange(24)/24:
    dx=abs(((np.arange(W)/W-q+.5)%1-.5))*11.5;h=h+.07*np.exp(-(dx/.02)**2)*((m>1.6)&(m<6.1))
im=Image.fromarray(np.uint8(np.clip(A,0,255)));dr=ImageDraw.Draw(im,'RGBA');hi=Image.new('L',(W,H),128);dh=ImageDraw.Draw(hi)
for q in seams[1:-1]:
    for i in range(128):
        for o in(-.07,.07):x=(i+.5)*W/128;yy=(q+o)*H/9.2;dr.ellipse((x-1.6,yy-1.6,x+1.6,yy+1.6),fill=(60,56,46,150));dh.ellipse((x-2.4,yy-2.4,x+2.4,yy+2.4),fill=190)
for i in range(520):
    x,yy,r=R.random()*W,R.random()*H,.6+R.random()**7*5;dr.ellipse((x-r*2.1,yy-r*2.1,x+r*2.1,yy+r*2.1),fill=(120,104,76,70));dr.ellipse((x-r,yy-r,x+r,yy+r),fill=(16,14,11,235));dh.ellipse((x-r,yy-r,x+r,yy+r),fill=30)
for i in range(60):
    x,yy=R.random()*W,R.random()*H;l=20+R.random()*150;a=(R.random()-.5)*.5;dr.line((x,yy,x+l*np.sin(a),yy+l*np.cos(a)),fill=(88,82,68,90),width=1)
for u,v,w_,h_ in((.30,1.9,150,120),(.71,5.0,120,190),(.05,5.1,90,90)): # access panels
    x,yy=u*W,v*H/9.2;dr.rectangle((x,yy,x+w_,yy+h_),fill=(150,140,112,46),outline=(40,37,30,220),width=2);dh.rectangle((x,yy,x+w_,yy+h_),outline=60,width=3)
    for a in np.linspace(8,w_-8,8):
        for b in(8,h_-8):dr.ellipse((x+a-2,yy+b-2,x+a+2,yy+b+2),fill=(40,37,30,200))
im.save('web/skin.jpg',quality=88)
h=h+(np.asarray(hi,float)-128)/62
def nm(h,s,f,q=86):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;n=np.stack([-gx,gy,np.ones_like(h)],2);n/=np.linalg.norm(n,axis=2,keepdims=True);Image.fromarray(np.uint8(n*127+128)).save(f,quality=q)
nm(h,1.5,'web/skin_n.jpg')
rg=np.clip(.62+.10*mid*.6-.20*F+.12*soot+.05*st,.2,1);mt=np.clip(F*.85+gr*.2,0,1);Image.fromarray(np.uint8(np.stack([np.ones_like(rg)*255,rg*255,mt*255],2))).save('web/skin_r.jpg',quality=85)
# crinkled insulation foil
n=512;yy,xx=np.mgrid[:n,:n]
def cr(k,s):
    g=np.random.default_rng(s);P=g.random((k,2))*n;T=g.standard_normal((k,2));D=np.stack([np.hypot((xx-p[0]+n/2)%n-n/2,(yy-p[1]+n/2)%n-n/2) for p in P]);i=D.argmin(0);return ((xx-P[i,0]+n/2)%n-n/2)*T[i,0]+((yy-P[i,1]+n/2)%n-n/2)*T[i,1]
q=cr(70,1)/26+cr(260,2)/22+ns(n,n,1.3,s=9)*.2;nm(q,2.0,'web/foil_n.jpg',88)
