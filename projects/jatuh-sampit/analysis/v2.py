"""v2, fixed before scoring December: sequence model that corrects the physics time-to-altitude.
Target y = log(T_true/T_physics) for reaching a lower altitude. Real labels come from any falling object, not only reentries. Selection only on held-out training objects."""
from base import *
from torch import nn
rng=np.random.default_rng(1);K=12;ST=8.
ref_all=ref;test=set(test)
def W_(i):return wts(i)
def lr(h,di,W):
    j=np.clip(np.searchsorted(hg,h)-1,0,len(hg)-2);f=(h-hg[j])/(hg[j+1]-hg[j]);r=(1-f)[:,None]*tab[di,j]+f[:,None]*tab[di,j+1];return np.log((np.exp(r)*W).sum(-1))
def broll(a,t,W,lB,stop,fz,sh=None,tmax=24*40):
    """batch physics fall to altitude stop; sh: n x 4 log-drag shifts for lead bins 0-24,24-48,48-96,96+ h"""
    a=a.copy();T0=t.copy();t=t.copy();n=len(a);out=np.full(n,np.nan);ix=np.arange(n)
    while len(ix):
        h=a[ix]-Re;di=np.clip(np.minimum((t[ix]//24).astype(int),fz[ix]),0,len(days)-1);e=lr(h,di,W[ix])+lB[ix]
        if sh is not None:e=e+sh[ix,np.searchsorted([24,48,96],t[ix]-T0[ix],side='right')]
        rate=np.sqrt(mu*a[ix])*np.exp(e)*3.6e6;gap=np.maximum(h-stop[ix],0);dt=np.clip(np.minimum(np.minimum(.6,.03*(h-70)),gap+1e-3)/rate,1e-4,4);a[ix]-=rate*dt;t[ix]+=dt
        dn=a[ix]-Re<=stop[ix];out[ix[dn]]=t[ix[dn]];ix=ix[~dn&((t[ix]-T0[ix])<tmax)]
    return out
class Obj:
    def __init__(s,t,a,inc):
        s.t,s.a,s.inc,s.W=t,a,inc,wts(inc);s.q=np.arange(t[0],t[-1]+.01,1.) if t[-1]-t[0]>1 else t
        if s.q[-1]<t[-1]:s.q=np.append(s.q,t[-1])
        aq=np.interp(s.q,t,a);di=np.clip((s.q//24).astype(int),0,len(days)-1);r=np.sqrt(mu*aq)*np.exp(lr(aq-Re,di,np.repeat(s.W[None],len(aq),0)))*3.6e6
        s.I=np.concatenate([[0],np.cumsum((r[1:]+r[:-1])/2*np.diff(s.q))])
    def lB(s,t0,t1):
        d=np.interp(t0,s.t,s.a)-np.interp(t1,s.t,s.a);i=np.interp(t1,s.q,s.I)-np.interp(t0,s.q,s.I);return np.log(d/i) if d>0 and i>0 else np.nan
def enc(o,t1):
    """history features ending at last element time t1; None if unusable"""
    t0=max(o.t[0],t1-48)
    if t1-t0<18:return None
    b=o.lB(t0,t1)
    if not np.isfinite(b):return None
    S=np.zeros((K,6),np.float32)
    for j in range(K):
        e=t1-(K-1-j)*ST;st=e-ST
        if st<o.t[0]-1e-6:continue
        x=o.lB(st,e);hh=np.interp(e,o.t,o.a)-Re;d=int(np.clip(e//24,0,len(days)-1));ok=np.isfinite(x) and abs(x-b)<2
        S[j]=[np.clip(x-b,-1,1) if ok else 0,ok,(hh-220)/60,(SW[d][2]-10)/12,(SW[max(d-1,0)][2]-10)/12,(SW[d][0]-150)/40]
    return b,S
def build(o,t1s,targets,fz=None):
    R=[]
    for t1,(stop,ty) in zip(t1s,targets):
        e=enc(o,t1)
        if e:R.append((np.interp(t1,o.t,o.a),t1,o.W,e[0],stop,int(t1//24)-1 if fz is None else fz,e[1],ty))
    return R
def pack(R):
    a,t,W,b,stop,fz,S,ty=[np.array([r[i] for r in R]) for i in range(8)];fz=np.maximum(fz.astype(int),0);tp=broll(a,t,W,b,stop,fz)
    Tp=tp-t;y=np.log((ty-t)/Tp);X=np.stack([(a-Re-220)/60,(stop-150)/60,np.log(Tp)-3.5,b+9],1).astype(np.float32);return dict(S=S.astype(np.float32),X=X,y=y,Tp=Tp,t=t,a=a,W=W,b=b,stop=stop,fz=fz)
# ---- real self-supervised set
real=[];rk=[]
for k,z in low.items():
    if k in test:continue
    z=z[z[:,0]<cutT]
    if len(z)<5:continue
    o=Obj(z[:,0],np.minimum.accumulate(z[:,1]),z[0,2])
    rt=ref_all[k][0] if k in ref_all and ref_all[k][0]<cutT else None
    end=z[-1,1]-Re;t1s=[];tg=[]
    for t1 in z[:,0][::max(1,len(z)//25)]:
        h=np.interp(t1,o.t,o.a)-Re
        if h>330:continue
        for _ in range(2):
            t2=t1+np.exp(rng.uniform(np.log(12),np.log(96)))
            if t2<z[-1,0]:
                hs=np.interp(t2,o.t,o.a)-Re
                if h-hs>1.:
                    tx=np.interp(-hs,-(o.a-Re)-1e-9*np.arange(len(o.a))*-1,o.t);t1s.append(t1);tg.append((hs,t2))
        if rt and 6<rt-t1<120:t1s+= [t1]*2;tg+=[(90.,rt)]*2
    r=build(o,t1s,tg);real+=r;rk+=[k]*len(r)
Dr=pack(real);ok=np.isfinite(Dr['y'])&(abs(Dr['y'])<1.);rk=np.array(rk)
print('real samples',ok.sum(),'objects',len(set(rk[ok])),'starting below 250 km',round(float((Dr['a'][ok]-Re<250).mean()),2),'to reentry',int((Dr['stop'][ok]==90).sum()))
sub=lambda D,m:{k:v[m] for k,v in D.items()}
Dr=sub(Dr,ok);rk=rk[ok]
# ---- messy simulation
N=9000;inc=rng.choice([z[0,2] for z in low.values()],N);Wm=np.stack([wts(i) for i in inc]);a=Re+rng.uniform(170,340,N);b=rng.normal(np.median(Dr['b']),Dr['b'].std(),N);t0=rng.uniform(48,cutT-24*8,N)
sg=np.exp(rng.uniform(np.log(.03),np.log(.25),N));tau=rng.uniform(12,96,N);slope=rng.normal(0,.12,N);x=rng.normal(0,sg);bias=0;nz=np.exp(rng.uniform(np.log(.01),np.log(.15),N))
dt=.5;M=int(24*24/dt);A=np.full((N,M),np.nan,np.float32);re_=np.full(N,np.nan);al=np.ones(N,bool);jump=np.zeros(N)
for m in range(M):
    A[al,m]=a[al];t=t0+m*dt;i=np.where(al)[0]
    if not len(i):break
    x=x*np.exp(-dt/tau)+rng.normal(0,1,N)*sg*np.sqrt(1-np.exp(-2*dt/tau));j=rng.random(N)<dt/240;jump[j]=rng.normal(0,.2,j.sum())
    ns=6 if m else 6
    for s in range(ns):
        h=a[i]-Re;live=h>90
        if not live.all():re_[i[~live]]=np.where(np.isnan(re_[i[~live]]),t[i[~live]]+s*dt/ns,re_[i[~live]]);al[i[~live]]=False;i=i[live];h=h[live]
        if not len(i):break
        di=np.clip((t[i]//24).astype(int),0,len(days)-1);r=np.sqrt(mu*a[i])*np.exp(lr(h,di,Wm[i])+b[i]+x[i]+jump[i]+slope[i]*(250-h)/50)*3.6e6;a[i]=np.maximum(a[i]-r*dt/ns,Re+80)
sim=[]
for n in range(N):
    v=np.where(np.isfinite(A[n]))[0]
    if len(v)<60:continue
    tt=t0[n]+np.arange(0,len(v)*dt,rng.uniform(5,12));aa=np.interp(tt,t0[n]+v*dt,A[n,v]);ao=np.minimum.accumulate(aa+rng.normal(0,nz[n],len(tt)));o=Obj(tt,ao,inc[n]);T1=[];G=[]
    for t1 in rng.choice(tt[3:],min(3,len(tt)-3),replace=False) if len(tt)>4 else []:
        if np.isfinite(re_[n]) and 6<re_[n]-t1<120:T1.append(t1);G.append((90.,re_[n]))
        t2=t1+np.exp(rng.uniform(np.log(12),np.log(96)))
        if t2<t0[n]+v[-1]*dt:
            hs=np.interp(t2,t0[n]+v*dt,A[n,v])-Re
            if np.interp(t1,tt,ao)-Re-hs>1:T1.append(t1);G.append((hs,t2))
    sim+=build(o,T1,G)
Ds=pack(sim);m=np.isfinite(Ds['y'])&(abs(Ds['y'])<1.2);Ds=sub(Ds,m);print('sim samples',len(Ds['y']),'to reentry',int((Ds['stop']==90).sum()),'sd of y sim/real',Ds['y'].std().round(3),Dr['y'].std().round(3))
qs=torch.tensor([.05,.5,.95])
class Net(nn.Module):
    def __init__(s,kind='gru',out=3):
        super().__init__();s.r=(nn.GRU if kind=='gru' else nn.LSTM)(6,32,batch_first=True);s.f=nn.Sequential(nn.Linear(36,48),nn.SiLU(),nn.Dropout(.1),nn.Linear(48,out));nn.init.zeros_(s.f[-1].weight);nn.init.zeros_(s.f[-1].bias)
    def forward(s,S,X):h=s.r(S)[0][:,-1];return s.f(torch.cat([h,X],1))
T_=lambda D:(torch.tensor(D['S']),torch.tensor(D['X']),torch.tensor(D['y'],dtype=torch.float32))
pin=lambda p,y:torch.maximum(qs*(y[:,None]-p),(qs-1)*(y[:,None]-p)).mean()
u_=sorted(set(rk));vo=set(np.random.default_rng(3).permutation(u_)[:len(u_)//5]);va=np.array([k in vo for k in rk])
def train(net,D,V,lr_,ep,w=None):
    S,X,y=T_(D);vS,vX,vy=T_(V);op=torch.optim.AdamW(net.parameters(),lr_,weight_decay=1e-2);best=(9e9,None)
    p=torch.tensor(w/w.sum() if w is not None else np.full(len(y),1/len(y)))
    for e in range(ep):
        net.train();pm=torch.multinomial(p,len(y),True)
        for b_ in pm.split(256):op.zero_grad();l=pin(net(S[b_],X[b_]),y[b_]);l.backward();op.step()
        net.eval()
        with torch.no_grad():v=float(pin(net(vS,vX),vy))
        if v<best[0]:best=(v,{k:q.clone() for k,q in net.state_dict().items()})
    net.load_state_dict(best[1]);return best[0]
cnt={k:c for k,c in zip(*np.unique(rk,return_counts=True))};w=np.array([1/cnt[k] for k in rk]);tr_,va_=sub(Dr,~va),sub(Dr,va);sv=np.random.default_rng(5).random(len(Ds['y']))<.1
mods={'real only':[], 'sim only':[], 'sim+real':[]};val={k:[] for k in mods}
for sd in range(5):
    torch.manual_seed(sd);n=Net();val['real only'].append(train(n,tr_,va_,2e-3,30,w[~va]));mods['real only'].append(n)
    n=Net();train(n,sub(Ds,~sv),sub(Ds,sv),2e-3,14);import copy;mods['sim only'].append(copy.deepcopy(n))
    with torch.no_grad():S,X,y=T_(va_);val['sim only'].append(float(pin(n.eval()(S,X),y)))
    val['sim+real'].append(train(n,tr_,va_,5e-4,30,w[~va]));mods['sim+real'].append(n)
S,X,y=T_(va_);print('val pinball: physics',round(float(pin(torch.zeros(len(y),3),y)),4),{k:round(float(np.mean(v)),4) for k,v in val.items()});print('val median |y| physics',va_['y'].__abs__().mean().round(4))
def pred(ms,D):
    with torch.no_grad():S,X,_=T_(D);return np.mean([m.eval()(S,X).numpy() for m in ms],0)
for k,ms in mods.items():print('  val mean |err|',k,abs(va_['y']-pred(ms,va_)[:,1]).mean().round(4))
pick=min(val,key=lambda k:np.mean(val[k]));print('PICKED ON VALIDATION:',pick)
# ---- LSTM that forecasts the drag number itself (simplified after Andaristiyan et al. 2026)
Bs=[];Bk=[]
for k,z in low.items():
    if k in test:continue
    z=z[z[:,0]<cutT]
    if len(z)<5:continue
    o=Obj(z[:,0],np.minimum.accumulate(z[:,1]),z[0,2])
    for t1 in z[:,0][::max(1,len(z)//20)]:
        h=np.interp(t1,o.t,o.a)-Re
        if h>330:continue
        e=enc(o,t1)
        if not e:continue
        tg=[o.lB(t1+p,min(t1+q,o.t[-1]))-e[0] if t1+p+12<=o.t[-1] else np.nan for p,q in((0,24),(24,48),(48,96))]
        if np.isfinite(tg[0]) and np.nanmax(np.abs(tg))<1:Bs.append((e[1],[(h-220)/60,0,0,e[0]+9],tg));Bk.append(k)
bS=torch.tensor(np.array([b[0] for b in Bs]));bX=torch.tensor(np.array([b[1] for b in Bs]),dtype=torch.float32);bY=torch.tensor(np.array([b[2] for b in Bs]),dtype=torch.float32);bv=torch.tensor([k in vo for k in Bk]);msk=torch.isfinite(bY);bY=torch.nan_to_num(bY)
L3=[]
for sd in range(5):
    torch.manual_seed(sd);n=Net('lstm');op=torch.optim.AdamW(n.parameters(),2e-3,weight_decay=1e-2);best=(9e9,None);ti=torch.where(~bv)[0];lo_=lambda i:((n(bS[i],bX[i])-bY[i]).abs()*msk[i]).sum()/msk[i].sum()
    for e in range(30):
        n.train()
        for b_ in ti[torch.randperm(len(ti))].split(256):op.zero_grad();lo_(b_).backward();op.step()
        n.eval()
        with torch.no_grad():v=float(lo_(torch.where(bv)[0]))
        if v<best[0]:best=(v,{k:q.clone() for k,q in n.state_dict().items()})
    n.load_state_dict(best[1]);L3.append(n)
print('LSTM drag forecast val |err|',round(best[0],4),'constant drag',round(float((bY.abs()*msk)[bv].sum()/msk[bv].sum()),4))
# ---- causal forecasts
def causal(k,iss):
    z=low[k];z=z[z[:,3]<=iss]
    if len(z)<4 or iss-z[-1,0]>48:return None
    o=Obj(z[:,0],np.minimum.accumulate(z[:,1]),z[0,2]);r=build(o,[z[-1,0]],[(90.,z[-1,0]+1)],max(int(iss//24)-1,0));return r[0] if r else None
def fc(rows):
    D=pack(rows);o={'physics':D['Tp']+D['t']}
    for k,ms in mods.items():p=np.sort(pred(ms,D),1);o[k]=D['t']+D['Tp']*np.exp(p[:,1]);o[k+'_q']=np.stack([D['t']+D['Tp']*np.exp(p[:,0]),D['t']+D['Tp']*np.exp(p[:,2])],1)
    XB=D['X'].copy();XB[:,1:3]=0
    with torch.no_grad():s=np.mean([n.eval()(torch.tensor(D['S']),torch.tensor(XB)).numpy() for n in L3],0)
    s=np.concatenate([s,s[:,2:]],1);o['LSTM drag']=broll(D['a'],D['t'],D['W'],D['b'],D['stop'],D['fz'],s);return o,D
names=['physics','real only','sim only','sim+real','LSTM drag'];store={}
for grp,nm in((sorted(test),'DEC'),([k for k in ref_all if k not in test],'NOV(cal)')):
  for lead in(24,48,72):
    ks=[k for k in grp if causal(k,ref_all[k][0]-lead)];o,D=fc([causal(k,ref_all[k][0]-lead) for k in ks]);rt=np.array([ref_all[k][0] for k in ks]);E={n:(o[n]-rt)/lead for n in names};store[nm,lead]=(ks,E)
    if nm=='DEC':
        print(f'\n{nm} lead {lead}h n={len(ks)}');g_=np.random.default_rng(0)
        for n in names:
            d=abs(E['physics'])-abs(E[n]);bt=np.percentile([d[g_.integers(0,len(d),len(d))].mean() for _ in range(4000)],[2.5,97.5]);print(f"  {n:10} median {np.median(abs(E[n])):.3f} mean {abs(E[n]).mean():.3f} bias {np.median(E[n]):+.3f} gain vs physics {d.mean():+.3f} [{bt[0]:+.3f},{bt[1]:+.3f}]")
json.dump({f'{a}_{b}':(k,{n:list(map(float,v)) for n,v in e.items()}) for (a,b),(k,e) in store.items()},open('v2_results.json','w'))
import pickle;torch.save(dict(pick=pick,mods={k:[m.state_dict() for m in v] for k,v in mods.items()},lstm=[m.state_dict() for m in L3]),'v2_nets.pt')
# ---- blind prospective forecasts
now=max(z[:,3].max() for z in low.values());rows=[];ids=[]
for k in low:
    if k in ref_all or tr.get(k,{}).get('final'):continue
    z=low[k]
    if z[-1,1]-Re<260 and now-z[-1,0]<30 and (r:=causal(k,now)):rows.append(r);ids.append(k)
o,D=fc(rows);nm_=lambda k:tr.get(k,{}).get('name','');fm=lambda x:(E0+D_(hours=float(x))).strftime('%Y-%m-%d %H:%M') if np.isfinite(x) else ''
from datetime import timedelta as D_
with open('ramalan_buta.csv','w') as f:
    f.write('norad,name,issued_utc,last_orbit_utc,altitude_km,physics_utc,ml_utc,ml_q05,ml_q95,lstm_utc\n');c=0
    for i in np.argsort(o[pick]):
        if o[pick][i]-now<24*14 and o[pick][i]>now:c+=1;f.write(','.join(map(str,[ids[i],nm_(ids[i]),fm(now),fm(D['t'][i]),round(D['a'][i]-Re),fm(o['physics'][i]),fm(o[pick][i]),fm(o[pick+'_q'][i,0]),fm(o[pick+'_q'][i,1]),fm(o['LSTM drag'][i])]))+'\n')
print('\nblind forecasts written',c)
