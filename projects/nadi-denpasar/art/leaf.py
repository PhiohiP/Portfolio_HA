"""One picture with every leaf the island needs. Photographed leaves (Poly Haven, CC0) arranged into sprays; palm fronds and flowers drawn."""
import cv2,numpy as np; from scipy import ndimage as nd
P='/home/claude/as/ph/'; A=np.zeros((2048,2048,4),np.float32); R=np.random.default_rng(4)
def key(f,th=.05):
    i=cv2.imread(P+f).astype(np.float32)/255; m=(i.max(2)>th).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3))); return i,m
def leaves(f,mn=1500,th=.05,box=None):
    i,m=key(f,th); 
    if box: b=np.zeros_like(m);b[box[1]:box[3],box[0]:box[2]]=1;m=m*b
    n,l,s,_=cv2.connectedComponentsWithStats(m); o=[]
    for k in range(1,n):
        x,y,w,h,a=s[k]
        if a<mn: continue
        c=np.dstack([i[y:y+h,x:x+w],(l[y:y+h,x:x+w]==k).astype(np.float32)]); o.append(c)
    return o
def over(dst,src):
    a=src[...,3:]; dst[...,:3]=np.where(a>.02,src[...,:3]*a+dst[...,:3]*(1-a),dst[...,:3]); dst[...,3:]=np.maximum(dst[...,3:],a)
def stamp(dst,sp,x,y,ang,scale,anchor=(.5,1.),gain=(1,1,1),flip=False):
    """anchor: the point of the sprite that sits at x, y; ang 0 = pointing up"""
    if flip: sp=sp[:,::-1]
    h,w=sp.shape[:2]; c,s=np.cos(ang)*scale,np.sin(ang)*scale; ax,ay=anchor[0]*w,anchor[1]*h; M=np.array([[c,-s,x-c*ax+s*ay],[s,c,y-s*ax-c*ay]],np.float32); pm=sp.copy(); pm[...,:3]*=pm[...,3:]; o=cv2.warpAffine(pm,M,(dst.shape[1],dst.shape[0]),flags=cv2.INTER_AREA if scale<.5 else cv2.INTER_LINEAR); a=o[...,3:]; o[...,:3]=np.where(a>.004,o[...,:3]/np.maximum(a,.004),0)*np.array(gain,np.float32); over(dst,o)
def tile(x,y,w=512,h=512): return A[y:y+h,x:x+w]
green=lambda c:np.array(([int(c[i:i+2],16)/255 for i in(5,3,1)] if isinstance(c,str) else [c[2],c[1],c[0]]),np.float32)
IL=[l for l in leaves('island_tree_01/textures/island_tree_01_leaves_diff_1k.jpg',4000) if l.shape[0]>200]; PW=leaves('periwinkle_plant/textures/periwinkle_plant_diff_1k.jpg',2500,.06)
norm=lambda l,h=256:cv2.resize(l,(max(8,int(l.shape[1]*h/l.shape[0])),h),interpolation=cv2.INTER_AREA)
def recol(l,c,k=.75):
    o=l.copy(); g=o[...,:3]@np.array([.1,.6,.3],np.float32); m=g[l[...,3]>.5].mean(); o[...,:3]=o[...,:3]*(1-k)+(g/m)[...,None]*green(c)*k; return np.clip(o,0,1)
IL=[norm(l) for l in IL]
# palm frond, pointing up, two rows of leaflets
t=tile(0,0,512,1024); 
for side in(-1,1):
    for k in range(118):
        f=k/118; y=1010-f*985; L=(np.sin(np.pi*min(1,.10+f*.92))**.55)*236; a=np.radians(62-34*f+R.normal(0,2.4)); x0=256; e=(x0+side*np.sin(a)*L,y-np.cos(a)*L*.72); c=np.array([.10,.40,.23])*(.75+.5*R.random())+np.array([0,.05,.07])*R.random(); n=14; q=[]
        for s in(1,-1):
            for i in(range(n+1) if s>0 else range(n,-1,-1)): u=i/n; ww=5.0*np.sin(np.pi*min(1,.12+u*.88))**.7; dx,dy=e[0]-x0,e[1]-y; l=np.hypot(dx,dy); droop=18*u*u; q.append((x0+dx*u-dy/l*ww*s*.5,y+dy*u+droop+dx/l*ww*s*.5))
        q=np.array(q); im=np.zeros((1024,512),np.uint8); cv2.fillPoly(im,[(q*16).astype(np.int32)],255,cv2.LINE_AA,4); m=im.astype(np.float32)/255; g=np.clip(np.abs(np.mgrid[0:1024,0:512][1]-256)/236,0,1); sh=(.72+.5*g)[...,None]; ly=np.dstack([np.ones((1024,512,3),np.float32)*c.astype(np.float32)*sh,m]); over(t,ly.astype(np.float32))
for y in range(1023,12,-1): w=1.2+5.5*(y/1023); cv2.line(t,(int(256-w),y),(int(256+w),y),(.20,.46,.50,1),1)
def spray(t,L,n,size,cols,cx=256,cy=500,spread=1.25,R_=230,twig=(.12,.18,.24)):
    B=[]
    for b in range(9):
        a=(b/8-.5)*2*spread; l=R_*(1.55-abs(a)*.42)*(.8+.3*R.random()); pts=[(cx+np.sin(a*u*1.05)*l*u,cy-np.cos(a*u)*l*u*1.02) for u in np.linspace(0,1,9)]; B.append(pts)
        for i in range(8): cv2.line(t,tuple(map(int,pts[i])),tuple(map(int,pts[i+1])),(*twig,1),max(1,int(5-i*.5)),cv2.LINE_AA)
    for k in range(n):
        p=B[R.integers(9)]; i=2+int(R.random()**.8*6.99); x,y=p[min(8,i)]; a=np.arctan2(x-cx,cy-y)+R.normal(0,.85); d=k/n; l=L[R.integers(len(L))]; s=size*(.7+.5*R.random())/256; g=(.55+.60*d)*(.9+.2*R.random()); stamp(t,recol(l,cols[R.integers(len(cols))]),x,y,a,s,(.5,.98),(g,g,g),R.random()<.5)
spray(tile(512,0),IL,150,96,['#4d7d2c','#5f8f36','#3f6b28','#75a040']); spray(tile(1024,0),IL,190,78,['#3c6b30','#4f8238','#2f5828','#689a44'],spread=1.45)
# frangipani rosette: long leaves around the tip of a branch, seen from the side
t=tile(1536,0)
for k in range(17):
    a=(k/16-.5)*2*1.65+R.normal(0,.08); g=.62+.5*(k%4)/3; stamp(t,recol(IL[k%len(IL)],'#4a7f3a' if k%3 else '#5f9447'),256+R.normal(0,6),440+abs(a)*18,a,1.0-.12*abs(a),(.5,.99),(g,g,g),k&1)
def petal_flower(s=256,cs=('#fffdf6','#f9d24a'),n=5,twist=.35):
    f=np.zeros((s,s,4),np.float32); y,x=np.mgrid[0:s,0:s].astype(np.float32); X=(x-s/2)/(s/2);Y=(y-s/2)/(s/2)
    for k in range(n):
        a=k/n*2*np.pi; r=np.hypot(X,Y); th=np.arctan2(X,-Y)-a-twist*r; th=(th+np.pi)%(2*np.pi)-np.pi; u=r; w=.62*np.clip(np.sin(np.pi*np.clip(u*.93+.05,0,1)),0,1)**.65; e=(th*np.maximum(r,.03)+.02)/np.maximum(w*.55,.01); m=np.clip((1-np.abs(e))*9,0,1)*(r<.98); c=green([int(cs[1][i:i+2],16)/255 for i in(1,3,5)])[None,None]*np.clip(1-r*2.0,0,1)[...,None]**.8+green([int(cs[0][i:i+2],16)/255 for i in(1,3,5)])[None,None]*(1-np.clip(1-r*2.0,0,1)[...,None]**.8); c=c*(.80+.22*np.clip(e*.5+.5,0,1))[...,None]; over(f,np.dstack([c,m]).astype(np.float32))
    return f
def hx(c): return [int(c[i:i+2],16)/255 for i in(1,3,5)]
_g=recol; recol=lambda l,c,k=.75:_g(l,hx(c) if isinstance(c,str) else c,k)
FL=petal_flower()
for x,y,s in((190,300,.42),(256,262,.50),(326,300,.44),(232,350,.36),(290,346,.38)): stamp(t,FL,x,y,R.random()*6,s,(.5,.5))
# bougainvillea
B3=petal_flower(200,('#ff4fa0','#ffd9c0'),3,.1); t=tile(512,512); spray(t,PW and [norm(p) for p in PW if p.shape[0]>40 and (p[...,1]*p[...,3]).sum()>(p[...,2]*p[...,3]).sum()*1.02] or IL,70,62,['#4f8436','#3f7030'],spread=1.5,R_=215)
for k in range(150):
    a=R.uniform(-1.5,1.5); l=R.uniform(60,345)*(1-.25*abs(a)); g=.62+.5*k/150; stamp(t,B3,256+np.sin(a)*l*.72,500-np.cos(a)*l*1.1-14,R.random()*6,.24+.12*R.random(),(.5,.5),(g*(1+.1*R.random()),g*(.8+.5*R.random()),g))
# clipped green shrub with small leaves
spray(tile(1024,512),[norm(p) for p in IL],230,54,['#4a7a2f','#6a9a3a','#8ab04a'],spread=1.5,R_=215)
J=leaves('jacaranda_tree/textures/jacaranda_tree_leaves_diff_1k.jpg',9000,.07); j=max(J,key=lambda q:q[...,3].sum()); j=np.rot90(j,1).copy(); t=tile(1536,512); stamp(t,recol(j,'#5b9140',.5),256,505,0,500/max(j.shape[0],1),(.5,1.),(1.25,1.25,1.25))
C=leaves('potted_plant_02/textures/potted_plant_02_leaves_diff_1k.jpg',20000,.07); C=[c for c in C if .4<c.shape[1]/c.shape[0]<1.2]; c,_m=key('potted_plant_02/textures/potted_plant_02_leaves_diff_1k.jpg',.07); c=np.dstack([c,_m.astype(np.float32)])[20:612,20:415]; c[...,3]=cv2.morphologyEx(c[...,3],cv2.MORPH_OPEN,np.ones((9,9))); print('caladium',len(C),c.shape); t=tile(0,1024); s=490/max(c.shape); stamp(t,c,256,500,0,s,(.5,1.),(1.25,1.3,1.2))
K,_=key('calathea_orbifolia_01/textures/calathea_orbifolia_01_diff_1k.jpg'); k=K[14:432,60:432]; y,x=np.mgrid[0:k.shape[0],0:k.shape[1]]; m=np.clip((1-np.hypot((x/k.shape[1]-.5)/.485,(y/k.shape[0]-.5)/.485))*30,0,1); k=np.dstack([k,m]).astype(np.float32); stamp(tile(512,1024),k,256,480,0,1.12,(.5,1.),(1.5,1.7,1.4))
# fern frond
t=tile(1024,1024)
for side in(-1,1):
    for q in range(46):
        f=q/46; y=500-f*480; L=np.sin(np.pi*min(1,.14+f*.86))**.7*150; stamp(t,recol(IL[q%len(IL)],'#4c8a3a' if q%2 else '#5f9d46'),256,y,side*(1.35-.45*f),L/256,(.5,1.),((.7+.4*f),)*3)
cv2.line(t,(256,505),(256,24),(.12,.30,.28,1),4,cv2.LINE_AA)
# grass tuft
t=tile(1536,1024)
for q in range(150):
    x=256+R.normal(0,58); a=R.normal(0,.42)+(x-256)*.0042; L=R.uniform(170,460); c=np.array([.10,.42,.27])*(.55+.75*R.random())+np.array([0,.06,.10])*R.random(); n=12; pts=[]
    for i in range(n+1): u=i/n; pts.append((x+np.sin(a)*L*u+np.sign(a)*60*u*u*abs(a),505-np.cos(a)*L*u+30*u*u*abs(a)))
    for i in range(n): sh=.35+.75*i/n; cv2.line(t,tuple(map(int,pts[i])),tuple(map(int,pts[i+1])),(*(c*sh).tolist(),1),max(1,int(7*(1-i/n)+1)),cv2.LINE_AA)
stamp(tile(0,1536),FL,256,256,0,1.9,(.5,.5))
# heliconia-like red ginger spike, banana leaf, and the woven young palm leaf of a penjor
t=tile(512,1536)
for q in range(22): f=q/22; s=-1 if q&1 else 1; stamp(t,recol(IL[q%len(IL)],'#d8321e' if q%3 else '#ef5a24',.95),256,470-f*420,s*(1.0-.75*f),(200*(1-.6*f))/256,(.5,1.),((.75+.5*f),)*3)
cv2.line(t,(256,511),(256,440),(.12,.35,.25,1),12)
t=tile(1536,1536); y,x=np.mgrid[0:512,0:512].astype(np.float32); u=1-y/512; w=.40*np.sin(np.pi*np.clip(u*.96+.03,0,1))**.45; X=(x/512-.5); m=np.clip((w-np.abs(X))*70,0,1); rib=np.sin((y/512*1.0+np.abs(X)*.55)*230)*.5+.5; tear=np.clip((np.sin((y/512+np.abs(X)*.55)*46+np.sign(X)*2)-.985+.03*(np.abs(X)<w*.35))*90,0,1); c=np.array([.12,.50,.33],np.float32)[None,None]*(.62+.30*rib+.35*np.abs(X)[...]/.4)[...,None]; mid=np.clip(1-np.abs(X)/.012,0,1)[...,None]; c=c*(1-mid)+np.array([.35,.70,.62],np.float32)*mid; over(t,np.dstack([c,m*(1-tear)]).astype(np.float32))
t=tile(1024,1536); y,x=np.mgrid[0:512,0:512].astype(np.float32)
for q in range(13): cx=256+(q-6)*36; L=300+190*np.cos((q-6)/6*1.2); m=np.clip((15-np.abs(x-cx))/2,0,1)*(y<L)*np.clip(1-(y-L+34)/34*(np.abs(x-cx)/15+.0),0,1); c=np.array([.30,.80,.95],np.float32)[None,None]*(.72+.28*np.cos((x-cx)/15*1.4))[...,None]*(1-.25*(np.sin(y*.16+q%2*3)>.55)[...,None]); over(t,np.dstack([c,m]).astype(np.float32))
m=np.clip((60-np.abs(y-60))/2,0,1)*(np.abs(x-256)<236); c=np.array([.12,.25,.82],np.float32)[None,None]*(.8+.2*np.sin(x*.18)*np.sin(y*.18))[...,None]; dm=(np.abs((x/36)%1-.5)+np.abs((y/40)%1-.5)<.33)[...,None]; c=np.where(dm,np.array([.35,.80,.98],np.float32),c); over(t,np.dstack([c,m]).astype(np.float32))
# bleed colour outwards so that far-away leaves keep a clean edge
a=A[...,3]; idx=nd.distance_transform_edt(a<.25,return_distances=False,return_indices=True); A[...,:3]=np.where((a<.25)[...,None],A[...,:3][idx[0],idx[1]],A[...,:3])
o=(np.clip(A,0,1)*255).astype(np.uint8); from PIL import Image; Image.fromarray(o[...,[2,1,0,3]]).save('/home/claude/nd/site/mat/leaf.webp',quality=84,method=5,exact=True)
v=A[...,:3]*A[...,3:]+(1-A[...,3:])*np.array([.8,.7,.6]); cv2.imwrite('/home/claude/nd/leaf.jpg',(np.clip(cv2.resize(v.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA),0,1)*255).astype(np.uint8))
