"""Fabrics, drawn here. All return uint8 RGB."""
import numpy as np, cv2
def col(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in(0,2,4)],float)
def noise(h,w,s,seed=0,oct=4):
    r=np.random.default_rng(seed); o=np.zeros((h,w),np.float32);a=1;t=0
    for k in range(oct):
        n=r.random((max(2,int(s*2**k*h/max(h,w)))+1,max(2,int(s*2**k*w/max(h,w)))+1)).astype(np.float32); o+=a*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC);t+=a;a*=.5
    return np.clip(o/t,0,1)
def weave(h,w,seed=1,k=.06):
    y,x=np.mgrid[0:h,0:w]; th=(np.sin(x*2.1)*.5+np.sin(y*2.3)*.5)*.5; r=np.random.default_rng(seed).random((h,w)); return 1+k*(th+(r-.5)*1.2)+ (noise(h,w,8,seed)-.5)*.10
def plain(h,w,c,seed=1): return np.clip(col(c)*weave(h,w,seed)[...,None],0,255)
def mixc(a,b,m): return a*(1-m[...,None])+b*m[...,None]
def petal(img,cx,cy,r,n,c,c2,rot,th=None):
    for k in range(n):
        a=rot+k*2*np.pi/n; p=(int(cx+np.cos(a)*r*.55),int(cy+np.sin(a)*r*.55)); cv2.ellipse(img,p,(int(r*.52),int(r*.30)),np.degrees(a),0,360,c,-1,cv2.LINE_AA)
        cv2.ellipse(img,(int(cx+np.cos(a)*r*.35),int(cy+np.sin(a)*r*.35)),(int(r*.28),int(r*.10)),np.degrees(a),0,360,c2,-1,cv2.LINE_AA)
def floral(h,w,bg,fl,leaf,seed=1,n=60,r=60):
    R=np.random.default_rng(seed); i=plain(h,w,bg,seed).astype(np.uint8).copy(); lf=[tuple(col(c).tolist()) for c in leaf]; fc=[tuple(col(c).tolist()) for c in fl]
    P=[(R.random()*w,R.random()*h) for _ in range(n)]
    for x,y in P:
        for k in range(3):
            a=R.random()*6.28; L=r*(1.1+R.random()*.6); c=lf[R.integers(len(lf))]; pts=[]
            for t in np.linspace(0,1,14): pts.append((x+np.cos(a)*L*t-np.sin(a)*L*.22*np.sin(np.pi*t),y+np.sin(a)*L*t+np.cos(a)*L*.22*np.sin(np.pi*t)))
            for t in np.linspace(1,0,14): pts.append((x+np.cos(a)*L*t+np.sin(a)*L*.22*np.sin(np.pi*t),y+np.sin(a)*L*t-np.cos(a)*L*.22*np.sin(np.pi*t)))
            cv2.fillPoly(i,[np.array(pts,np.int32)],c,cv2.LINE_AA); cv2.line(i,(int(x),int(y)),(int(x+np.cos(a)*L),int(y+np.sin(a)*L)),tuple(v*.75 for v in c),1,cv2.LINE_AA)
    for x,y in P: 
        c=fc[R.integers(len(fc))]; q=r*(.55+R.random()*.35); petal(i,x,y,q,5,c,tuple(v*.82 for v in c),R.random()*6); cv2.circle(i,(int(x),int(y)),max(2,int(q*.13)),(240,200,90),-1,cv2.LINE_AA)
    return np.clip(i*weave(h,w,seed)[...,None],0,255)
def stripes(h,w,a,b,n=26,duty=.25,vert=True,seed=1):
    y,x=np.mgrid[0:h,0:w]; t=((x if vert else y)/ (w if vert else h)*n)%1; m=np.clip((duty-np.abs(t-.5)*2*1.0)*30+.5,0,1); return np.clip(mixc(col(a),col(b),m)*weave(h,w,seed)[...,None],0,255)
def songket(h,w,bg,gold,acc,seed=1,nu=14,nv=10,border=.17):
    """brocade: lozenges in gold thread on a plain ground, a rich band at the hem (bottom of the image)"""
    y,x=np.mgrid[0:h,0:w]; u=x/w*nu; v=y/h*nv; a=np.abs((u%1)-.5);b=np.abs((v%1)-.5); d=a+b; off=np.abs(((u+.5)%1)-.5)+np.abs(((v+.5)%1)-.5)
    q=lambda e,lo,hi:np.clip((np.minimum(e-lo,hi-e))*40+.5,0,1)
    m=np.maximum.reduce([q(d,.40,.46),q(d,.24,.29),q(d,-1,.10),q(off,-1,.07)*.8,q(off,.14,.18)*.6]); step=.82+.18*np.sign(np.sin(x*1.9)); g=col(gold)*(.72+.45*noise(h,w,60,seed)[...,None])*step[...,None]
    r=np.clip(q(d,.29,.40),0,1)*.55; i=mixc(np.ones((h,w,1))*col(bg),col(acc),r); i=i*(1-m[...,None])+g*m[...,None]
    H=int(h*border); yy=(y-(h-H))/H; band=yy>0; U=x/w*nu*1.5; tri=np.clip((yy*1.0-np.abs((U%1)-.5)*1.5)*30*1,0,1)*np.clip((.62-yy)*40,0,1); ln=np.maximum.reduce([q(yy,.66,.70),q(yy,.94,.99),q(yy,.0,.03),np.clip((.105-np.hypot((U*2%1)-.5,(yy-.82)*3.0)*.42)*40,0,1)]); mm=np.clip(tri*.85+ln,0,1)*band
    j=mixc(np.ones((h,w,1))*col(acc)*.8,g,mm); i=np.where(band[...,None],j,i); return np.clip(i*weave(h,w,seed,.05)[...,None],0,255)
def endek(h,w,cs,seed=1,n=9):
    y,x=np.mgrid[0:h,0:w]; j=(noise(h,w,90,seed)-.5)*.10+np.random.default_rng(seed).random((1,w))*.035; v=y/h*n+np.abs(((x/w*n*1.4)%1)-.5)*1.1+j*2; k=(v*len(cs))%len(cs); a=np.floor(k).astype(int); f=np.clip((k-a-.72)/.28,0,1); C=np.array([col(c) for c in cs]); i=mixc(C[a%len(cs)],C[(a+1)%len(cs)],f)
    d=np.clip((.13-np.hypot(((x/w*n*1.4)%1)-.5,(((v)%1)-.5)*.8))*25,0,1); i=mixc(i,col('#f3e3bd'),d*.8); return np.clip(i*weave(h,w,seed)[...,None],0,255)
def poleng(h,w,n=12):
    y,x=np.mgrid[0:h,0:w]; s=w/n; a=((x//s)%2).astype(int)+((y//s)%2).astype(int); i=np.array([[236,232,222],[96,95,93],[20,20,21]],float)[a]; return np.clip(i*weave(h,w,3)[...,None],0,255)
def lace(h,w,c,seed=1):
    """sheer kebaya cloth: tone on tone flowers"""
    i=floral(h,w,c,['#ffffff'],['#ffffff'],seed,110,46); b=col(c); m=(np.linalg.norm(i-b,axis=2)/200).clip(0,1); return np.clip(mixc(np.ones((h,w,1))*b*.90,np.clip(b*1.12+10,0,255),m)*weave(h,w,seed)[...,None],0,255)
