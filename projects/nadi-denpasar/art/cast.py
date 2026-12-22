import sys
from fig import *
BALI=dict(asian=.62,african=.18,caucasian=.20); EA=dict(asian=.95,caucasian=.05); EU=dict(caucasian=1.); AF=dict(african=.9,caucasian=.1); SA=dict(caucasian=.6,african=.2,asian=.2)
W_=1024; BLK='#17110d'
fit=lambda i,h,w=W_:cv2.resize(i.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)
def jean(c,g=.9,lo=45): return lambda o:np.clip(col(c)*((o.mean(2,keepdims=True)/max(1,np.percentile(o.mean(2),72)))**g),0,255)
def mk(sx,smile=.42,**k):
    r=max(k['race'],key=k['race'].get); u=f'expression/units/{r}/'; f=dict(k.pop('face',{})); f.update({u+'mouth-corner-puller':smile,u+'eyebrows-left-inner-up':.55,u+'eyebrows-right-inner-up':.55,u+'eyebrows-left-up':.25,u+'eyebrows-right-up':.25,'mouth/mouth-angles-up':.25,'eyebrows/eyebrows-angle-up':-.0,'eyes/*eye-height2-incr'.replace('*','l-'):.25,'eyes/r-eye-height2-incr':.25})
    return Fig(mh.curl(mh.body(sx,face=f,**k)))
def spine(f): return f.J[mh.RIG['bones']['spine05']['head']][1]
def ankle(f): return f.J[mh.RIG['bones']['foot.L']['head']][1]
def wrapped(f,kamen,saput,sash,head,sx,fold=True):
    top=spine(f)+(1.0 if sx=='male' else .75); an=ankle(f); b=np.vstack([fit(kamen,W_//2),fit(saput if saput is not None else kamen,W_//2)]); up=lambda a,k:(lambda t,v:a*np.exp(-(t/k)**2)*v)
    f.tube('kamen',None,top,an+(.55 if sx=='male' else .30),.14,.95 if sx=='male' else .80,rect=(0,.5,1,1),lift=up(.5,.5) if sx=='male' else None)
    if saput is not None: f.tube('saput',None,top+.05,an+3.1,.24,.98,rect=(0,0,1,.5),nv=14,lift=up(.9,.75))
    if fold: f.fold(top-.1,an+.35,.0,.95,.17,rect=(.3,.5,.55,1))
    f.tube('sash',None,top+.40,top-.15,.34 if sx=='male' else .27,1.,region='acc',rect=(0,0,1,.5),nv=5)
    f.hide|=(f.V[:,1]<top)&(f.V[:,1]>an+.7)&~((np.abs(f.V[:,0])>2.6)&(f.V[:,1]>-1.6)); f.paste('bot',b); f.acc(head,sash); return top
def man(name,age,race,tone,dark,hair,hc,top,topf,bot,botf,shoe,shoec=None,brow=2,eye='brown',weight=0.,muscle=.1,height=0.,face={},cut=None,**m):
    f=mk('male',age=age,race=race,weight=weight,muscle=muscle,height=height,face=face); f.skin('male',age,tone,dark); f.eyes(eye); f.brows(brow,hc if hc!='#c9c4bb' else '#8d877d'); 
    if hair: f.hair(hair,hc)
    f.wear('bot',bot,botf); f.wear('top',top,topf,inflate=.03,keep=cut); f.shoes(shoe,shoec); f.body(); f.save(name,dict(sx='m',**m))
def woman(name,age,race,tone,dark,hair,hc,top,topf,bot,botf,shoe,shoec=None,brow=9,eye='brown',weight=0.,muscle=0.,height=0.,face={},**m):
    f=mk('female',age=age,race=race,weight=weight,muscle=muscle,height=height,face=face); f.skin('female',age,tone,dark); f.eyes(eye); f.brows(brow,hc if hc!='#d9b777' else '#8a6a3c',2); f.hair(hair,hc)
    f.wear('bot',bot,botf); f.wear('top',top,topf,inflate=.03); f.shoes(shoe,shoec); f.body(); f.save(name,dict(sx='f',**m))
def baliman(name,age,tone,shirt,kamen,saput,sash,ud,hc=BLK,brow=2,weight=0.,height=0.,face={},hair='short04',trousers=None,**m):
    f=mk('male',age=age,race=BALI,weight=weight,height=height,muscle=.05,face=face); f.skin('male',age,tone,.42); f.eyes(); f.brows(brow,hc); f.udeng(None); y=f.udy; f.hair(hair,hc,keep=lambda q:q[:,1].max()<y+.14)
    f.wear('top','male_casualsuit03',shirt,inflate=.04)
    if trousers: f.wear('bot','male_casualsuit04',trousers); f.acc(ud,sash); f.tube('sash',None,spine(f)+1.05,spine(f)+.62,.46,1.,region='acc',rect=(0,0,1,.5),nv=5); f.shoes('shoes04')
    else: wrapped(f,kamen,saput,sash,ud,'male'); f.shoes('shoes01','#3a2417')
    f.body(); f.save(name,dict(sx='m',**m))
def baliwoman(name,age,tone,kebaya,kamen,sash,hc=BLK,brow=9,weight=0.,height=0.,face={},**m):
    f=mk('female',age=age,race=BALI,weight=weight,height=height,face=face); f.skin('female',age,tone,.34); f.eyes(); f.brows(brow,hc,2); f.hair('ponytail01',hc,keep=lambda q:q[:,2].mean()>-.62 and q[:,1].min()>6.2); f.bun(hc)
    f.wear('top','female_elegantsuit01',kebaya,inflate=.04); wrapped(f,kamen,None,sash,np.zeros((128,768,3)),'female',False); f.petals(); f.flower(); f.shoes('shoes03','#4a3320'); f.body(); f.save(name,dict(sx='f',**m))
F1={'nose/nose-scale-horiz-incr':.25,'mouth/mouth-scale-vert-incr':.2} ; 
def ex(n): return os.path.exists(mh.D+'targets/'+n+'.target')
def fc(**k): 
    d={a.replace('__','/').replace('_','-'):b for a,b in k.items()}; bad=[a for a in d if not ex(a.replace('*','l-'))]; assert not bad,bad; return d
K=1024
CAST={
 'manager':lambda:baliman('manager',.12,'#b98058',plain(K,K,'#f1efe9'),None,None,songket(256,K,'#5b1420','#e0b252','#7c2230',nu=16,nv=2,border=.0),songket(512,768,'#5b1420','#e0b252','#7c2230',nu=12,nv=5,border=0),face=fc(**{'chin__chin_width_incr':.3}),height=.15,trousers=jean('#2a2c33'),role='manager'),
 'bali_m1':lambda:baliman('bali_m1',.08,'#ad744c',plain(K,K,'#f3f0e8'),songket(512,K,'#e9e2d0','#c9983e','#d8cdb4',nu=12,nv=6),songket(512,K,'#c98a1c','#f3d27c','#8f2a18',nu=16,nv=6,border=.24),plain(256,K,'#8c1f1a'),songket(512,768,'#f0ead9','#c9983e','#e2d6b8',nu=10,nv=5,border=0),role='bali'),
 'bali_m2':lambda:baliman('bali_m2',.85,'#96633f',plain(K,K,'#f3f0e8'),endek(512,K,['#3a1d14','#7a3a1e','#b8772f','#51281a']),poleng(512,K,18),plain(256,K,'#d9a02c'),poleng(512,768,12),hc='#c9c4bb',weight=.25,face=fc(**{'nose__nose_scale_horiz_incr':.3}),role='bali'),
 'bali_f1':lambda:baliwoman('bali_f1',.05,'#c08a60',lace(K,K,'#f6a3ae',2),songket(512,K,'#7c1530','#e6b650','#4f0c20',nu=14,nv=6),plain(256,K,'#efbd45'),face=fc(**{'mouth__mouth_scale_vert_incr':.2}),role='bali'),
 'bali_f2':lambda:baliwoman('bali_f2',.45,'#ad774e',lace(K,K,'#8fd6c6',5),songket(512,K,'#1f3f63','#e2b85c','#142a45',nu=14,nv=6),plain(256,K,'#e7b43c'),weight=.25,role='bali'),
 'staff_m':lambda:baliman('staff_m',.05,'#b27b53',endek(K,K,['#0f5a60','#1d7d80','#d9b25c','#0c464d'],3,n=8),songket(512,K,'#12343c','#d8ad55','#0b242a',nu=12,nv=6),None,plain(256,K,'#e3a72c'),endek(512,768,['#0f5a60','#d9b25c','#0c464d'],4),brow=4,role='staff'),
 'staff_f':lambda:baliwoman('staff_f',.05,'#c69268',endek(K,K,['#0f5a60','#1d7d80','#d9b25c','#0c464d'],3,n=8),songket(512,K,'#12343c','#d8ad55','#0b242a',nu=12,nv=6),plain(256,K,'#e3a72c'),height=.1,role='staff'),
 't_m1':lambda:man('t_m1',.12,EU,'#dfae8c',0,'short02','#7a5a3a','male_casualsuit04',floral(K,K,'#12607a',['#ffb35c','#fff0d0','#ff7d5c'],['#1f8a7a','#0d4a5e'],1,170,30),'female_casualsuit02' if 0 else 'male_casualsuit04',jean('#c2ab82'),'shoes05',eye='blue',height=.12,muscle=.3,role='tourist'),
 't_m2':lambda:man('t_m2',.35,EA,'#dcb08a',0,'short01','#15110f','male_casualsuit06',plain(K,K,'#2b2f38'),'male_casualsuit06',None,'shoes02',role='tourist'),
 't_m3':lambda:man('t_m3',.8,EU,'#d9a184',0,'short02','#c9c4bb','male_casualsuit03',stripes(K,K,'#eef3f5','#6f9fc4',46,.3),'male_casualsuit03',jean('#8a7a62'),'shoes01',weight=.5,eye='lightblue',role='tourist'),
 't_m4':lambda:man('t_m4',.1,AF,'#7a4a30',.9,'afro01','#120d0b','male_casualsuit04',plain(K,K,'#e8a13a'),'male_casualsuit04',jean('#30343d'),'shoes05',muscle=.3,height=.08,role='tourist'),
 't_m5':lambda:man('t_m5',.3,SA,'#b98a62',.3,'short03','#1b1411','male_elegantsuit01',None,'male_elegantsuit01',None,'shoes04',brow=6,role='tourist'),
 't_m6':lambda:man('t_m6',.02,EU,'#e4b795',0,'short03','#a37b46','male_casualsuit02',plain(K,K,'#c94f3d'),'male_casualsuit02',None,'shoes05',eye='green',height=.05,role='tourist'),
 't_f1':lambda:woman('t_f1',.02,EU,'#e6b797',0,'long01','#8d6a47','female_casualsuit01',plain(K,K,'#f6f1e6'),'female_casualsuit02',None,'shoes05',eye='blue',height=.05,role='tourist'),
 't_f2':lambda:woman('t_f2',.05,EA,'#ecc7a6',0,'bob01','#1a1312','female_elegantsuit01',plain(K,K,'#f2c7c4'),'female_elegantsuit01',jean('#ece4d6',.3),'shoes03','#6a4a3a',role='tourist'),
 't_f3':lambda:woman('t_f3',.6,EU,'#dba88c',0,'bob02','#b9a48a','female_casualsuit01',floral(K,K,'#f4ead6',['#e2604f','#f0a13c','#d8447a'],['#3f8f6a','#2b6f58'],7,190,27),'female_casualsuit01',jean('#e6ddcb',.5),'shoes01',weight=.35,eye='green',role='tourist'),
 't_f4':lambda:woman('t_f4',.05,AF,'#8a5638',.85,'afro01','#160f0c','female_casualsuit01',plain(K,K,'#d9e4dc'),'female_casualsuit01',None,'shoes05',role='tourist'),
 't_f5':lambda:woman('t_f5',.1,SA,'#c08e68',.25,'ponytail01','#1d1410','female_casualsuit02',plain(K,K,'#2f8f86'),'female_sportsuit01',jean('#e7dcc4',.15),'shoes05',role='tourist'),
}
if __name__=='__main__':
    for n in (sys.argv[1:] or CAST): CAST[n]()
