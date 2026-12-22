import numpy as np
from PIL import Image, ImageDraw, ImageFilter
rng=np.random.default_rng(4)
# solar cells: 6x4 with cut corners and silver lines
W,H=1024,1024; im=Image.new('RGB',(W,H),(20,22,26)); d=ImageDraw.Draw(im); nx,ny=6,8
for i in range(nx):
    for j in range(ny):
        x0,y0,x1,y1=i*W/nx+5,j*H/ny+4,(i+1)*W/nx-5,(j+1)*H/ny-4; c=16
        b=int(rng.integers(-5,6)); d.polygon([(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)],fill=(17+b,28+b,62+b*2))
        for k in range(1,14): y=y0+(y1-y0)*k/14; d.line([(x0+3,y),(x1-3,y)],fill=(40,54,92),width=1)
        for k in (.3,.7): x=x0+(x1-x0)*k; d.line([(x,y0),(x,y1)],fill=(150,156,168),width=3)
im.save('solar.png')
# radar antenna: radiating element tiles
im=Image.new('RGB',(1024,1024),(196,198,196)); d=ImageDraw.Draw(im)
for i in range(16):
    for j in range(16):
        x,y=i*64,j*64; d.rectangle([x+7,y+7,x+56,y+56],fill=(174,177,176),outline=(120,123,124)); d.ellipse([x+28,y+28,x+35,y+35],fill=(112,96,70))
for i in range(0,1025,256): d.line([(i,0),(i,1024)],fill=(70,72,74),width=5); d.line([(0,i),(1024,i)],fill=(70,72,74),width=5)
im.save('array.png')
# crinkled MLI foil: normal map from Voronoi noise
n=512; P=rng.random((900,2))*n; A=rng.normal(0,1,(900,2)); y,x=np.mgrid[0:n,0:n]; best=np.full((n,n),1e9); idx=np.zeros((n,n),int)
for k,(px,py) in enumerate(P):
    dx=np.abs(x-px); dx=np.minimum(dx,n-dx); dy=np.abs(y-py); dy=np.minimum(dy,n-dy); q=dx*dx+dy*dy; m=q<best; best[m]=q[m]; idx[m]=k
N=np.dstack([A[idx][...,0]*.15,A[idx][...,1]*.15,np.ones((n,n))]); N/=np.linalg.norm(N,axis=2,keepdims=True)
Image.fromarray(((N*.5+.5)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(2.2)).save('foil_n.png')
