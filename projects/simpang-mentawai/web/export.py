import pickle,json,base64,subprocess,re,os,sys,numpy as np; sys.path.insert(0,'sim'); from rr import *
res,W,want=pickle.load(open('/tmp/cast.pkl','rb')); 
def one(ty,q,mode,**k):
    f='/tmp/one.bin'; 
    with open(f,'wb') as g: np.array([1,200],np.int32).tofile(g); np.ones(2,np.float32).tofile(g); W[ty][q].tofile(g)
    return run(x,[f],mode,**k)[0]
x=build()
if len(sys.argv)>1:
    for ty in ('A139','AS32','A169'): print([a for a in res if a[0]==ty and abs(a[2])>150 and not a[7] and a[9]>4][:4])
    for a in [a for a in res if a[8] and a[0] in('DHC6','C208')]: r=one(a[0],a[1],'adsb'); print(a[:3],a[9],a[12],'adsb lowc',r[2],'nmac',r[3],round(r[4],2))
    sys.exit()
src=open('src/daa.c').read()
BUGS=[('turn','Turns the wrong way',"r = (dir == (DAA_N_DIR - 1)) ? 0 : (dir + 1);","r = (dir == 0) ? (DAA_N_DIR - 1) : (dir - 1);",'if (d > 0) {'),
 ('units','Feet read as metres','const float d = DAA_WC_D * DAA_BUF_D;\n    const float h = DAA_WC_H * DAA_BUF_H;','const float d = DAA_WC_D * 0.3048F;\n    const float h = DAA_WC_H * 0.3048F;',''),
 ('sign','One minus sign','(q->e + (q->ve * t)) - e','(q->e - (q->ve * t)) - e','')]
def wasm(s,name):
    d=f'/tmp/bug_{name}'; os.makedirs(d,exist_ok=True); open(d+'/daa.c','w').write(s); subprocess.run(['cp','src/daa.h',d],check=True); subprocess.run(['web/build_wasm.sh',d,d+'/x.wasm'],check=True,capture_output=True)
    subprocess.run(['gcc-14','-std=gnu99','-O1','-w',f'-I{d}',d+'/daa.c','test/test_daa.c','-lm','-o',d+'/t'],check=True); t=subprocess.run([d+'/t'],capture_output=True,text=True).stdout.strip().split('\n')[-1]; a,b=map(int,re.findall(r'\d+',t)); return base64.b64encode(open(d+'/x.wasm','rb').read()).decode(),a,b
out={'wasm':{},'bugs':[]}; w,a,b=wasm(src,'good'); assert b==0; out['wasm']['good']=w; out['checks']=a
for k,name,o,n,_ in BUGS:
    assert src.count(o)==1,k; w,a,b=wasm(src.replace(o,n),k); out['wasm'][k]=w; line=lambda s:s.split('\n')[0].strip(); out['bugs'].append(dict(id=k,name=name,old=line(o),new=line(n),failed=b,total=a+b)); print(k,b,a+b)
CAST=[('AS32',1009,'Head-on','A Super Puma helicopter is coming the other way.',470,405,315),('A139',617,'From behind','A helicopter is catching up behind you.',625,395,330),('AS50',27,'It turns','A helicopter keeps changing its mind.',430,150,25),('C208',12,'It drops','A Cessna Caravan is coming down through your height.',235,560,350),('C208',403,'The one it loses','A Cessna Caravan, fast and coming down.',690,440,318)]
by={(a[0],a[1]):a for a in res}; out['cast']=[]
from datetime import date
for ty,q,name,line,px,py,hd in CAST:
    a=by[ty,q]; s,ad=one(ty,q,'sensor',range=2000),one(ty,q,'adsb'); d=date.fromisoformat(a[12])
    out['cast'].append(dict(type=ty,craft=want[ty],name=name,line=line,px=px,py=py,hd=hd,day=f'{d.day} {d:%B} {d.year}',near={'Kuta, Badung':'Bali'}.get(a[13],a[13]),kt=a[6],track=base64.b64encode(W[ty][q].astype('<f4').tobytes()).decode()))
    print(name,'sensor lowc',s[2],'nmac',s[3],'minh',round(s[10]),'sep',round(s[4],2),'| adsb',ad[2],ad[3],round(ad[10]))
r=json.load(open('results/risk.json')); out['risk']=[dict(case=v['case'],group=v['group'],n=[round(c,3) for c in v['nmac']],l=[round(c,3) for c in v['lowc']],lim=v['limit'],fa=round(v['false_alarm'],3),v=v['verdict']) for v in r if v['group']!='product' or 1]
tr=open('results/traffic.txt').read(); mu=open('results/mutation.txt').readline(); ta=open('results/target.txt').read(); q=lambda e,t: re.search(e,t).group(1)
main={v['case']:v for v in r if v['group']=='main'}
PF=open(os.environ.get('PROOF','results/proof.txt')).read()
out['facts']=dict(days=int(q(r'fresh (\d+) days',tr)),aircraft_days=main['ADS-B In']['nmac_clusters'][1],pool=int(open('results/pool.txt').read().split()[0]),tracks=int(q(r'tracks (\d+) hours',tr)),caught=int(q(r'unit tests (\d+)',mu))+int(q(r'NASA comparison (\d+)',mu)),missed=int(q(r'MISSED (\d+)',mu)),mcdc=int(q(r'covered:100.00% of (\d+)',open('results/coverage.txt').read())),proofs=PF.count('SUCCESSFUL'),controls=PF.count('control:'),target=int(q(r'checks passed (\d+)',ta)),lines=sum(1 for l in open('src/daa.c') if l.strip()))
json.dump(out,open('web/data/data.json','w')); print(os.path.getsize('web/data/data.json'))
# flights map
import urllib.request,io,math; from PIL import Image,ImageDraw
Z=8;n=256; f=lambda la,lo:((lo+180)/360*n,(1-math.log(math.tan(math.radians(la))+1/math.cos(math.radians(la)))/math.pi)/2*n)
x0,y0=f(-5.0,105.2); x1,y1=f(-9.2,116.2); X0,Y0,X1,Y1=int(x0),int(y0),int(x1),int(y1); M=np.zeros(((Y1-Y0+1)*256,(X1-X0+1)*256))
for i in range(X0,X1+1):
    for j in range(Y0,Y1+1):
        a=np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{i}/{j}.png',timeout=60).read())).convert('RGB')).astype(float); M[(j-Y0)*256:(j-Y0+1)*256,(i-X0)*256:(i-X0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
z=np.load('traffic/tracks_id.npz'); D,L=z['data'],z['length']; S=np.r_[0,L.cumsum()]; acc=np.zeros((M.shape[0]*1,M.shape[1])); 
for i in range(len(L)):
    d=D[S[i]:S[i+1]:4]; xx=((d[:,9].astype(float)+180)/360*n-X0)*256; yy=((1-np.log(np.tan(np.radians(d[:,8].astype(float)))+1/np.cos(np.radians(d[:,8].astype(float))))/math.pi)/2*n-Y0)*256
    im=Image.new('L',(M.shape[1],M.shape[0])); ImageDraw.Draw(im).line(list(zip(xx,yy)),fill=1,width=1); acc+=np.asarray(im)
cx=lambda la,lo:((f(la,lo)[0]-X0)*256,(f(la,lo)[1]-Y0)*256); a,b=cx(-5.4,105.6); c,e=cx(-9.0,116.0); a,b,c,e=map(int,(a,b,c,e)); land=(M>.5)[b:e,a:c]; k=1-np.exp(-acc[b:e,a:c]/1.6); g=np.clip(M[b:e,a:c]/2600,0,1)
base=np.where(land[...,None],np.array([22,58,60])+g[...,None]*np.array([30,40,36]),np.array([9,30,35])); hot=np.array([255,196,140]); I=base*(1-k[...,None])+hot*k[...,None]; Image.fromarray(I.clip(0,255).astype('uint8')).save('web/data/flights.png',optimize=True); print(I.shape,{n_:[round((cx(*p)[0]-a)/(c-a),3),round((cx(*p)[1]-b)/(e-b),3)] for n_,p in dict(Jakarta=(-6.2,106.85),Bandung=(-6.9,107.6),Semarang=(-6.98,110.4),Surabaya=(-7.3,112.7),Bali=(-8.7,115.17)).items()})
