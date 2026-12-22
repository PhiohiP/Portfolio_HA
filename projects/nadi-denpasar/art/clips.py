"""Turns recorded motion into short loops for our skeleton. Every bone gets a world rotation away from its rest pose."""
import sys; sys.path.insert(0,'/home/claude/as/tools')
import bvh,numpy as np,json
from scipy.spatial.transform import Rotation as Ro, Slerp
import mh
BN,PA=mh.BN,mh.PA; ix=BN.index; D='/home/claude/as/mc/'
REF=json.load(open('/home/claude/as/build/t_m6.json')); J=np.array(REF['J']); TL=np.array(REF['tail'])
MAP={'hips':'Hips','spine':'Spine','chest':'Spine1','neck':'Neck1','head':'Head'}
for a,b in(('L','Left'),('R','Right')): MAP.update({'cla'+a:b+'Shoulder','arm'+a:b+'Arm','fore'+a:b+'ForeArm','hand'+a:b+'Hand','leg'+a:b+'UpLeg','shin'+a:b+'Leg','foot'+a:b+'Foot','toe'+a:b+'ToeBase'})
CH={'claL':'armL','armL':'foreL','foreL':'handL','legL':'shinL','shinL':'footL','footL':'toeL'}; CH.update({a[:-1]+'R':b[:-1]+'R' for a,b in list(CH.items())})
SCH={'LeftShoulder':'LeftArm','LeftArm':'LeftForeArm','LeftForeArm':'LeftHand','LeftUpLeg':'LeftLeg','LeftLeg':'LeftFoot','LeftFoot':'LeftToeBase'}; SCH.update({a.replace('Left','Right'):b.replace('Left','Right') for a,b in list(SCH.items())})
def al(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);c=np.cross(a,b);s=np.linalg.norm(c); return Ro.identity() if s<1e-9 else Ro.from_rotvec(c/s*np.arctan2(s,a@b))
HL=J[ix('hips')][1]
def get(f,a=0,b=None,fps=60):
    N,R,P,S=bvh.load(D+f+'.bvh',fps); b=b or len(P['Hips']); n=b-a; Q=np.zeros((n,len(BN),4)); Q[...,3]=1
    h=R['Hips'][a:b].apply([0,0,1]); yaw=np.unwrap(np.arctan2(h[:,0],h[:,2]))
    for k,s in MAP.items():
        r=R[s][a:b]
        if k[:3]=='cla': cs=R['Spine1'][a:b]; d=(cs.inv()*r).as_rotvec()*.55; r=cs*Ro.from_rotvec(d)
        elif k in CH: r=r*al(J[ix(CH[k])]-J[ix(k)],N[SCH[s]]['o'])
        elif k[:4]=='hand': r=R[s.replace('Hand','ForeArm')][a:b]*al(TL[ix(k)]-J[ix(k)],N[s]['o'])if 0 else r*al(J[ix(k)]-J[ix('fore'+k[-1])],N[s]['o'])
        Q[:,ix(k)]=r.as_quat()
    # people look ahead: take out the marker set's own tilt of head and neck
    for k,w,want in(('neck',.6,8),('head',1.,1)):
        q=Ro.from_quat(Q[:,ix(k)]); f=q.apply([0,0,1]); el=np.degrees(np.arcsin(np.clip(np.median(f[:,1]),-1,1))); Q[:,ix(k)]=(q*Ro.from_euler('x',(el+want)*w,degrees=True)).as_quat()
    # feet flat when they are planted
    for s in 'L','R':
        t=P[MAP['toe'+s]][a:b,1]+P[MAP['foot'+s]][a:b,1]; m=t<=np.quantile(t,.25); inv=Ro.from_rotvec(np.outer(-yaw[m],[0,1,0])); q=inv*Ro.from_quat(Q[m,ix('foot'+s)]); c=q.mean().inv(); e=c.as_rotvec(); c=Ro.from_rotvec([e[0],e[1]*.0,e[2]]); 
        Q[:,ix('foot'+s)]=(Ro.from_quat(Q[:,ix('foot'+s)])*c).as_quat(); Q[:,ix('toe'+s)]=Q[:,ix('foot'+s)]
    p=P['Hips'][a:b].copy(); leg=np.quantile(P['Hips'][:,1],.6)
    return dict(Q=Q,p=p,yaw=yaw,P={k:v[a:b] for k,v in P.items()},hs=leg)
def clean(c,frm,L,n,travel=False,bl=None):
    """cut frames frm..frm+L into n samples of a seamless loop"""
    bl=bl or max(3,L//5); Q=c['Q'];p=c['p'];y=c['yaw']; ym=(y[frm+L]-y[frm])/L if travel else 0; y0=y[frm:frm+L].mean()-(ym*(L-1)/2 if travel else 0)
    if not travel: y0=np.median(y[frm:frm+L])
    T=np.arange(n)/n*L; oQ=np.zeros((n,len(BN),4)); oP=np.zeros((n,3)); d=(p[frm+L]-p[frm])/L if travel else 0*p[0]; d=d*[1,0,1]
    def at(t):
        i=int(np.floor(t));f=t-i;i+=frm; qa,qb=Q[i],Q[i+1]; s=np.sign((qa*qb).sum(1,keepdims=True)); q=qa*(1-f)+qb*s*f; q/=np.linalg.norm(q,axis=1,keepdims=True); pos=p[i]*(1-f)+p[i+1]*f-d*(t); r=Ro.from_rotvec([0,-(y0+(ym*t if travel else 0)),0]); return (r*Ro.from_quat(q)).as_quat(),r.apply(pos)
    for k,t in enumerate(T):
        q,pp=at(t)
        if t>L-bl and frm+t-L>=0:
            w=(t-(L-bl))/bl; w=w*w*(3-2*w); q2,p2=at(t-L); s=np.sign((q*q2).sum(1,keepdims=True)); q=q*(1-w)+q2*s*w; q/=np.linalg.norm(q,axis=1,keepdims=True); pp=pp*(1-w)+p2*w
        oQ[k]=q;oP[k]=pp
    m=oP.mean(0); oP[:,0]-=m[0];oP[:,2]-=m[2]; oP[:,1]=oP[:,1]/c['hs']*HL*1.0-HL; oP[:,[0,2]]*=HL/c['hs']; sp=np.linalg.norm(d)*L*HL/c['hs'] if travel else 0
    return oQ,oP,sp
def cyc(c,lo,hi,step=3,a=0,b=None,sm=True):
    """the pair of moments that match best"""
    Q=c['Q'];n=len(Q);b=min(b or n,n); best=(9e9,0,0); K=[ix(k) for k in('legL','shinL','legR','shinR','armL','foreL','armR','foreR','chest','head')]; F=Ro.from_quat(Q[:,K].reshape(-1,4)).as_matrix()[:,:,1].reshape(n,-1); vel=np.gradient(F,axis=0)*8; G=np.hstack([F,vel])
    for i in range(max(a,12),b-lo-2,step):
        for L in range(lo,min(hi,b-i-3),max(1,step//2)):
            e=((G[i]-G[i+L])**2).sum()
            if e<best[0]: best=(e,i,L)
    return best
def fk(Q,p,Jj=J):
    X=np.zeros((len(BN),3)); R=Ro.from_quat(Q).as_matrix()
    for b in range(len(BN)): X[b]=Jj[b]+p if PA[b]<0 else X[PA[b]]+R[PA[b]]@(Jj[b]-Jj[PA[b]])
    return X,R
def ground(Q,P,Jj=J):
    """put the lowest foot point on the floor on average"""
    lo=[]
    for q,p in zip(Q,P):
        X,R=fk(q,p,Jj); l=9
        for s in 'L','R':
            b=ix('foot'+s)
            for o in([0,-Jj[b][1],-.05],[0,-Jj[b][1],.14]): l=min(l,(X[b]+R[b]@np.array(o))[1])
        lo.append(l)
    return np.array(lo)
def arm(q,p,s,hand,pole,palm=None,w=1.):
    """reach: put the hand at a place given from the chest, elbow towards pole"""
    X,R=fk(q,p); c=ix('chest'); C=R[c]; sh=X[ix('arm'+s)]; tgt=X[c]+C@np.array(hand); l1=np.linalg.norm(J[ix('fore'+s)]-J[ix('arm'+s)]); l2=np.linalg.norm(J[ix('hand'+s)]-J[ix('fore'+s)]); d=tgt-sh; L=min(np.linalg.norm(d),(l1+l2)*.995); d=d/np.linalg.norm(d); a=(l1*l1-l2*l2+L*L)/(2*L); h=np.sqrt(max(0,l1*l1-a*a)); e=C@np.array(pole,float); e-=d*(e@d); e/=np.linalg.norm(e); el=sh+d*a+e*h; wr=sh+d*L; q=q.copy()
    def frame(z,y):   # rest and wanted frames share: along, and elbow hinge
        z=z/np.linalg.norm(z); y=y-z*(y@z); y/=np.linalg.norm(y); return np.stack([np.cross(y,z),y,z],1)
    r1=J[ix('fore'+s)]-J[ix('arm'+s)]; r2=J[ix('hand'+s)]-J[ix('fore'+s)]; hr=np.cross(r1,r2); hw=np.cross(el-sh,wr-el)
    A=frame(el-sh,hw)@frame(r1,hr).T; B=frame(wr-el,hw)@frame(r2,hr).T; H=B
    if palm is not None:
        f0=r2/np.linalg.norm(r2); k=palm; H=frame(C@np.array(k[0],float),C@np.array(k[1],float))@frame(TL[ix('hand'+s)]-J[ix('hand'+s)],np.array([(-1 if s=='L' else 1)*.75,-.55,.1])*1.0).T
    for b,M in(('arm',A),('fore',B),('hand',H)):
        i=ix(b+s); q0=q[i]; q1=Ro.from_matrix(M).as_quat(); sg=np.sign(q0@q1) or 1; m=q0*sg*(1-w)+q1*w; q[i]=m/np.linalg.norm(m)
    return q
def tilt(q,k,ax,deg):
    r=Ro.from_euler(ax,deg,degrees=True); q=q.copy()
    for b in k: q[ix(b)]=(r*Ro.from_quat(q[ix(b)])).as_quat()
    return q
UP=['head']; TOP=['chest','neck','head','claL','claR','armL','armR','foreL','foreR','handL','handR']
OUT={}
def put(n,Q,P,stride=0,sec=1.):
    Q=Q.copy()
    for s in 'L','R':   # the shoulder blade follows the arm a little, as it does in life
        c=Ro.from_quat(Q[:,ix('chest')]); r=(c.inv()*Ro.from_quat(Q[:,ix('arm'+s)])).as_rotvec(); Q[:,ix('cla'+s)]=(c*Ro.from_rotvec(r*.20)).as_quat()
    g=ground(Q,P); P=P.copy(); 
    if n not in('sit',): P[:,1]-=np.median(g) if n!='run' else np.quantile(g,.12)
    OUT[n]=(Q,P,stride,sec); print(n,len(Q),'stride',round(stride,2),'sec',round(sec,2),'foot',np.round([g.min(),np.median(g),g.max()],3))
FP=60
def loco(f,lo,hi,n,name,**k):
    c=get(f,**k); e,i,L=cyc(c,lo,hi,1); Q,P,s=clean(c,i,L,n,True); print(f,'match',round(e,2),i,L); return Q,P,s,L/FP
Wk=loco('07_01',55,80,32,'walk'); put('walk',*Wk)
W2=loco('08_04',60,105,32,'walk2'); put('stroll',*W2)
Rn=loco('09_01',34,52,26,'run'); put('run',*Rn)
def idle(f,lo,hi,n,a=0,b=None):
    c=get(f,fps=30); e,i,L=cyc(c,lo,hi,4,a,b); print(f,len(c['Q']),'match',round(e,2),i,L); Q,P,_=clean(c,i,L,n,bl=20); return Q,P,0,L/30
St=idle('77_02',150,260,48); put('stand',*St)
Wt=idle('40_10',240,420,72,200,2600); put('wait',*Wt)
Wt2=idle('40_11',240,420,72,200,2600); put('wait2',*Wt2)
Tk=idle('18_08',150,300,64,60); put('talk',*Tk)
Ar=idle('18_10',150,300,64,60); put('argue',*Ar)
S=np.sin; pi2=2*np.pi
Q,P=St[0].copy(),St[1].copy(); n=len(Q)
def over(base,fn): return np.array([fn(base[0][k].copy(),base[1][k],k/len(base[0])) for k in range(len(base[0]))]),base[1],base[2],base[3]
put('phone',*over(St,lambda q,p,t:arm(arm(tilt(tilt(q,['head'],'x',26),['neck'],'x',8),p,'R',[-.045+.004*S(pi2*t*7),.02,.30],[-.7,-1,-.2],([.25,.75,.65],[.1,.6,-1])),p,'L',[.09,.0,.29],[.8,-1,-.1],([-.6,.5,.5],[-.1,.7,-.8]))))
put('type',*over(St,lambda q,p,t:arm(arm(tilt(q,['head'],'x',17+5*S(pi2*t)),p,'R',[-.11+.03*S(pi2*3*t),-.10+.012*S(pi2*17*t),.38],[-.8,-1,-.4],([.1,-.15,1],[0,-1,-.1])),p,'L',[.11+.02*S(pi2*2*t),-.10+.012*S(pi2*14*t+1),.38],[.8,-1,-.4],([-.1,-.15,1],[0,-1,-.1]))))
put('pull',*over(Wk,lambda q,p,t:arm(q,p,'R',[-.21,-.44,-.30],[-.3,.1,-1],([-.05,-1,-.35],[1,0,0]))))
put('carry',*over(Wk,lambda q,p,t:arm(arm(q,p,'R',[-.12,-.06,.32],[-1,-1,0],([.5,.1,.9],[0,1,0])),p,'L',[.12,-.06,.32],[1,-1,0],([-.5,.1,.9],[0,1,0]))))
put('offer',*over(W2,lambda q,p,t:arm(arm(tilt(q,['head','neck'],'x',-2),p,'R',[-.19,.56,.05],[-1,.2,-.1],([.35,1,0],[1,0,0])),p,'L',[.19,.56,.05],[1,.2,-.1],([-.35,1,0],[-1,0,0]))))
def sem(q,p,t):
    k=min(1,S(np.pi*t)**1.0*1.35); k=k*k*(3-2*k); q=tilt(tilt(q,TOP,'x',9*k),['head'],'x',16*k); a=arm(q,p,'R',[-.022,.10,.24],[-1,-.9,.1],([.12,1,.25],[1,0,.1]),k); return arm(a,p,'L',[.022,.10,.24],[1,-.9,.1],([-.12,1,.25],[-1,0,.1]),k)
put('sembah',*over(St,sem)); put('wave',*over(St,lambda q,p,t:arm(q,p,'R',[-.30+.09*S(pi2*4*t),.50,.12],[-1,-.6,0],([.12*S(pi2*4*t),1,.05],[0,0,1]))))
# sitting: the upper body of a person waiting, legs over a bench
def sit(q,p,t):
    R=lambda *a:Ro.from_euler('xyz',a,degrees=True)
    for s,e in(('L',1),('R',-1)):
        q[ix('leg'+s)]=(R(-84,8*e,0)*al(J[ix('shin'+s)]-J[ix('leg'+s)],np.array([0,-1,0]))).as_quat(); q[ix('shin'+s)]=(R(6,8*e,0)*al(J[ix('foot'+s)]-J[ix('shin'+s)],np.array([0,-1,0]))).as_quat(); q[ix('foot'+s)]=R(0,14*e,0).as_quat(); q[ix('toe'+s)]=q[ix('foot'+s)]
    q=tilt(q,['spine']+TOP,'x',7); q=tilt(q,['head'],'x',8); q[ix('hips')]=R(-6,0,0).as_quat(); q=arm(q,p,'R',[-.10,-.22,.30],[-1,-.8,-.4],([.55,-.1,.9],[0,-1,0])); return arm(q,p,'L',[.10,-.22,.32],[1,-.8,-.4],([-.55,-.1,.9],[0,-1,0]))
q=over((Wt[0],Wt[1]*0,0,Wt[3]),sit); put('sit',q[0],np.tile([0,-(HL-.555),0],(len(q[0]),1)),0,q[3])
names=list(OUT); st=[];rows=0;QQ=[];PP=[]
for k in names: st.append(rows); rows+=len(OUT[k][0]); QQ.append(OUT[k][0]);PP.append(OUT[k][1])
QQ=np.vstack(QQ);PP=np.vstack(PP); b=(np.round(QQ*32767).astype('<i2')).tobytes()+(np.round(PP/1.5*32767).clip(-32767,32767).astype('<i2')).tobytes()
open('/home/claude/nd/site/fig/clips.bin','wb').write(b); json.dump(dict(rows=rows,bones=BN,parents=PA,clips={k:[st[i],len(OUT[k][0]),round(OUT[k][2],3),round(OUT[k][3],3)] for i,k in enumerate(names)}),open('/home/claude/nd/site/fig/clips.json','w')); print(rows,len(b))
