import numpy as np, json, glob, os, functools
D='/home/claude/as/mh/makehuman-master/makehuman/data/'; A='/home/claude/as/base/'
def obj(f):
    v=[];t=[];F=[];FT=[];G=[];g='';names=[]
    for l in open(f,encoding='utf8',errors='replace'):
        p=l.split()
        if not p: continue
        if p[0]=='v': v.append([float(x) for x in p[1:4]])
        elif p[0]=='vt': t.append([float(p[1]),float(p[2])])
        elif p[0]=='g': g=p[1] if len(p)>1 else ''
        elif p[0]=='f':
            q=[x.split('/') for x in p[1:]]; a=[int(x[0])-1 for x in q]; b=[int(x[1])-1 if len(x)>1 and x[1] else 0 for x in q]
            F.append(a);FT.append(b);G.append(g)
    return np.array(v),np.array(t) if t else np.zeros((1,2)),F,FT,G
V0,UV,FQ,FT,FG=obj(D+'3dobjs/base.obj'); FG=np.array(FG)
@functools.lru_cache(None)
def target(n):
    i=[];d=[]
    for l in open(D+'targets/'+n+'.target',encoding='utf8',errors='replace'):
        if l[0]=='#' or not l.strip(): continue
        p=l.split(); i.append(int(p[0])); d.append([float(x) for x in p[1:4]])
    return np.array(i,int),np.array(d).reshape(-1,3)
def add(V,n,w):
    i,d=target(n)
    if len(i): V[i]+=d*w
def body(sex,age=0.,race=dict(asian=.7,african=.15,caucasian=.15),muscle=0.,weight=0.,height=0.,face={},ideal=.5,child=0.):
    """age 0 young..1 old; muscle, weight, height -1..1"""
    V=V0.copy(); ages=[('young',(1-age)*(1-child)),('old',age*(1-child)),('child',child)]
    mus=[('averagemuscle',1-abs(muscle)),('maxmuscle' if muscle>0 else 'minmuscle',abs(muscle))]; wei=[('averageweight',1-abs(weight)),('maxweight' if weight>0 else 'minweight',abs(weight))]
    for a,wa in ages:
        if wa<=0: continue
        for r,wr in race.items(): add(V,f'macrodetails/{r}-{sex}-{a}',wa*wr)
        for m,wm in mus:
            for w,ww in wei:
                k=wa*wm*ww
                if k<=0: continue
                add(V,f'macrodetails/universal-{sex}-{a}-{m}-{w}',k)
                if height: add(V,f'macrodetails/height/{sex}-{a}-{m}-{w}-{"max" if height>0 else "min"}height',k*abs(height))
                if ideal: add(V,f'macrodetails/proportions/{sex}-{a}-{m}-{w}-idealproportions',k*ideal)
    for n,w in face.items():
        for s in (['l-','r-'] if '/*' in n else ['']): add(V,n.replace('*',s) if s else n,w)
    return V
RIG=json.load(open(D+'rigs/default.mhskel')); WT=json.load(open(D+'rigs/default_weights.mhw'))['weights']
def joints(V): return {k:V[i].mean(0) for k,i in RIG['joints'].items()}
def head(b,J): return J[RIG['bones'][b]['head']]
def tail(b,J): return J[RIG['bones'][b]['tail']]
# our skeleton
BN=['hips','spine','chest','neck','head','claL','armL','foreL','handL','claR','armR','foreR','handR','legL','shinL','footL','toeL','legR','shinR','footR','toeR','bag']
PA=[-1,0,1,2,3,2,5,6,7,2,9,10,11,0,13,14,15,0,17,18,19,-1]
SRC={'hips':'root','spine':'spine04','chest':'spine02','neck':'neck01','head':'head'}
for s,q in(('L','.L'),('R','.R')): SRC.update({'cla'+s:'clavicle'+q,'arm'+s:'upperarm01'+q,'fore'+s:'lowerarm01'+q,'hand'+s:'wrist'+q,'leg'+s:'upperleg01'+q,'shin'+s:'lowerleg01'+q,'foot'+s:'foot'+q,'toe'+s:'toe1-1'+q})
def owner(b):
    inv={v:k for k,v in SRC.items()}
    if b.startswith('toe'): return 'toe'+b[-1]
    if b.startswith('pelvis'): return 'hips'
    while b not in inv: b=RIG['bones'][b]['parent']
    return inv[b]
NV=len(V0); W=np.zeros((NV,len(BN)))
for b,l in WT.items():
    j=BN.index(owner(b))
    for i,w in l: W[i,j]+=w
s=W.sum(1); bad=s<1e-6; W[~bad]/=s[~bad][:,None]; W[bad,0]=1
FW={}   # full-rig weights for the finger curl
for b,l in WT.items():
    if b.startswith('finger') or b.startswith('metac') or b.startswith('wrist'): FW[b]=l
def rot(ax,a):
    ax=ax/np.linalg.norm(ax); x,y,z=ax; c,s=np.cos(a),np.sin(a); K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); return np.eye(3)*c+s*K+(1-c)*np.outer(ax,ax)
def curl(V,amt=.32):
    """relax the fingers: natural bend, thumb a little in"""
    J=joints(V); O=V.copy()
    for s in '.L','.R':
        M={}
        palm=np.cross(head('finger5-1'+s,J)-head('wrist'+s,J),head('finger2-1'+s,J)-head('wrist'+s,J))*(1 if s=='.L' else -1)   # palm normal
        for f in range(1,6):
            R=np.eye(3);t=np.zeros(3)
            for k in range(1,4):
                b=f'finger{f}-{k}{s}'; h=head(b,J); d=tail(b,J)-h; ax=np.cross(d,palm)
                if f==1: a=amt*[.25,.35,.5][k-1]
                else: a=amt*[.8,1.15,.75][k-1]*(1+.13*(f-2))
                Q=rot(ax,a); Rw=R@Q; h2=R@h+t; t=h2-Rw@h; R=Rw; M[b]=(R,t)
        acc=np.zeros_like(V);tot=np.zeros(NV)
        for b,l in FW.items():
            if not b.endswith(s): continue
            i=np.array([x[0] for x in l]);w=np.array([x[1] for x in l]); R,t=M.get(b,(np.eye(3),np.zeros(3)))
            acc[i]+=w[:,None]*(V[i]@R.T+t); tot[i]+=w
        m=tot>0; O[m]=acc[m]+V[m]*(1-tot[m])[:,None]
    return O
class Clo:
    def __init__(s,f):
        s.dir=os.path.dirname(f)+'/'; s.ref=[];s.w=[];s.off=[];s.sc={};s.dele=np.zeros(NV,bool); mode=0; s.mat=None
        for l in open(f,encoding='utf8',errors='replace'):
            p=l.split()
            if not p or p[0][0]=='#': continue
            if p[0]=='verts': mode=1; continue
            if p[0]=='delete_verts': mode=2; continue
            if mode==1 and p[0].lstrip('-').isdigit():
                if len(p)==1: i=int(p[0]); s.ref.append([i,i,i]);s.w.append([1,0,0]);s.off.append([0,0,0])
                else: s.ref.append([int(x) for x in p[:3]]);s.w.append([float(x) for x in p[3:6]]);s.off.append([float(x) for x in p[6:9]] if len(p)>8 else [0,0,0])
                continue
            if mode==2 and p[0].isdigit():
                k=0
                while k<len(p):
                    if k+2<len(p) and p[k+1]=='-': s.dele[int(p[k]):int(p[k+2])+1]=1;k+=3
                    else: s.dele[int(p[k])]=1;k+=1
                continue
            if p[0]=='obj_file': s.obj=p[1]
            elif p[0] in('x_scale','y_scale','z_scale'): s.sc[p[0][0]]=(int(p[1]),int(p[2]),float(p[3]))
            elif p[0]=='material': s.mat=p[1]
        s.ref=np.array(s.ref);s.w=np.array(s.w);s.off=np.array(s.off); _,s.uv,s.F,s.FT,_=obj(s.dir+s.obj)
    def fit(s,V):
        k=np.array([abs(V[a][i]-V[b][i])/d if (c:=s.sc.get(ax)) and (a:=c[0]) is not None and (b:=c[1]) is not None and (d:=c[2]) else 1. for i,ax in enumerate('xyz')])
        return (V[s.ref]*s.w[...,None]).sum(1)+s.off*k
    def weights(s): 
        w=(W[s.ref]*s.w[...,None]).sum(1); w=np.clip(w,0,None); return w/w.sum(1,keepdims=True)
