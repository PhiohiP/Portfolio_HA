import urllib.request,concurrent.futures as cf,io,numpy as np,math
from PIL import Image
Z=12;X0,X1,Y0,Y1=3407,3414,2142,2149
def f(t):
    x,y=t; u=f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png'
    for k in range(4):
        try: return t,np.array(Image.open(io.BytesIO(urllib.request.urlopen(u,timeout=30).read())).convert('RGB')).astype(float)
        except Exception as e: err=e
    raise err
T=[(x,y) for x in range(X0,X1) for y in range(Y0,Y1)]; H=np.zeros(((Y1-Y0)*256,(X1-X0)*256))
with cf.ThreadPoolExecutor(8) as P:
    for (x,y),a in P.map(f,T): H[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
np.save('h.npy',H); lon=lambda x:x/2**Z*360-180; lat=lambda y:math.degrees(math.atan(math.sinh(math.pi*(1-2*y/2**Z)))); print(H.shape,H.min(),H.max(),lon(X0),lon(X1),lat(Y0),lat(Y1),(H>0).mean())
g=np.gradient(H); sh=np.clip(.55+(-g[1]-g[0])/60,0,1); im=np.where((H>0.5)[...,None],np.stack([sh*230,sh*205,sh*130],-1),np.stack([20+0*H,np.clip(110+H,30,110),np.clip(170+H/2,60,170)],-1)); Image.fromarray(im.astype('uint8')).resize((1100,1100)).save('m.png')
