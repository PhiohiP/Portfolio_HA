exec(open('people.py').read())
import pickle
PRE=lambda i,s,b0,bs,bf:seq(i,s,[0],b0,b0)+seq(i,s,[.33,.66,1],b0,bs)+seq(i,FL,[.5,1],b0,bf)
HOLD={**IDLE,'upperarm.R':(-.30,-.95,-.02),'lowerarm.R':(-.28,-.90,.30),'wrist.R':(-.25,-.93,.2)}
CHILDH={**IDLE,'upperarm.L':(.62,-.40,.12),'lowerarm.L':(.80,.42,.10),'wrist.L':(.85,.40,.05)}
CF={**FL}
D=[('ibu',shape('female','young'),HOLD,dict(skirt=(.045,.20,0),shirt=(.42,2,.04),veil=.56,folds=10,wind=60),1,(2,0,-6),HOLD),
('anak',shape('male','child',baby=.18),CHILDH,dict(shirt=(.44,1,.03),shorts=.29,hair=(.016,.13),wind=30),2,(1,0,8),CHILDH),
('bapak',shape('male','young'),IDLE,dict(skirt=(.075,.10,0),shirt=(.46,1,.035),hair=(.010,.15),cap=1,folds=7,wind=45),3,(2,0,5),SHADE),
('nelayan',shape('male','young','minweight','maxmuscle'),HIP,dict(trous=.16,shirt=(.455,1,.035),hair=(.022,.15),wind=40),4,(1,4,-8),{**SHADE,'upperarm.L':HIP['upperarm.L'],'lowerarm.L':HIP['lowerarm.L'],'wrist.L':HIP['wrist.L']}),
('nenek',shape('female','old'),IDLE,dict(skirt=(.05,.16,0),shirt=(.42,2,.04),veil=.56,folds=8,wind=50),5,(16,0,4),SHADE),
('pemuda',shape('male','young','averageweight'),IDLE,dict(shorts=.27,shirt=(.44,1,.04),hair=(.030,.14),wind=35),6,(1,-3,10),SHADE)]
out={}
for n,X,i,kit,sd,b,sh in D:
    if len(sys.argv)>1 and n not in sys.argv[1:]:continue
    rep,f,fl,ht,_=person(n,X,i,kit,sd,b);fr=[rep(P) for P in PRE(i,sh,b,(b[0]-4,b[1],b[2]),(b[0]+26,b[1],b[2]))];out[n]=(fr,f,fl,ht);print(n,'height',round(ht,2),'verts',len(fl),flush=True);pickle.dump(out,open('people.pkl','wb'))
