import bpy,bmesh,json,numpy as np,sys,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R='repo/makehuman/data/targets/macrodetails/'
V=[];F=[];FG=[];g=''
for l in open('base.obj'):
    if l[:2]=='v ':V.append([float(x) for x in l.split()[1:4]])
    elif l[:2]=='g ':g=l.split()[1]
    elif l[:2]=='f ':F.append([int(x.split('/')[0])-1 for x in l.split()[1:]]);FG.append(g)
V=np.array(V);body=[f for f,q in zip(F,FG) if q=='body'];used=np.unique(np.concatenate([np.array(f) for f in body]))
sk=json.load(open('default.mhskel'));Wt=json.load(open('default_weights.mhw'))['weights']
def tgt(n):
    D=np.zeros_like(V)
    for l in open(R+n+'.target'):
        p=l.split()
        if len(p)==4 and p[0][0]!='#':D[int(p[0])]=[float(x) for x in p[1:]]
    return D
def shape(sex,age,w='averageweight',m='averagemuscle',baby=0):
    X=V+tgt(f'universal-{sex}-{age}-{m}-{w}')+tgt(f'asian-{sex}-{age}')
    if baby:X=X*(1-baby)+baby*(V+tgt(f'universal-{sex}-baby-{m}-{w}')+tgt(f'asian-{sex}-baby'))
    return X
names=list(sk['bones']);par={n:sk['bones'][n]['parent'] for n in names};order=[]
def add(n):
    if n in order:return
    if par[n]:add(par[n])
    order.append(n)
for n in names:add(n)
W=np.zeros((len(V),len(order)))
for b,ws in Wt.items():
    if b in order:
        for i,w in ws:W[i,order.index(b)]=w
s=W.sum(1);W[s==0,0]=1;W/=W.sum(1,keepdims=True)
J=lambda X,j:X[sk['joints'][j]].mean(0)
def aim(a,b):
    a=a/np.linalg.norm(a);b=np.array(b,float);b/=np.linalg.norm(b);v=np.cross(a,b);c=a@b
    if c<-.9999:return -np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
def rx(d):a=math.radians(d);c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(d):a=math.radians(d);c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(d):a=math.radians(d);c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def pose(X,P):
    """P: aims {bone prefix: world dir}, rots {bone: 3x3 local}. returns skin matrices"""
    G={};H={}
    for n in order:
        h=J(X,sk['bones'][n]['head']);t=J(X,sk['bones'][n]['tail']);p=par[n];Rp=G[p] if p else np.eye(3);Hp=(H[p]+Rp@(h-J(X,sk['bones'][p]['head']))) if p else h
        base=n.split('.')[0];side=n[-1] if '.' in n else '';key=base.rstrip('0123456789')+('.'+side if side else '');a=P['aim'].get(key)
        if a is not None:Rn=aim(t-h,a)
        else:Rn=Rp@P['rot'].get(n,np.eye(3))
        G[n]=Rn;H[n]=Hp
    return G,H
def reach(X,P):
    G,H=pose(X,P);f=P.get('reach',0)
    if f<=0:return P
    P={**P,'aim':dict(P['aim'])};Rh=G['head'];top=J(X,sk['bones']['head']['tail']);bot=J(X,sk['bones']['head']['head']);hh=np.linalg.norm(top-bot)
    for sd,sg in(('L',1),('R',-1)):
        S=H['upperarm01.'+sd];tg=H['head']+Rh@((top-bot)*.70+np.array([sg*.40*hh,0,-.30*hh]));l1=np.linalg.norm(J(X,sk['bones']['lowerarm01.'+sd]['head'])-J(X,sk['bones']['upperarm01.'+sd]['head']));l2=np.linalg.norm(J(X,sk['bones']['wrist.'+sd]['head'])-J(X,sk['bones']['lowerarm01.'+sd]['head']))
        d=tg-S;L=min(np.linalg.norm(d),(l1+l2)*.98);d/=np.linalg.norm(d);a=(l1*l1-l2*l2+L*L)/(2*L);h=math.sqrt(max(0,l1*l1-a*a));pole=np.array([sg*.75,.10,.75]);pole=pole-d*(pole@d);pole/=np.linalg.norm(pole);E=S+d*a+pole*h
        for k,v in(('upperarm.',E-S),('lowerarm.',S+d*L-E),('wrist.',Rh@np.array([-sg*.80,.12,-.42]))):P['aim'][k+sd]=norm(norm(P['aim'][k+sd])*(1-f)+norm(v)*f+1e-4)
    return P
def skin(X,G,H,Y=None,WW=None):
    Y=X if Y is None else Y;WW=W if WW is None else WW;o=np.zeros_like(Y)
    for i,n in enumerate(order):
        w=WW[:,i]
        if w.max()<=0:continue
        o+=w[:,None]*((Y-J(X,sk['bones'][n]['head']))@G[n].T+H[n])
    return o
norm=lambda v:np.array(v)/np.linalg.norm(v)
def lerpA(a,b,k):
    k_=(set(a)|set(b))-{'_'};return {n:norm(norm(a[n])*(1-k)+norm(b[n])*k+1e-4) for n in k_}
IDLE={'upperarm.L':(.17,-.98,-.05),'lowerarm.L':(.07,-.97,.20),'wrist.L':(-.02,-.97,.24),'upperarm.R':(-.17,-.98,-.05),'lowerarm.R':(-.07,-.97,.20),'wrist.R':(.02,-.97,.24),'upperleg.L':(.04,-1,.02),'lowerleg.L':(.03,-1,-.05),'upperleg.R':(-.06,-1,.03),'lowerleg.R':(-.03,-1,-.04)}
HIP={**IDLE,'upperarm.L':(.62,-.74,-.28),'lowerarm.L':(-.72,-.58,.36),'wrist.L':(-.72,-.45,.5)}
SHADE={**IDLE,'upperarm.R':(-.66,.08,.62),'lowerarm.R':(.72,.60,.22),'wrist.R':(.93,.10,.28)}
FL={'_':1,**IDLE,'upperarm.L':(.62,.42,.62),'lowerarm.L':(-.52,.74,-.38),'wrist.L':(-.74,.10,-.62),'upperarm.R':(-.62,.42,.62),'lowerarm.R':(.52,.74,-.38),'wrist.R':(.74,.10,-.62),'upperleg.L':(.12,-.86,.46),'lowerleg.L':(.05,-.88,-.42),'upperleg.R':(-.12,-.88,.42),'lowerleg.R':(-.05,-.90,-.40)}
def rots(b,tw=0,hd=0):
    return {'spine05':rx(b*.3),'spine04':rx(b*.3),'spine03':rx(b*.3)@ry(tw),'spine02':rx(b*.2),'neck01':rx(b*.45),'neck02':rx(b*.3)@ry(hd),'head':rx(b*.2)@ry(hd)}
B2=lambda X:np.stack([X[:,0],-X[:,2],X[:,1]],1)/10   # MH -> Blender metres
U2=lambda X:np.stack([X[:,0],X[:,2],-X[:,1]],1)*10
def mk(name,v,f):
    m=bpy.data.meshes.new(name);m.from_pydata([tuple(x) for x in v],[],[tuple(q) for q in f]);m.update();o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);return o
def co(o):
    dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);m=e.to_mesh();a=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',a);f=[tuple(p.vertices) for p in m.polygons];e.to_mesh_clear();return a.reshape(-1,3),f
def tube(rings,seg):
    v=[];f=[]
    for c in rings:v+=list(c)
    for i in range(len(rings)-1):
        for j in range(seg):f.append((i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j))
    return np.array(v),f
def section(P,z,seg,off,c=None):
    """outline of body near height z as a ring of radii"""
    q=P[abs(P[:,2]-z)<.03];c=q[:,:2].mean(0) if c is None else c;a=np.arange(seg)/seg*2*np.pi;d=np.stack([np.cos(a),np.sin(a)],1);r=((q[:,:2]-c)@d.T).max(0);r=np.maximum.reduce([np.roll(r,k) for k in(-1,0,1)]);return np.concatenate([c+d*(r+off)[:,None],np.full((seg,1),z)],1)
def sim(o,pin,col,frames=45,wind=2.2,stiff=6,press=None):
    vg=o.vertex_groups.new(name='pin');[vg.add([i],float(w),'REPLACE') for i,w in enumerate(pin) if w>0]
    c=o.modifiers.new('c','CLOTH');s=c.settings;s.quality=8;s.mass=.22;s.tension_stiffness=s.compression_stiffness=18;s.shear_stiffness=6;s.bending_stiffness=.35;s.air_damping=1.6;s.vertex_group_mass='pin';c.collision_settings.distance_min=.006;c.collision_settings.collision_quality=3;c.collision_settings.use_self_collision=False;c.point_cache.frame_start=1;c.point_cache.frame_end=frames
    sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=frames
    for fr in range(1,frames+1):sc.frame_set(fr)
    v,f=co(o);return v,f
def person(name,X,idle,kit,seed=0,bend=(0,0,0)):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;rng=np.random.default_rng(seed)
    P0={'aim':idle,'rot':rots(*bend)};G,H=pose(X,P0);A=skin(X,G,H);lo=A[used][:,1].min();idx=-np.ones(len(V),int);idx[used]=np.arange(len(used));bf=[tuple(idx[f]) for f in body];Ab=B2(A[used]);Ab[:,2]-=lo/10;ht=Ab[:,2].max();bo=mk('body',Ab,bf);cm=bo.modifiers.new('col','COLLISION');bo.collision.thickness_outer=.008;bo.collision.cloth_friction=12
    w=sc.world or bpy.data.worlds.new('w');sc.world=w;bpy.ops.object.effector_add(type='WIND',location=(0,-3,1),rotation=(-math.pi/2,0,0));wd=bpy.context.object;wd.field.strength=kit.get('wind',55);wd.field.noise=2.5;wd.field.seed=seed+1
    dom=np.argmax(W[used],1);nm=[order[i] for i in dom];parts=[(Ab,bf)];k=ht/1.65;gar=[]
    tors=np.array([n.startswith(('spine','breast','pelvis','root','clavicle','shoulder','upperleg')) for n in nm])
    arm=np.array([n.startswith(('upperarm','lowerarm','wrist','metacarpal','finger')) for n in nm]);T=Ab[tors]
    hipz=.52*ht;waist=.60*ht
    legs=Ab[~arm]
    if 'skirt' in kit:
        L,fl,off=kit['skirt'];seg=96;zs=np.linspace(waist,ht*L,34);c=legs[abs(legs[:,2]-waist)<.03][:,:2].mean(0);rr=[]
        hipR=section(legs,hipz,seg,.012,c)[:,:2]-c;wa=section(legs,waist,seg,.006,c)[:,:2]-c
        for i,z in enumerate(zs):
            u=min(1,(waist-z)/(waist-hipz));r=wa*(1-u)+hipR*u;v=max(0,(hipz-z)/(hipz-zs[-1]));r=r*(1+v*fl)*(1+.035*v*np.sin(np.arange(seg)/seg*2*np.pi*kit.get('folds',9)+seed))[:,None];rr.append(np.concatenate([c+r,np.full((seg,1),z)],1))
        v,f=tube(rr,seg);o=mk('skirt',v,f);pin=np.zeros(len(v));pin[:seg*2]=1;gar.append((o,pin,'legs'))
    Wb=W[used];extra=[]
    armb=[i for i,n in enumerate(order) if n.startswith(('upperarm','lowerarm','wrist','metacarpal','finger'))];legL=[i for i,n in enumerate(order) if n.endswith('.L') and n.startswith(('upperleg','lowerleg'))];legR=[i for i,n in enumerate(order) if n.endswith('.R') and n.startswith(('upperleg','lowerleg'))]
    nrm=(lambda bm:(bm.from_mesh(bo.data),bm.normal_update(),np.array([x.normal[:] for x in bm.verts]))[2])(bmesh.new())
    def pick(sel,P=None):
        ff=[q for q in bf if sel[list(q)].all()];ui=np.unique(np.concatenate([np.array(q) for q in ff]));mp=-np.ones(len(Ab),int);mp[ui]=np.arange(len(ui));return ui,[tuple(mp[list(q)]) for q in ff]
    def relax(v,f,n,keep=None):
        nb=[set() for _ in v]
        for q in f:
            for a in range(len(q)):nb[q[a]].add(q[a-1]);nb[q[a-1]].add(q[a])
        nb=[list(x) for x in nb]
        for _ in range(n):v=np.array([.5*v[i]+.5*v[nb[i]].mean(0) if nb[i] else v[i] for i in range(len(v))])
        return v
    def hull(P,v,off):
        """push verts out to the convex outline of the body slice at their height"""
        zs=np.arange(P[:,2].min(),P[:,2].max()+.02,.02);seg=72;an=np.arange(seg)/seg*2*np.pi;d=np.stack([np.cos(an),np.sin(an)],1);S=[];C=[]
        for z in zs:
            q=P[abs(P[:,2]-z)<.025][:,:2]
            if len(q)<6:S.append(S[-1] if S else np.full(seg,.1));C.append(C[-1] if C else P[:,:2].mean(0));continue
            c=(q.max(0)+q.min(0))/2;sup=((q-c)@d.T).max(0);dd=np.cos(an[:,None]-an[None]);r=np.min(np.where(dd>.05,sup[None]/np.maximum(dd,.05),9),1);S.append(r);C.append(c)
        S=np.array(S);C=np.array(C)
        for _ in range(3):S[1:-1]=(S[:-2]+2*S[1:-1]+S[2:])/4;C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4
        o=v.copy();iz=np.clip((v[:,2]-zs[0])/.02,0,len(zs)-1.001);i0=iz.astype(int);fz=iz-i0;c=C[i0]*(1-fz)[:,None]+C[i0+1]*fz[:,None];rel=v[:,:2]-c;th=np.arctan2(rel[:,1],rel[:,0])%(2*np.pi);ia=th/(2*np.pi)*seg;a0=ia.astype(int)%seg;fa=ia-ia.astype(int);g=lambda k:S[k,a0]*(1-fa)+S[k,(a0+1)%seg]*fa;r=g(i0)*(1-fz)+g(i0+1)*fz
        r=r*1.0+off(v,th);o[:,:2]=c+np.stack([np.cos(th),np.sin(th)],1)*r[:,None];return o
    if 'trous' in kit or 'shorts' in kit:
        zmin=kit.get('trous',kit.get('shorts'))*ht;sel=np.array([n.startswith(('upperleg','lowerleg','pelvis','root','spine05','spine04')) for n in nm])&(Ab[:,2]>zmin)&(Ab[:,2]<waist+.03);ui,ff=pick(sel);v=Ab[ui].copy();cr=.475*ht;fl_=np.clip((cr-v[:,2])/(cr-zmin),0,1)
        for sg in(1,-1):
            m=(v[:,0]*sg>0)&(v[:,2]<cr+.01);P=Ab[sel&(Ab[:,0]*sg>0)&(Ab[:,2]<cr+.06)];w_=hull(P,v[m],lambda q,t:k*(.014+.040*np.clip((cr-q[:,2])/(cr-zmin),0,1)**.8)*(1+.16*np.sin(3*t+q[:,2]*17+seed)));w_[:,0]=np.where(w_[:,0]*sg<.004,.004*sg,w_[:,0]);v[m]=w_
        m=v[:,2]>=cr+.01;P=Ab[sel&(Ab[:,2]>cr-.02)];v[m]=hull(P,v[m],lambda q,t:.012*k+0*t);v=relax(v,ff,4);ww=Wb[ui].copy();extra.append((v,ff,ww,'x'))
    if 'shirt' in kit:
        zb,sl,loose=kit['shirt'];sel=np.array([n.startswith(('spine','breast','clavicle','shoulder','pelvis','root','upperleg')) for n in nm])&(Ab[:,2]>zb*ht)&(Ab[:,2]<ht*.865);ua=np.array([n.startswith('upperarm') and (sl>=1) for n in nm])
        E1=J(X,sk['bones']['lowerarm01.L']['head']);A1=J(X,sk['bones']['upperarm01.L']['head'])
        if sl>1:ua|=np.array([n.startswith('lowerarm') for n in nm])
        else:
            for sd in 'LR':
                a_=J(X,sk['bones']['upperarm01.'+sd]['head']);b_=J(X,sk['bones']['lowerarm01.'+sd]['head']);t_=((V_:=X[used])-a_)@(b_-a_)/((b_-a_)@(b_-a_));ua&=~((t_>kit.get('sleeve',.68))&np.array([n.endswith('.'+sd) for n in nm]))
        ui,ff=pick(sel|ua);v=Ab[ui].copy();isa=ua[ui];wa_=Wb[ui][:,armb].sum(1);Pt=Ab[sel];h=hull(Pt,v,lambda q,t:k*(.010+loose*np.clip((ht*.76-q[:,2])/(ht*(.76-zb)),0,1)**.8*(1+.30*np.sin(4*t+q[:,2]*9+seed)+.18*np.sin(9*t-q[:,2]*21))))
        mix=np.clip((ht*.79-v[:,2])/(ht*.07),0,1)*(1-np.clip(wa_*1.6,0,1));base=v+nrm[ui]*(.012*k);sleeve=v+nrm[ui]*(k*np.where(isa,.020+.012*np.sin(v[:,2]*38+seed),.012))[:,None];v=np.where(isa[:,None],sleeve,base*(1-mix[:,None])+h*mix[:,None]);v=relax(v,ff,5);ww=Wb[ui].copy();lowt=(~isa)&(v[:,2]<ht*.74);mv=ww[:,armb].sum(1)*lowt
        for j in armb:ww[lowt,j]=0
        ww[:,order.index('spine02')]+=mv
        for side,oth in((legL,legR),):  # a hem hangs from the hips, it does not follow each leg
            sm=ww[:,side+oth].sum(1);keep=.35;ww[:,side+oth]*=keep;ww[:,order.index('root')]+=sm*(1-keep)
        extra.append((v,ff,ww,'x'))
    if 'hair' in kit:
        th,back=kit['hair'];hz=np.array([n.startswith('head') for n in nm]);H_=Ab[hz];t_=H_[:,2].max();c=H_[H_[:,2]>t_-.09][:,:2].mean(0);y=Ab[:,1]-c[1];sel=hz&(Ab[:,2]>t_-np.where(y<-.035*k,.052,np.where(y<.02,.10,back))*k);ui,ff=pick(sel);v=Ab[ui];e=np.clip((v[:,2]-(t_-.13*k))/(.09*k),.25,1);v=v+nrm[ui]*(k*th*e*(1+.35*np.sin(v[:,0]*90+seed)*np.sin(v[:,1]*70+seed*2)))[:,None];ww=np.zeros((len(ui),len(order)));ww[:,order.index('head')]=1;extra.append((v,ff,ww,'hair'))
    if 'veil' in kit:
        zb=kit['veil'];seg=96;hd=Ab[np.array([n.startswith(('head','jaw','oculi','orbic','oris','levator','temporalis','risorius','special','eye','tongue')) for n in nm])];cx=hd[:,:2].mean(0);top=hd[:,2].max();rr=[];zs=np.concatenate([top+.012-np.array([0,.004,.014,.03,.052])*1.0,np.linspace(top-.08,zb*ht,34)]);rh=section(hd,top-.10,seg,.016,cx)[:,:2]-cx;sh=section(Ab[~arm|(Ab[:,2]>.78*ht)],.80*ht,seg,.03,cx)[:,:2]-cx
        for i,z in enumerate(zs):
            if i<5:r=rh*[.05,.36,.62,.82,.95][i]
            else:
                u=np.clip((top-.17*k-z)/(top-.17*k-.80*ht),0,1);u=u*u*(3-2*u);r=rh*(1-u)+sh*u;d=max(0,.80*ht-z);r=r*(1+.30*d)*(1+.05*u*np.sin(np.arange(seg)/seg*2*np.pi*11+seed))[:,None]
            rr.append(np.concatenate([cx+r,np.full((seg,1),z)],1))
        v,f=tube(rr,seg);dd=np.clip((.80*ht-v[:,2])/(.80*ht-zb*ht),0,1);v[:,1]+=.10*dd**1.5*k;v[:,0]+=.05*dd**1.5*k;v[:,2]+=.03*dd*np.sin(np.arctan2(v[:,1]-cx[1],v[:,0]-cx[0])*3+seed)*k;VE=(v,f)
    for o,p,_ in gar:
        fr=kit.get('frames',50);v,f=sim(o,p,bo,fr);v=np.nan_to_num(v);parts.append((v,f));o.modifiers.clear();o.data.vertices.foreach_set('co',v.ravel());o.data.update();o.modifiers.new('c2','COLLISION')
    for q in extra:parts.append(q[:2])
    if 'veil' in kit:parts.append(VE)
    if 'cap' in kit:
        hd=Ab[np.array([n.startswith('head') for n in nm])];top=hd[:,2].max();c=hd[hd[:,2]>top-.09][:,:2].mean(0);seg=48;ra=section(hd,top-.065,seg,.008,c)[:,:2]-c;rr=[np.concatenate([c+ra*q,np.full((seg,1),top-.065+z)],1) for q,z in((1.02,-.040),(1.0,.010),(.955,.046),(.89,.052),(.02,.049))];parts.append(tube(rr,seg))
    # rest-space copy so every garment can follow new poses
    tree=BVHTree.FromPolygons([tuple(x) for x in Ab],bf);fr=[]
    allv=np.concatenate([p[0] for p in parts]);Wa=np.zeros((len(allv),len(order)));Wa[:len(Ab)]=W[used];lim=np.concatenate([np.full(len(p[0]),i) for i,p in enumerate(parts)])
    kinds=['body']+[g_[2] for g_ in gar]+[q[3] for q in extra]+(['head'] if 'veil' in kit else [])+(['cap'] if 'cap' in kit else [])
    hi=order.index('head');st=np.cumsum([0]+[len(p[0]) for p in parts])
    for i in range(len(Ab),len(allv)):
        kd=kinds[lim[i]]
        if kd in('x','hair'):q=extra[lim[i]-1-len(gar)];Wa[i]=q[2][i-st[lim[i]]];continue
        if kd=='cap':Wa[i,hi]=1;continue
        loc,_,fi,_=tree.find_nearest(Vector(allv[i]));vs=bf[fi];d=1/(np.linalg.norm(Ab[list(vs)]-allv[i],axis=1)+1e-4);ww=(W[used][list(vs)]*d[:,None]).sum(0);ww/=ww.sum()
        if kd in('legs','head'):
            for b in range(len(order)):
                if order[b].startswith(('upperarm','lowerarm','wrist','metacarpal','finger')) and ww[b]>0:ww[order.index('spine02')]+=ww[b];ww[b]=0
        if kd=='legs':
            z=allv[i,2];q=.5+.5*np.tanh(allv[i,0]/.10);L=[order.index('upperleg01.L'),order.index('upperleg01.R'),order.index('lowerleg01.L'),order.index('lowerleg01.R'),order.index('root')];kn=np.clip((.30*ht-z)/(.12*ht)+.5,0,1);hp=np.clip((waist-z)/(.12*ht),0,1);ww[:]=0;ww[L[4]]=1-hp;ww[L[0]]=hp*q*(1-kn);ww[L[1]]=hp*(1-q)*(1-kn);ww[L[2]]=hp*q*kn;ww[L[3]]=hp*(1-q)*kn
        Wa[i]=ww
    # smooth garment weights a little
    off=0;faces=[]
    for pi_,(v,f) in enumerate(parts):
        if off and kinds[pi_] not in('hair','cap'):
            nb=[[] for _ in v];
            for q in f:
                for a in range(len(q)):nb[q[a]].append(q[a-1]);nb[q[a-1]].append(q[a])
            for _ in range(3):Wa[off:off+len(v)]=np.array([(Wa[off+i]+Wa[off+np.array(n)].mean(0))/2 if n else Wa[off+i] for i,n in enumerate(nb)])
        faces+=[tuple(x+off for x in q) for q in f];off+=len(v)
    U=U2(allv);U[:,1]+=lo
    M=[(G[n],H[n]) for n in order]
    def rep(P):
        G2,H2=pose(X,reach(X,P));o=np.zeros_like(U)
        for i,n in enumerate(order):
            ww=Wa[:,i]
            if ww.max()<=0:continue
            D=G2[n]@G[n].T;o+=ww[:,None]*((U-H[n])@D.T+H2[n])
        o[:,1]-=o[:len(Ab),1].min();return o/10
    fl=np.zeros(len(allv))
    for i,kd in enumerate(kinds):
        m=lim==i
        if kd in('legs','head'):z=allv[m,2];fl[m]=np.clip((z.max()-z)/(z.max()-z.min())-.25,0,1)*(1 if kd=='legs' else .9)
        elif kd=='x':z=allv[m,2];fl[m]=.22*np.clip((z.max()-z)/(z.max()-z.min()),0,1)
    return rep,faces,fl,ht,(allv,Ab)
def seq(a,b,ks,ba=(0,0,0),bb=(0,0,0)):
    return [{'aim':lerpA(a,b,k),'rot':rots(*[x*(1-k)+y*k for x,y in zip(ba,bb)]),'reach':k if b.get('_') else 0} for k in ks]
