import numpy as np,subprocess,os,math
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
A=(-6.1256,106.6559); K=math.cos(math.radians(A[0])); H=170.; N=768; Z=9; S='../site/'
def tx(lo): return (lo+180)/360*2**Z
def ty(la): r=math.radians(la); return (1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*2**Z
lo0,lo1=A[1]-H/111.32/K,A[1]+H/111.32/K; la0,la1=A[0]-H/110.57,A[0]+H/110.57
X0,X1,Y0,Y1=int(tx(lo0)),int(tx(lo1)),int(ty(la1)),int(ty(la0)); M=np.zeros(((Y1-Y0+1)*256,(X1-X0+1)*256))
for x in range(X0,X1+1):
    for y in range(Y0,Y1+1):
        f=f'tiles/{x}_{y}.png'
        if not os.path.exists(f): subprocess.run(['curl','-sSf','-o',f,f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png'],check=True)
        a=np.array(Image.open(f).convert('RGB')).astype(float); M[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
g=np.linspace(-H,H,N); lon=A[1]+g/111.32/K; lat=A[0]-g/110.57 # row 0 is north
px=np.array([(tx(v)-X0)*256 for v in lon]); py=np.array([(ty(v)-Y0)*256 for v in lat]); hh=map_coordinates(M,np.meshgrid(py,px,indexing='ij'),order=1); print('height',hh.min(),hh.max())
land=np.clip(gaussian_filter((hh>.3).astype(float),.8),0,1); h=np.clip(gaussian_filter(hh,.7),0,None); q=(h*10).round().astype(int)
Image.fromarray(np.dstack([q>>8,q&255,(land*255).astype(int)]).astype('uint8')).save(S+'terrain.png',optimize=False)
subprocess.run(['curl','-sSf','-o','bm.png',f'https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&LAYERS=VIIRS_Black_Marble&STYLES=&SRS=EPSG:4326&BBOX={lo0},{la0},{lo1},{la1}&WIDTH=1024&HEIGHT=1024&FORMAT=image/png&TIME=2016-01-01'],check=True)
b=np.array(Image.open('bm.png').convert('RGB')).astype(float); L=b.max(-1); print('lights',np.percentile(L,[5,50,90,99])); L=np.clip((L-np.percentile(L,45))/(255-np.percentile(L,45)),0,1); L=.34*L**1.2+.26*gaussian_filter(L,5)+.4*gaussian_filter(L,16)**1.5*(.6+.4*L); L/=L.max(); Image.fromarray((L*255).astype('uint8')).save(S+'lights.webp',quality=88)
Image.fromarray(np.hstack([(np.clip(h/2500,0,1)**.5*255).astype('uint8'),np.array(Image.fromarray((L*255).astype('uint8')).resize((N,N)))])).save('t.png')
