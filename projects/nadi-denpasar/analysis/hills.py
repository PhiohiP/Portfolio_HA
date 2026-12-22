import numpy as np,cv2,urllib.request,json,os
from math import *
O=(-8.7482,115.1672)
def tile(z,x,y):
    f=f't_{z}_{x}_{y}.png'
    if not os.path.exists(f): open(f,'wb').write(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',timeout=60).read())
    a=cv2.imread(f)[:,:,::-1].astype(float); return a[:,:,0]*256+a[:,:,1]+a[:,:,2]/256-32768
def sampler(z,la0,la1,lo0,lo1):
    n=2**z; X=lambda lo:(lo+180)/360*n; Y=lambda la:(1-asinh(tan(radians(la)))/pi)/2*n
    x0,x1,y0,y1=int(X(lo0)),int(X(lo1)),int(Y(la1)),int(Y(la0)); M=np.vstack([np.hstack([tile(z,x,y) for x in range(x0,x1+1)]) for y in range(y0,y1+1)]); print(z,M.shape,M.max())
    def s(la,lo):
        la=np.asarray(la,float); u=((np.asarray(lo)+180)/360*n-x0)*256-.5; v=((1-np.arcsinh(np.tan(np.radians(la)))/pi)/2*n-y0)*256-.5; return cv2.remap(M.astype('float32'),u.astype('float32'),v.astype('float32'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return s
K=cos(radians(O[0])); S=sampler(10,-9.6,-7.9,114.3,116.1)
az=np.radians(np.arange(720)*.5); L=[]
for a,b in((7000,16000),(16000,38000),(38000,100000)):
    r=np.arange(a,b,120.)[:,None]; la=O[0]+r*np.cos(az)/110574; lo=O[1]+r*np.sin(az)/(111320*K); h=np.maximum(S(la,lo),0)-r*r/(2*6371000*7/6); e=np.degrees(np.arctan2(h-15,r)).max(0); L.append([round(max(v,-.3),2) for v in e]); print(a,e.max(),np.argmax(e)*.5)
json.dump(L,open('horizon.json','w'),separators=(',',':'))
# ground heights every 60 m under the model
S=sampler(13,-8.83,-8.68,115.10,115.25); xs=np.arange(-5600,7301,60.); zs=np.arange(-6300,7801,60.); X,Z=np.meshgrid(xs,zs); H=np.maximum(S(O[0]-Z/110574,O[1]+X/(111320*K)),0); H=cv2.GaussianBlur(H,(0,0),1.2); r=np.hypot(np.maximum(np.abs(X)-1700,0),np.maximum(np.abs(Z)-900,0)); H*=np.clip(r/1500,0,1); print(H.shape,H.max()); cv2.imwrite('height.png',np.clip(H,0,255).astype('uint8'))
