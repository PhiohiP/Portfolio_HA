import numpy as np,json,base64
from PIL import Image,ImageFilter
z=np.load('ens.npz');J=json.load(open('ens_tracks.json'));brk,imp=z['brk'],z['imp'];N=1000
h=np.histogram(brk/60+(-7.6),bins=[100,110,120,125,128,130,132,134,136,138,140,142,144,150,170,200,230,260,320]);print(list(zip(h[1].round(),h[0])))
d=np.hypot((imp[:,1]+7.21)*110.6,(imp[:,2]-113.84)*109.7);tru=int(np.argmin(d))
V=[];off=[0]
for k in range(N):
    p=np.array(J['trk'][k]);e=np.array(J['tail'][k]);s=p[p[:,0]%60<20]
    s=s[(s[:,0]<brk[k])];e2=e[[0,len(e)//4,len(e)//2,-1]];P=np.concatenate([s,e2]);V.append(P);off.append(off[-1]+len(P))
P=np.concatenate(V);print('verts',len(P))
q=np.stack([P[:,0],P[:,1]*300,P[:,2]*180,P[:,3]*40],1).round().astype(np.int16)
pt=np.array(J['trk'][tru]);tl=np.array(J['tail'][tru])
ind=(imp[:,1]>-11)&(imp[:,1]<6)&(imp[:,2]>95)&(imp[:,2]<141)
json.dump(dict(n=N,truth=tru,off=off,b64=base64.b64encode(q.tobytes()).decode(),brk=[round(float(x)) for x in brk],imp=[[round(float(a)),round(float(b),2),round(float(c),2)] for a,b,c in imp],near=[round(float(x)) for x in d],path=[[int(a),round(b,3),round(c,3),round(e,2)] for a,b,c,e in pt],tail=[[int(a),round(b,3),round(c,3),round(e,2)] for a,b,c,e in tl]),open('web/futures.json','w'),separators=(',',':'))
print('truth',tru,d[tru],brk[tru],imp[tru],tl[0],'ind',ind.sum())
for T in(7400,8000,8400,8600,8700,8800):
    a=brk>T;print(T,'alive',a.sum(),'near50|alive',((d<50)&a).sum()/max(a.sum(),1))
# textures
A=np.asarray(Image.open('tex/viirs25.jpg').convert('RGB')).astype(float);S=np.asarray(Image.open('tex/day2.jpg').convert('RGB')).astype(float)
mn=A.min(2);sat=A.max(2)-mn;c=np.clip((mn-70)/140,0,1)*np.clip(1-(sat-25)/60,0,1);c*=np.clip(1-(S.min(2)-150)/60,0,1)
Image.fromarray((c*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)).save('web/clouds.jpg',quality=82)
Image.open('tex/day2.jpg').save('web/day.jpg',quality=86);Image.open('tex/night.jpg').save('web/night.jpg',quality=84);Image.open('tex/madura.jpg').resize((1800,1200),Image.LANCZOS).save('web/madura.jpg',quality=84)
