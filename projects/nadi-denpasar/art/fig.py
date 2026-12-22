import mh,numpy as np,cv2,glob,json,struct,sys,os
from cloth import *
from collections import defaultdict
SC=.1; N=2048
R=dict(top=(0,0,1024,1024),bot=(1024,0,1024,1024),head=(0,1024,640,1024),hair=(640,1024,768,768),body=(1408,1024,640,640),shoe=(1408,1664,384,384),eye=(1792,1664,128,128),brow=(1792,1792,256,128),lash=(1792,1920,256,128),acc=(640,1792,768,256))
KIND=dict(head=0,body=0,top=1,bot=2,hair=3,shoe=4,eye=5,brow=6,lash=6,acc=7)
HB=(.695,.985,.325,.835)   # the head's rectangle in the skin's own uv
def rd(f,flag=-1): return cv2.imread(f,flag)[...,[2,1,0]+([3] if flag==-1 and cv2.imread(f,-1).ndim==3 and cv2.imread(f,-1).shape[2]==4 else [])].astype(np.float32)
def sub(v,w,F,uv,FT):
    """one Catmull-Clark step: rounder cloth"""
    v=np.asarray(v,float);n=len(v);fp=[];fw=[];E={};EF=defaultdict(list);tu=[tuple(x) for x in np.asarray(uv,float)];TU={};NF=[];NT=[]
    fp=np.array([v[f].mean(0) for f in F]);fw=np.array([w[f].mean(0) for f in F])
    for k,f in enumerate(F):
        for i in range(len(f)): EF[tuple(sorted((f[i],f[(i+1)%len(f)])))].append(k)
    el=list(EF);ei={e:i for i,e in enumerate(el)}; ea=np.array(el); mid=(v[ea[:,0]]+v[ea[:,1]])/2; wm=(w[ea[:,0]]+w[ea[:,1]])/2; bd=np.array([len(EF[e])!=2 for e in el]); ep=mid.copy()
    for i,e in enumerate(el):
        if not bd[i]: a,b=EF[e]; ep[i]=(mid[i]*2+fp[a]+fp[b])/4
    nf=np.zeros(n);sf=np.zeros((n,3))
    for k,f in enumerate(F): sf[f]+=fp[k];nf[f]+=1
    ne=np.zeros(n);se=np.zeros((n,3)); np.add.at(se,ea[:,0],mid);np.add.at(se,ea[:,1],mid);np.add.at(ne,ea[:,0],1);np.add.at(ne,ea[:,1],1)
    nb=np.zeros(n);sb=np.zeros((n,3)); np.add.at(sb,ea[bd,0],mid[bd]);np.add.at(sb,ea[bd,1],mid[bd]);np.add.at(nb,ea[bd,0],1);np.add.at(nb,ea[bd,1],1)
    N=np.maximum(ne,1)[:,None]; vp=(sf/np.maximum(nf,1)[:,None]+2*se/N+(N-3)*v)/N; vp=np.where((nb>0)[:,None],np.where((nb==2)[:,None],(sb+2*v)/4,v),vp); vp=np.where((ne==0)[:,None],v,vp)
    T=[tuple(x) for x in np.asarray(uv,float)]; ti={}
    def tt(p):
        p=(round(p[0],6),round(p[1],6))
        if p not in ti: ti[p]=len(ti)
        return ti[p]
    for k,(f,t) in enumerate(zip(F,FT)):
        m=len(f); q=[T[x] for x in t]; c=(sum(a[0] for a in q)/m,sum(a[1] for a in q)/m)
        for i in range(m):
            j=(i+1)%m;h=(i-1)%m; e1=n+ei[tuple(sorted((f[i],f[j])))]; e0=n+ei[tuple(sorted((f[h],f[i])))]; NF.append([f[i],e1,n+len(el)+k,e0]); NT.append([tt(q[i]),tt(((q[i][0]+q[j][0])/2,(q[i][1]+q[j][1])/2)),tt(c),tt(((q[i][0]+q[h][0])/2,(q[i][1]+q[h][1])/2))])
    return np.vstack([vp,ep,fp]),np.vstack([w,wm,fw]),NF,np.array(list(ti)),NT
class Fig:
    def __init__(s,V): s.V=V; s.J=mh.joints(V); s.P=[];s.U=[];s.K=[];s.W=[];s.T=[];s.n=0; s.nm=[]; s.atlas=np.zeros((N,N,4),np.float32); s.atlas[...,3]=255; s.nrm=np.zeros((N,N,3),np.float32)+[127.5,127.5,255]; s.hide=np.zeros(mh.NV,bool); s.drop={}
    def paste(s,k,img,nrm=None):
        x,y,w,h=R[k]; s.atlas[y:y+h,x:x+w,:img.shape[2]]=cv2.resize(img.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)
        if nrm is not None: s.nrm[y:y+h,x:x+w]=cv2.resize(nrm[...,:3].astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)
    def part(s,name,v,uv,F,FT,w,region,smooth=1,lod=9):
        """merge a mesh; region: name or function(face uv) -> name. uv: v up, 0..1"""
        # smooth normals on welded positions
        T=[];
        for f,t in zip(F,FT):
            for k in range(1,len(f)-1): T.append(((f[0],t[0]),(f[k],t[k]),(f[k+1],t[k+1])))
        if not T: return
        a=np.array([[c[0] for c in t] for t in T]); fn=np.cross(v[a[:,1]]-v[a[:,0]],v[a[:,2]]-v[a[:,0]]); vn=np.zeros_like(v)
        for k in range(3): np.add.at(vn,a[:,k],fn)
        vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12
        idx={}
        for t in T:
            tu=np.array([uv[c[1]] for c in t]); r=region(tu) if callable(region) else region; x,y,rw,rh=R[r]; o=[]
            for (vi,ti),q in zip(t,tu):
                key=(vi,ti,r)
                if key not in idx:
                    if r=='head': q=((q[0]-HB[0])/(HB[1]-HB[0]),(q[1]-HB[2])/(HB[3]-HB[2]))
                    uu=(x+1.5+np.clip(q[0],0,1)*(rw-3))/N; vv=(y+1.5+(1-np.clip(q[1],0,1))*(rh-3))/N
                    idx[key]=s.n; s.n+=1; s.P.append(v[vi]);s.nm.append(vn[vi]);s.U.append((uu,vv));s.K.append((KIND[r],lod));s.W.append(w[vi])
                o.append(idx[key])
            s.T.append(o)
    # ---- people
    def skin(s,sx,age,tone,dark=0.):
        T=mh.A+'skins/textures/'; ag='old' if age>.6 else 'middleage' if age>.3 else 'young'
        a=rd(f'{T}{ag}_lightskinned_{sx}_diffuse.png')[...,:3]; b=rd(f'{T}{ag}_darkskinned_{sx}_diffuse.png')[...,:3]; i=a*(1-dark)+b*dark; m=i[1100:1200,900:1100].reshape(-1,3).mean(0); i=i*(col(tone)/m)**.9
        H,W=i.shape[:2]; h=i[int((1-HB[3])*H):int((1-HB[2])*H),int(HB[0]*W):int(HB[1]*W)]
        s.paste('head',h); s.skinimg=i; s.tone=col(tone)
    def body(s):
        # only what shows; cloth-covered skin is neither in the mesh nor in the texture
        F=[];FT=[]
        for f,t,g in zip(mh.FQ,mh.FT,mh.FG):
            if g=='body' and not all(s.hide[f]): F.append(f);FT.append(t)
        reg=lambda q:'head' if q[:,0].min()>HB[0] and q[:,1].min()>HB[2] and q[:,1].max()<HB[3] else 'body'
        s.part('body',s.V,mh.UV,F,FT,mh.W,reg); im=s.skinimg; h,w=im.shape[:2]; m=np.zeros((h,w),np.uint8)
        for f,t in zip(F,FT): cv2.fillPoly(m,[np.array([(mh.UV[k][0]*w,(1-mh.UV[k][1])*h) for k in t],np.int32)],255)
        m=cv2.dilate(m,np.ones((13,13)))>0; b=np.where(m[...,None],im,s.tone); s.paste('body',b)
    def eyes(s,c='brown'):
        cl=mh.Clo(mh.D+'eyes/low-poly/low-poly.mhclo'); s.part('eye',cl.fit(s.V),cl.uv,cl.F,cl.FT,cl.weights(),'eye'); f=(glob.glob(mh.D+f'eyes/materials/{c}_eye.png')+glob.glob(mh.A+f'eyes/materials/{c}_eye.png'))[0]; s.paste('eye',rd(f)[...,:3])
    def brows(s,n,c,lash=1):
        for k,f in(('brow',f'eyebrows/eyebrow{n:03d}/eyebrow{n:03d}'),('lash',f'eyelashes/eyelashes{lash:02d}/eyelashes{lash:02d}')):
            cl=mh.Clo(mh.A+f+'.mhclo'); i=rd(mh.A+f+'.png'); i[...,:3]=col(c if k=='brow' else '#120d0b'); i[...,3]=np.clip(i[...,3]*1.5,0,255); s.part(k,cl.fit(s.V),cl.uv,cl.F,cl.FT,cl.weights(),k,lod=0); s.paste(k,i)
    def hair(s,n,c,keep=None,gain=1.):
        cl=mh.Clo(mh.A+f'hair/{n}/{n}.mhclo'); i=rd(glob.glob(mh.A+f'hair/{n}/*diffuse.png')[0]); al=i[...,3] if i.shape[2]==4 else np.full(i.shape[:2],255,np.float32); L=i[...,:3].mean(2); m=L[al>200].mean(); L=np.minimum((L/m)*.62+.38,1.5); L=np.where(L>1.15,1.15+(L-1.15)*.5,L); o=np.dstack([np.clip(col(c)*L[...,None]*gain,0,255),al])
        v=cl.fit(s.V); F,FT=cl.F,cl.FT
        if keep: q=[k for k,f in enumerate(F) if keep(v[f])]; F=[F[k] for k in q];FT=[FT[k] for k in q]
        rgb=o[...,:3]; g=al>60; blur=cv2.blur(rgb*g[...,None],(31,31)); bw=cv2.blur(g.astype(np.float32),(31,31)); o[...,:3]=np.where(g[...,None],rgb,np.where(bw[...,None]>.01,blur/np.maximum(bw,.01)[...,None],col(c)))
        s.part('hair',v,cl.uv,F,FT,cl.weights(),'hair'); s.paste('hair',o)
        # scalp under the hair takes the hair's colour
        from scipy.spatial import cKDTree; q=np.unique([x for f in F for x in f]); top=s.V[:13380,1].max(); d,_=cKDTree(v[q]).query(s.V[:13380]); near=(d<.13)&(s.V[:13380,1]>top-1.45)&~((s.V[:13380,2]>s.V[:13380,2][s.V[:13380,1]>top-1.2].max()-.42)&(s.V[:13380,1]<top-.52)); im=s.skinimg; h,w=im.shape[:2]; mk=np.zeros((h,w),np.float32)
        for fv,ft,g in zip(mh.FQ,mh.FT,mh.FG):
            if g=='body' and near[fv].all(): cv2.fillPoly(mk,[np.array([(mh.UV[k][0]*w,(1-mh.UV[k][1])*h) for k in ft],np.int32)],1.)
        mk=cv2.GaussianBlur(cv2.erode(mk,np.ones((5,5))),(0,0),7)[...,None]; s.skinimg=im*(1-mk)+col(c)*.62*mk; H=s.skinimg; s.paste('head',H[int((1-HB[3])*h):int((1-HB[2])*h),int(HB[0]*w):int(HB[1]*w)])
    # ---- clothes
    def split(s,cl,v,which):
        import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
        e=np.array([(f[i],f[i-1]) for f in cl.F for i in range(len(f))]); _,l=cc(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(v),)*2)); bot=l[np.argmin(v[:,1])]; ok=(l==bot) if which=='bot' else (l!=bot); q=[k for k,f in enumerate(cl.F) if ok[f[0]]]; return [cl.F[k] for k in q],[cl.FT[k] for k in q]
    def wear(s,which,suit,fab,off=0,inflate=0,ao=1.,cut=None,hide=True,keep=None):
        """fab: None keeps the garment's own picture; a function(orig rgb) or an rgb image replaces it"""
        d=mh.A+f'clothes/{suit}/'; cl=mh.Clo(glob.glob(d+'*.mhclo')[0]); v=cl.fit(s.V); F,FT=s.split(cl,v,which)
        if keep: q=[k for k,f in enumerate(F) if keep(v[f].mean(0))]; F=[F[k] for k in q];FT=[FT[k] for k in q]
        if inflate:
            vn=np.zeros_like(v)
            for f in F: n=np.cross(v[f[1]]-v[f[0]],v[f[-1]]-v[f[0]]); vn[f]+=n
            v=v+vn/(np.linalg.norm(vn,axis=1,keepdims=True)+1e-9)*inflate
        
        if which=='top' and len(F)<2600: vs,ws,Fs,us,Ts=sub(v,cl.weights(),F,cl.uv,FT); s.part(which,vs,us,Fs,Ts,ws,which)
        else: s.part(which,v,cl.uv,F,FT,cl.weights(),which)
        wa=s.J[mh.RIG['bones']['spine05']['head']][1]+.45
        b=s.V[:,1]; arm=(np.abs(s.V[:,0])>2.35); 
        if hide: s.hide|=cl.dele&((b>wa)|(arm&(b>-2)) if which=='top' else (b<=wa)&~(arm&(b>-.5)&(np.abs(s.V[:,0])>2.9)))
        g=lambda k:(glob.glob(d+f'*{k}.png')+[None])[0]; o=rd(g('diffuse'))[...,:3]; i=o if fab is None else fab(o) if callable(fab) else fab; i=cv2.resize(i.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA)
        if g('ao') and ao: a=cv2.resize(cv2.imread(g('ao'),0).astype(np.float32)/255,(1024,1024)); i=i*(1-ao+ao*a[...,None])
        s.paste(which,i,rd(g('normal'))[...,:3] if g('normal') else None)
    def shoes(s,n,tint=None):
        d=mh.A+f'clothes/{n}/'; cl=mh.Clo(d+n+'.mhclo'); s.part('shoe',cl.fit(s.V),cl.uv,cl.F,cl.FT,cl.weights(),'shoe'); s.hide|=cl.dele; i=rd(d+n+'_diffuse.png')[...,:3]
        if tint: i=np.clip(i.mean(2,keepdims=True)/i.mean()*col(tint)*.8+col(tint)*.2,0,255)
        s.paste('shoe',i)
    # ---- Balinese dress
    def tube(s,name,fab,y1,y0,off,hem=1.,region='bot',rect=(0,0,1,1),lift=None,ruf=0.,nu=48,nv=26,waistrow=0,thick=False):
        """a wrap round the hips and legs, cut from the body's own skirt shape. y1 top, y0 hem"""
        q=np.array(sorted({v for f,g in zip(mh.FQ,mh.FG) if g=='helper-skirt' for v in f})); P=s.V[q]; W=mh.W[q]; a=np.arctan2(P[:,0],P[:,2]); v=[];w=[];uv=[]
        for j in range(nv+1):
            for i in range(nu+1):
                t=(i/nu)*2*np.pi-np.pi; y=y1+(y0-y1)*j/nv + (lift(t,j/nv) if lift else 0); yy=min(y,P[:,1].max()-.02)
                da=np.abs((a-t+np.pi)%(2*np.pi)-np.pi); dd=(da*1.6)**2+((P[:,1]-yy)*.9)**2; k=np.argsort(dd)[:5]; ww=1/(dd[k]+1e-3); ww/=ww.sum(); p=(P[k]*ww[:,None]).sum(0); r=np.hypot(p[0],p[2]-.05)+off; f=j/nv; hs=1+(hem-1)*np.clip((yy-P[:,1].max()+1.6)/(y0-P[:,1].max()+1.6),0,1); r*=hs; r+=ruf*np.sin(t*9+f*2)*f*(.5+.5*np.cos(t*1.0))
                v.append([np.sin(t)*r*1.0,y,.05+np.cos(t)*r]); w.append((W[k]*ww[:,None]).sum(0)); uv.append([rect[0]+(rect[2]-rect[0])*i/nu,rect[3]+(rect[1]-rect[3])*f])
        v=np.array(v);w=np.array(w);uv=np.array(uv); F=[[j*(nu+1)+i,(j+1)*(nu+1)+i,(j+1)*(nu+1)+i+1,j*(nu+1)+i+1] for j in range(nv) for i in range(nu)]
        # normals must agree over the seam
        s.part(name,v,uv,F,F,w,region); return v
    def fold(s,y1,y0,x,wd,z,region='bot',rect=(0,0,1,1)):
        """the pleated end of the wrap that hangs in front"""
        nu,nv=10,16; q=np.array(sorted({v for f,g in zip(mh.FQ,mh.FG) if g=='helper-skirt' for v in f})); P=s.V[q];W=mh.W[q]; v=[];w=[];uv=[]
        for j in range(nv+1):
            for i in range(nu+1):
                f=j/nv;u=i/nu; y=y1+(y0-y1)*f; ww=wd*(.45+.55*f); X=x+(u-.5)*ww; m=(np.abs(P[:,1]-y)<.6)&(P[:,2]>0)&(np.abs(P[:,0]-X)<.5); zb=P[m,2].max() if m.any() else .9; v.append([X,y-(.25*abs(u-.5)*2*f),zb+z+.055*np.cos(u*np.pi*5)]); k=np.argmin(((P-v[-1])**2).sum(1)); g=W[k].copy(); g=.6*g+.4*W[np.argmin(((P-np.array([-v[-1][0],y,zb]))**2).sum(1))]; w.append(g); uv.append([rect[0]+(rect[2]-rect[0])*u,rect[3]+(rect[1]-rect[3])*f])
        F=[[j*(nu+1)+i,(j+1)*(nu+1)+i,(j+1)*(nu+1)+i+1,j*(nu+1)+i+1] for j in range(nv) for i in range(nu)]; s.part('fold',np.array(v),np.array(uv),F,F,np.array(w),region)
    def headring(s,y,n,extra=0):
        f=[i for f,g in zip(mh.FQ,mh.FG) if g=='body' for i in f]; q=np.unique(f); P=s.V[q]; P=P[(P[:,1]>s.J[mh.RIG['bones']['head']['head']][1]-.2)]; c=np.array([0,P[P[:,1]>7.6*(s.V[:,1].max()/8.55)][:,2].mean()]); o=[]
        for i in range(n):
            t=2*np.pi*i/n; d=np.array([np.sin(t),np.cos(t)]); m=np.abs(P[:,1]-y)<.16; r=((P[m][:,[0,2]]-c)@d).max(); o.append(r+extra)
        return np.array(o),c
    def udeng(s,fab):
        """Balinese head cloth: a wrapped band that rises, tied to a point in front, crown covered"""
        top=s.V[:13380,1].max(); y0=top-.80; n=40; v=[];uv=[];F=[]; rows=[(0,.075,.0),(.10,.15,.12),(.30,.16,.35),(.50,.12,.6),(.62,.04,.75)]
        rings=[]
        for dy,ex,fv in rows:
            r,c=s.headring(min(y0+dy,top-.22),n,ex); r=(np.roll(r,1)+r*2+np.roll(r,-1))/4; row=[]
            for i in range(n+1):
                t=2*np.pi*i/n; q=np.cos(t); slope=.20*max(0,q)**3-.05*(1-q)*.5; wrap=.028*np.sin(t*3+dy*9); row.append(len(v)); v.append([np.sin(t)*(r[i%n]+wrap),y0+dy+slope*(.4+dy)+.10*max(0,q)**6*(dy>0),c[1]+np.cos(t)*(r[i%n]+wrap)]); uv.append([i/n*3%1.0001 if 0 else i/n,.05+fv*.9])
            rings.append(row)
        # crown
        for k,(sc,up) in enumerate([(.72,.10),(.38,.155),(.0,.17)]):
            r,c=s.headring(top-.22,n,.04); row=[]
            for i in range(n+1): t=2*np.pi*i/n; row.append(len(v)); v.append([np.sin(t)*r[i%n]*sc,y0+.62+up+.05,c[1]+np.cos(t)*r[i%n]*sc]); uv.append([i/n,.72+.08*k])
            rings.append(row)
        for a,b in zip(rings,rings[1:]):
            for i in range(n): F.append([a[i],a[i+1],b[i+1],b[i]])
        # knot: two upright leaves and a wrapped centre
        r,c=s.headring(y0+.3,n,.16); z=c[1]+r[0]; 
        def leaf(x,ang,h,wd,zz):
          for back in(0,1):
            b=len(v); m=7
            for j in range(m+1):
                f=j/m; ww=wd*np.sin(np.pi*min(1,.18+f*.82))**.8*(1-f*.35); cx=x+np.sin(ang)*h*f; cy=y0+.24+np.cos(ang)*h*f; cz=zz+.10*np.sin(f*np.pi)-.12*f
                for e,dz in((-1,-.05),(0,.05),(1,-.05)): v.append([cx+e*ww*np.cos(ang),cy-e*ww*np.sin(ang),cz+dz]); uv.append([.5+e*.06,.1+f*.8])
            for j in range(m):
                for k in(0,1): q=[b+j*3+k,b+j*3+k+1,b+j*3+k+4,b+j*3+k+3]; F.append(q[::-1] if back else q)
        leaf(.03,.20,.62,.15,z-.02); leaf(-.05,-.42,.44,.13,z+.01)
        b=len(v); m=8
        for j in range(5):
            for i in range(m): t=2*np.pi*i/m;f=np.pi*(j+.5)/5; v.append([np.cos(t)*np.sin(f)*.13,y0+.24+np.cos(f)*.12,z+.01+np.sin(t)*np.sin(f)*.09]); uv.append([.4+.2*i/m,.3+.1*j])
        for j in range(4):
            for i in range(m): k=(i+1)%m; F.append([b+j*m+i,b+(j+1)*m+i,b+(j+1)*m+k,b+j*m+k][::-1])
        v=np.array(v); w=np.zeros((len(v),len(mh.BN))); w[:,mh.BN.index('head')]=1; F=[f if np.dot(np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]]),v[f].mean(0)-[0,y0+.1,c[1]])>0 or i>=n*(len(rings)-1) else f[::-1] for i,f in enumerate(F)]
        s.part('udeng',v,np.array(uv)*[1,.5]+[0,.5],F,F,w,'acc'); s.udy=y0
    def flower(s,n=5,side=1,c=0):
        """frangipani behind the ear"""
        e=s.V[:13380]; h=s.J[mh.RIG['bones']['head']['head']][1]; m=(e[:,1]>h+.35)&(e[:,1]<h+.75); x=e[m,0].max(); y=h+.70; z=.55; v=[];uv=[];F=[]
        ct=np.array([side*(x+.03),y,z]); nx=np.array([side*.82,.25,.5]); nx/=np.linalg.norm(nx); a=np.cross([0,1,0],nx); a/=np.linalg.norm(a); b=np.cross(nx,a)
        for k in range(n):
            t=2*np.pi*k/n; d=a*np.cos(t)+b*np.sin(t); q=-a*np.sin(t)+b*np.cos(t)
            for back in(0,1):
                o=len(v)
                for f,wd,up in((0,.03,.0),(.12,.09,.05),(.24,.11,.075),(.33,.05,.06)):
                    for e_ in(-1,1): v.append(ct+d*f+q*wd*e_+nx*(up+.02*e_)); uv.append([.02+.10*f/.33,.9 if e_<0 else .8])
                for j in range(3): z_=[o+j*2,o+j*2+1,o+j*2+3,o+j*2+2]; F.append(z_[::-1] if back else z_)
        w=np.zeros((len(v),len(mh.BN))); w[:,4]=1; s.part('flower',np.array(v),np.array(uv),F,F,w,'acc')
    def bun(s,c):
        r,cc=s.headring(s.V[:13380,1].max()-.75,24,0); z=cc[1]-r[12]; y=s.V[:13380,1].max()-.85; v=[];uv=[];F=[]; nu,nv=16,9
        for j in range(nv+1):
            for i in range(nu+1): t=2*np.pi*i/nu;f=np.pi*j/nv; rr=1+.05*np.sin(t*5+f*4); v.append([np.sin(t)*np.sin(f)*.42*rr,y+np.cos(f)*.34*rr,z-.20+np.cos(t)*np.sin(f)*.32*rr]); uv.append([.35+.25*abs((i/nu*2)%2-1),.55+.25*j/nv])
        for j in range(nv):
            for i in range(nu): k=j*(nu+1)+i; F.append([k,k+nu+1,k+nu+2,k+1])
        w=np.zeros((len(v),len(mh.BN))); w[:,4]=1; s.part('bun',np.array(v),np.array(uv),F,F,w,'hair')
    def acc(s,udeng,sash):
        """accent strip: left bit petals, then head cloth on the upper half and sash on the lower"""
        x,y,w,h=R['acc']; i=np.zeros((h,w,3),np.float32); i[:h]=cv2.resize(udeng.astype(np.float32),(w,h)); 
        if sash is not None: i[h//2:]=cv2.resize(sash.astype(np.float32),(w,h//2))
        s.paste('acc',i)
    def petals(s):
        x,y,w,h=R['acc']; 
        for k in range(int(w*.13)): t=k/(w*.13); s.atlas[y+int(h*.05):y+int(h*.26),x+k,:3]=mixc(col('#f7c83c'),col('#fffdf4'),np.array(np.clip(t*2.0-.25,0,1)))
    def save(s,name,meta={}):
        P=np.array(s.P)*SC; g=(s.V[:,1].min() if 0 else min(p[1] for p in s.P))*SC; P[:,1]-=g; nm=np.array(s.nm); W=np.array(s.W); ix=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,ix,1); w/=w.sum(1,keepdims=True)
        J=np.array([mh.head(mh.SRC[b],s.J) if b!='bag' else [0,0,0] for b in mh.BN])*SC; J[:,1]-=g; J[-1]=0
        o='/home/claude/as/build/'+name; np.savez(o+'.npz',P=P,N=nm,U=np.array(s.U),K=np.array(s.K),W=w,I=ix,T=np.array(s.T),J=J)
        tail=np.array([mh.tail(mh.SRC[b],s.J) if b!='bag' else [0,1,0] for b in mh.BN])*SC; tail[:,1]-=g
        json.dump(dict(name=name,J=J.round(5).tolist(),tail=tail.round(5).tolist(),h=float(P[:,1].max()),**meta),open(o+'.json','w'))
        a=np.clip(s.atlas,0,255).astype(np.uint8); cv2.imwrite(o+'.png',a[...,[2,1,0,3]]); cv2.imwrite(o+'_n.png',np.clip(s.nrm[:1024],0,255).astype(np.uint8)[...,::-1]); print(name,len(P),'v',len(s.T),'t',round(P[:,1].max(),2),'m')
