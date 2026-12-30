import numpy as np, urllib.request, io, math
from PIL import Image
Z=12; n=2**Z; f=lambda la,lo:((lo+180)/360*n,(1-math.log(math.tan(math.radians(la))+1/math.cos(math.radians(la)))/math.pi)/2*n)
X,Y=f(-2.10,99.62); x0,y0=int(X)-2,int(Y)-3; W=5
H=np.zeros((W*256,W*256))
for i in range(W):
    for j in range(W):
        a=np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x0+i}/{y0+j}.png',timeout=60).read())).convert('RGB')).astype(float); H[j*256:j*256+256,i*256:i*256+256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
np.save('/tmp/ment.npy',H); print(x0,y0,'nw lon',x0/n*360-180,'px m',40075016/n/256, H.min(),H.max(),(H>0).mean())
v=np.clip((H+60)/320,0,1); Image.fromarray((np.dstack([np.where(H>0,v,0.05),v,np.where(H>0,v*.6,.3+v)])*255).clip(0,255).astype('uint8')).save('/tmp/ment.png')
from scipy import ndimage as N
c=H[480:1120,250:890]; land=N.binary_opening(N.gaussian_filter((c>1.5).astype(float),.8)>.5,iterations=1); lab,k=N.label(land); sz=N.sum(land,lab,range(1,k+1)); land=np.isin(lab,np.flatnonzero(sz>12)+1)
S=1024; z=S/640; h=N.zoom(np.where(land,np.maximum(c,1.5),0),z,order=1)[:S,:S]; L=N.zoom(land.astype(float),z,order=1)[:S,:S]>.5
rng=np.random.default_rng(3); nz=sum(N.zoom(rng.standard_normal((S//q+3,)*2),q,order=3)[:S,:S]*a for q,a in((64,1),(24,.6),(9,.35)))
q=4; Lf=N.zoom(N.gaussian_filter(N.zoom(land.astype(float),z,order=1)[:S,:S],1.4)+nz*.05,q,order=1)>.5; sd=N.distance_transform_edt(Lf)-N.distance_transform_edt(~Lf); sd=sd.reshape(S,q,S,q).mean((1,3))/q; px=640*40075016/n/256/S
L=sd>0; din=np.maximum(sd,0); dout=np.maximum(-sd,0)
hh=np.where(L,np.maximum(N.gaussian_filter(h,1.1),1.2)*np.clip(din*px/90,0,1)**.7+np.clip(din*px/40,0,1)*1.8,0)
img=np.dstack([np.clip(hh,0,255),np.clip(1-dout*px/1400,0,1)*255,np.clip(128+nz*38,0,255)]).round().astype('uint8'); Image.fromarray(img).save('web/data/mentawai.png',optimize=True)
print('size km',S*px/1000,'max',hh.max(),'nw px in mosaic 250,480'); Image.fromarray(img).save('/tmp/m2.png')
