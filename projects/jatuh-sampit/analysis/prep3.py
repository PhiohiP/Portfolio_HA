from zq import *
import json,base64
from PIL import Image,ImageFilter
z=np.load('zq_ens.npz');J=json.load(open('zq_tracks.json'));brk,imp,Bv=z['brk'],z['imp'],z['B'];N=1000
d=np.hypot((imp[:,1]+2.53)*110.6,(imp[:,2]-112.95)*111.2);tru=int(np.argmin(d))
V=[];off=[0];SC=4
for k in range(N):
    p=np.array(J['trk'][k]);e=np.array(J['tail'][k]);s=p[(p[:,0]%120<30)|(p[:,0]>brk[k]-300)];s=s[s[:,0]<brk[k]];e2=e[[0,len(e)//4,len(e)//2,-1]];P=np.concatenate([s,e2]);V.append(P);off.append(off[-1]+len(P))
P=np.concatenate(V);print('verts',len(P),'tmax',P[:,0].max())
q=np.stack([P[:,0]/SC,P[:,1]*300,P[:,2]*180,P[:,3]*40],1).round().clip(-32768,32767).astype(np.int16)
# the replayed one, finer
g_=np.random.default_rng(18);g_.normal(0,1,N);dv=g_.normal(0,.00025,N);s=X0[:,None].copy();s[3:]*=1+dv[tru]/7.8;t=0.;pt=[]
while True:
    h,la,lo=geo(s[:3],t)
    if int(t)%20==0 or h[0]<78:pt.append((int(t),round(la[0],3),round(lo[0],3),round(h[0],2)))
    if h[0]<78:break
    s=step(s,t,10.,Bv[tru:tru+1],0);t+=10
print('replay',t,brk[tru],pt[-1],'min/max h',min(p[3] for p in pt),max(p[3] for p in pt))
D=np.asarray(Image.open('web/day.jpg').convert('RGB')).astype(int);y=((90-imp[:,1])/180*D.shape[0]).astype(int).clip(0,D.shape[0]-1);x=((imp[:,2]+180)/360*D.shape[1]).astype(int)%D.shape[1];c=D[y,x];sea=np.maximum(c[:,0],c[:,1]*.8)<255*.27;print('land',(~sea).sum())
tl=J['tail'][tru]
json.dump(dict(n=N,ts=SC,truth=tru,off=off,b64=base64.b64encode(q.tobytes()).decode(),brk=[round(float(v)) for v in brk],imp=[[round(float(a)),round(float(b),2),round(float(c),2)] for a,b,c in imp],near=[round(float(v)) for v in d],path=pt,tail=[[int(a),round(b,3),round(c,3),round(e,2)] for a,b,c,e in tl]),open('web/futures2.json','w'),separators=(',',':'))
for T in(1450,6029,9629,12700):print(T,hm(T),'alive',(brk>T).sum())
im=Image.open('tex/zq_viirs.jpg').convert('RGB');print(im.size);A=np.asarray(im).astype(float);S=np.asarray(Image.open('tex/day2.jpg').convert('RGB').resize(im.size)).astype(float)
mn=A.min(2);sat=A.max(2)-mn;c=np.clip((mn-70)/140,0,1)*np.clip(1-(sat-25)/60,0,1);c*=np.clip(1-(S.min(2)-150)/60,0,1);print('black gaps',(A.max(2)<4).mean())
Image.fromarray((c*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)).save('web/clouds2.jpg',quality=80);Image.fromarray((c*255).astype(np.uint8)).resize((1200,600)).save('/tmp/c2.png')
