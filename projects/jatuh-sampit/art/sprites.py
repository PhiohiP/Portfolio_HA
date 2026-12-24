import numpy as np
from PIL import Image
hx=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)])
R=lambda s:[hx(c) for c in s.split()]
class Px:
    def __init__(s,w,h):s.a=np.zeros((h,w,4),np.uint8);s.w=w;s.h=h;s.Y,s.X=np.mgrid[:h,:w]+.5
    def paint(s,m,v,ramp,line=None):
        n=len(ramp);d=((s.X.astype(int)+s.Y.astype(int))%2-.5)*.35;i=np.clip(np.floor(v*n+d),0,n-1).astype(int);c=np.array(ramp)[i];s.a[m,:3]=c[m];s.a[m,3]=255
        if line is not None:
            e=m.copy();q=np.pad(m,1);e&=~(q[:-2,1:-1]&q[2:,1:-1]&q[1:-1,:-2]&q[1:-1,2:]);s.a[e,:3]=line
    def ell(s,x,y,rx,ry,ramp,line=None,rot=0,clip=None,lx=-.45,ly=-.65):
        c,q=np.cos(rot),np.sin(rot);dx,dy=s.X-x,s.Y-y;u=(dx*c+dy*q)/rx;v=(-dx*q+dy*c)/ry;r=u*u+v*v;m=r<1
        if clip is not None:m&=clip
        z=np.sqrt(np.clip(1-r,0,1));wx=u*c-v*q;wy=u*q+v*c;s.paint(m,.5+.5*(wx*lx+wy*ly+z*.42),ramp,line);return m
    def poly(s,P,ramp,line=None,shade=None):
        from PIL import ImageDraw
        im=Image.new('L',(s.w*4,s.h*4));ImageDraw.Draw(im).polygon([(a*4,b*4) for a,b in P],fill=255);m=np.asarray(im.resize((s.w,s.h),Image.BOX))>127;v=np.full(m.shape,.6) if shade is None else shade(s.X,s.Y);s.paint(m,v,ramp,line);return m
    def limb(s,P,r,ramp,line):
        m=np.zeros((s.h,s.w),bool);v=np.zeros((s.h,s.w))
        P=np.array(P,float);T=np.linspace(0,1,60);k=len(P)-1;Q=np.array([P[min(int(t*k),k-1)]*(1-(t*k-min(int(t*k),k-1)))+P[min(int(t*k),k-1)+1]*(t*k-min(int(t*k),k-1)) for t in T])
        for j,(a,b) in enumerate(Q):
            rr=r if np.isscalar(r) else np.interp(T[j],np.linspace(0,1,len(r)),r);d=np.hypot(s.X-a,s.Y-b);k_=d<rr;v[k_]=np.maximum(v[k_],(.62-.38*((s.X-a)*.4+(s.Y-b)*.65)/rr)[k_]);m|=k_
        s.paint(m,v,ramp,line)
    def dot(s,x,y,c,w=1,h=1):s.a[y:y+h,x:x+w,:3]=c;s.a[y:y+h,x:x+w,3]=255
fur=R('4a3327 6b4a36 8d6646 b08860 cfab82');cream=R('b98f73 d9b793 f0dbbd fdf1de');K=hx('1c1a26');dk=hx('2e1f1b');wht=R('8a93b0 b7c0d8 dfe5f2 ffffff');amb=R('a14a12 d9791c f5a92c ffd45e')
def tars():
    p=Px(88,100)
    p.limb([(30,84),(14,88),(7,74),(9,56),(15,46)],[3,2.4,2,2,2.2],fur,dk);p.ell(16,42,6,8,R('2e1f1b 4a3327 6b4a36 8d6646'),dk,.3)      # tail and tuft
    for x in(33,55):p.ell(x,83,9,10,fur,dk);p.ell(x+(-3 if x<40 else 3),94,8,3.6,cream,dk)
    p.ell(44,71,17,20,fur,dk);p.ell(44,75,10.5,13.5,cream)
    p.ell(16,21,12.5,15,fur,dk,-.5);p.ell(16.5,22,8,10.5,R('9a5a52 c98074 e8a99a f3c6b8'),None,-.5);p.ell(72,21,12.5,15,fur,dk,.5);p.ell(71.5,22,8,10.5,R('9a5a52 c98074 e8a99a f3c6b8'),None,.5)
    p.ell(44,36,29,23.5,fur,dk);p.ell(44,48,11,7.5,cream)
    for x in(30,58):
        p.ell(x,36,14,14.5,R('2e1f1b 4a3327 6b4a36'),dk);p.ell(x,36,12,12.5,amb,K,lx=.45,ly=.5);p.ell(x+(1 if x<40 else -1),37,6,7,[K,K,hx('2b2a3a')]);p.dot(x-6,29,hx('ffffff'),4,4);p.dot(x+4,41,hx('fff0c0'),2,2)
    p.ell(44,46.5,3.4,2.4,R('5a2f33 8a4a4d b96a66'),dk);p.dot(40,51,dk,2,1);p.dot(42,52,dk,4,1);p.dot(46,51,dk,2,1)
    # headset
    th=np.hypot((p.X-44)/31,(p.Y-37)/27);m=(abs(th-1)<.055)&(p.Y<24)&(p.X>17)&(p.X<72);p.paint(m,1-(p.Y-9)/16,R('8a2030 c0303c ef5a52'),hx('4a1420'))
    p.ell(74,38,6,8,R('8a2030 c0303c ef5a52 ff9a86'),hx('4a1420'));p.limb([(74,45),(68,55),(57,56)],1.3,R('4a4f66 8a93b0'),K);p.ell(56,56,2.8,2.3,[K,hx('3a3d52')])
    # mug, held in long fingers
    p.poly([(30,68),(52,68),(50,85),(32,85)],R('0f4a5c 1f7a8c 3aa7b0 7ad6c3'),K,lambda X,Y:.95-(X-30)/26);p.ell(41,68,11,3,R('2e1f1b 4a3327 6b4a36'),K)
    m=(abs(np.hypot((p.X-53),(p.Y-76)/1.15)-4.6)<1.3)&(p.X>51);p.paint(m,np.full(m.shape,.5),R('1f7a8c 3aa7b0'),None)
    p.limb([(26,62),(23,72),(31,77)],[4.5,4,2.6],fur,dk);p.limb([(62,62),(66,73),(53,78)],[4.5,4,2.6],fur,dk)
    for y in(74,77,80):p.dot(31,y,hx('cfab82'),6,2);p.dot(31,y+2,dk,6,1);p.dot(47,y,hx('cfab82'),6,2);p.dot(47,y+2,dk,6,1)
    for x,y in((36,62),(37,60),(36,58),(45,63),(46,61),(45,59),(46,57)):p.dot(x,y,hx('ffffff'),2,2)
    return Image.fromarray(p.a)
def puing(f):
    p=Px(112,112);w=[0,2,0,-2][f];A=np.deg2rad(-16);c,s=np.cos(A),np.sin(A);cx,cy=58,57;tr=lambda u,v:(cx+u*c-v*s,cy+u*s+v*c)
    # flames, trailing up from the torn end
    for r_,k,L in((R('7a1420 b8252c d8452f'),1.0,[20,30,24,34,22]),(R('d8452f f0762c ffa53a'),.72,[17,25,20,29,18]),(R('ffa53a ffd45e fff3b0'),.42,[13,18,16,21,13])):
        P=[tr(-27*k,-20)]
        for i in range(5):
            u=-24+i*12;h=L[(i+f)%5]*(.55+.45*k);P+=[tr(u*k,-24-h+(f%2)*2),tr((u+6)*k,-26-h*.35)]
        P+=[tr(27*k,-20)];p.poly(P,r_,hx('5a0f1a') if k==1 else None,lambda X,Y:.95-(Y-2)/38)
    met=R('565d78 8790aa b7c0d8 dfe5f2 ffffff');ln=hx('23263a');sh=lambda X,Y:(lambda u:.98-abs(u+9)/40*1.05)((X-cx)*c+(Y-cy)*s)
    # nozzle
    p.poly([tr(-7,28),tr(7,28),tr(17,46),tr(-17,46)],R('23263a 3a3f58 5c6380 8790aa'),ln,lambda X,Y:.9-abs((X-cx)*c+(Y-cy)*s+5)/20);p.poly([tr(-17,44),tr(17,44),tr(16,48),tr(-16,48)],R('8a3a20 d8622f ffa53a'),ln)
    jag=[-27,-22,-17,-11,-5,1,7,13,19,24,27];hy=[-18,-27,-21,-29,-20,-26,-18,-28,-22,-27,-19]
    p.poly([tr(u,v) for u,v in zip(jag,hy)]+[tr(27,27),tr(20,31),tr(-20,31),tr(-27,27)],met,ln,sh)
    U=(p.X-cx)*c+(p.Y-cy)*s;V=-(p.X-cx)*s+(p.Y-cy)*c;on=(p.a[...,3]>0)&(abs(U)<25.5)
    for v0 in(-13,22):m=on&(abs(V-v0)<.6);p.a[m,:3]=hx('8790aa')
    for v0 in(-10,19):
        for u0 in range(-22,24,6):x,y=tr(u0,v0);p.dot(int(x),int(y),hx('5c6380'),1,1)
    m=on&(V>23.5)&(V<30)&((U.astype(int)+40)//5%2==0);p.a[m,:3]=hx('2b2f45')
    rng=np.random.default_rng(3);bl=np.zeros(U.shape)
    for _ in range(7):a,b=rng.uniform(-24,24),rng.choice([-19,-16,25]);bl+=np.exp(-((U-a)/6)**2-((V-b)/5)**2)
    m=on&(bl>.75);p.a[m,:3]=(p.a[m,:3]*.42).astype(np.uint8);
    # face
    for u in(-11,11):
        x,y=tr(u,-1);p.ell(x,y,8.6,9.4,wht,ln);p.ell(x+2+w*.6,y+2,4,5,[K,K,hx('2b2a3a')]);p.dot(int(x+1+w*.6),int(y-1),hx('ffffff'),2,2)
    for u,q in((-11,1),(11,-1)):a=tr(u-8,-12-q*2.5);b=tr(u+8,-12+q*2.5);p.limb([a,b],1.7,[K,K],K)
    p.poly([tr(-13,11),tr(13,11),tr(9,20),tr(-9,20)],R('4a1420 7a1f2c'),ln)
    for u in(-9,-3,3,9):p.poly([tr(u-2.6,11),tr(u+2.6,11),tr(u,15.5)],[hx('ffffff')]*2)
    p.poly([tr(-4,17),tr(6,17),tr(4,20),tr(-3,20)],R('d86a72 f3a0a0'))
    # loose bits
    for i,(u,v) in enumerate(((-40,-14),(40,-4),(-38,20),(39,26))):
        a,b=tr(u,v+[0,-3,-5,-2][(f+i)%4]);p.poly([(a-4,b-2),(a+2,b-4),(a+5,b+1),(a-1,b+4)],met[1:4],ln)
    return Image.fromarray(p.a)
tars().save('d_tarsiaga.png');W=Image.new('RGBA',(448,112))
for f in range(4):W.paste(puing(f),(f*112,0))
W.save('puingpong.png')
