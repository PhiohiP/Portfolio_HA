# Real shapes around Ngurah Rai from Overture Maps, in metres from the middle of the runway: x east, z south.
import duckdb,json,struct,numpy as np
from shapely import wkb
from shapely.geometry import box,Polygon,LineString
from shapely.ops import unary_union,transform
from math import cos,radians
O=(-8.7482,115.1672); K=cos(radians(O[0])); f=lambda x,y,z=None:((np.asarray(x)-O[1])*111320*K,-(np.asarray(y)-O[0])*110574)
c=duckdb.connect(); c.execute("LOAD spatial")
q=lambda s:[(wkb.loads(bytes(r[0])),*r[1:]) for r in c.execute(s).fetchall()]
L=lambda g:transform(f,g)
polys=lambda g:[p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon']
rd=lambda cs:[int(round(v)) for p in cs for v in p[:2]]
frame=box(-5600,-6300,7300,7800)
oc=unary_union([L(g[0]) for g in q("select st_aswkb(geometry) from 'water.parquet' where subtype in('ocean','physical')")]).intersection(frame)
print('ocean',oc.area/frame.area)
land=frame.difference(oc).buffer(0)
wt=unary_union([L(g[0]).buffer(0) for g in q("select st_aswkb(geometry) from 'water.parquet' where subtype in('water','lagoon','lake','reservoir') and st_geometrytype(geometry)::varchar like '%POLY%'")]+[L(g[0]).buffer(0) for g in q("select st_aswkb(geometry) from 'land.parquet' where subtype='wetland' and st_geometrytype(geometry)::varchar like '%POLY%'")])
P=lambda g,t,a:[[rd(p.exterior.coords[:-1])]+[rd(h.coords[:-1]) for h in p.interiors if Polygon(h).area>a] for p in polys(g.simplify(t)) if p.area>a]
M={'land':P(land,4,400),'wet':P(wt.intersection(land),8,3000)}
ap=[L(g[0]) for g in q("select st_aswkb(geometry) from 'infrastructure.parquet' where class='apron'")]; M['apron']=P(unary_union(ap),1.5,100)
rw=[(L(g[0]),g[1]) for g in q("select st_aswkb(geometry),class from 'infrastructure.parquet' where class in('runway','taxiway','taxilane') and bbox.xmin>115.15 and bbox.xmax<115.19 and bbox.ymin>-8.76 and bbox.ymax<-8.735")]
M['runway']=[rd(g.coords) for g,k in rw if k=='runway']; M['taxi']=[rd(g.simplify(1.5).coords) for g,k in rw if k!='runway' and g.geom_type=='LineString']
M['gates']=[[g[1],*rd([L(g[0]).coords[0]])] for g in q("select st_aswkb(geometry),names.primary from 'infrastructure.parquet' where class='airport_gate'")]
main=('Terminal Internasional','Terminal Domestik')
B=q("select st_aswkb(geometry),names.primary,height,num_floors,class from 'building.parquet'"); T={}; S=[]; far=[]
for g,n,h,fl,k in B:
    g=L(g); p=max(polys(g),key=lambda a:a.area); x,z=p.centroid.x,p.centroid.y; r=np.hypot(x,z)
    if n in main: T[n]=[rd(p.simplify(.8).exterior.coords[:-1])]; continue
    a=p.area
    if (r<2300 and a>45) or (r<4200 and a>260):
        H=h or (fl or 0)*3.6 or (9 if a>1500 else 7 if a>400 else 4.5); H=min(H,16)
        if a>20000: H=11
        s=p.minimum_rotated_rectangle if a<350 and p.area/p.minimum_rotated_rectangle.area>.72 else p.simplify(1.5)
        S.append([round(H*2)]+rd(s.exterior.coords[:-1]))
    elif a>30: far.append((x,z,a))
M['term']=T
main_=('motorway','trunk','primary','secondary','tertiary'); R=[]
for g,k in q("select st_aswkb(geometry),class from 'segment.parquet' where subtype='road'"):
    if k in main_ or k in('residential','unclassified','service'):
        g=L(g).intersection(frame); 
        for l in (g.geoms if hasattr(g,'geoms') else [g]):
            if l.geom_type!='LineString' or l.length<30: continue
            r=np.hypot(l.centroid.x,l.centroid.y); big=k in main_
            if big or r<1900: R.append([2 if k in main_[:3] else 1 if big else 0]+rd(l.simplify(2.5).coords))
M['road']=R; M['b']=S
# everything farther away becomes a density picture: built-up share per 40 m cell
W=np.zeros((352,324)); 
for x,z,a in far:
    i,j=int((z+6300)/40),int((x+5600)/40)
    if 0<=i<352 and 0<=j<324: W[i,j]+=a/1600
import cv2; cv2.imwrite('built.png',np.clip(W*255,0,255).astype('uint8'))
json.dump(M,open('map.json','w'),separators=(',',':'))
print({k:len(v) for k,v in M.items()},len(far),len(json.dumps(M))//1000,'kB'); print(M['gates'],M['runway'])
