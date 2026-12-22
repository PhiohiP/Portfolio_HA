import cv2,numpy as np; from scipy import ndimage as nd
P='/home/claude/as/ph/'; O='/home/claude/nd/site/mat/'; import os; os.makedirs(O,exist_ok=True)
rd=lambda f,g=0:cv2.imread(f,0 if g else 1).astype(np.float32)/255
def hexc(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in(4,2,0)],np.float32)
lin=lambda c:np.power(c,2.2); srgb=lambda c:np.power(np.clip(c,0,1),1/2.2)
def tint(i,c,keep=.35,gain=1.,sat=1.):
    """move a photo to a colour but keep its light and dark, and some of its own hue"""
    l=lin(i); g=(l@np.array([.07,.72,.21],np.float32)); m=l.reshape(-1,3).mean(0); t=lin(hexc(c)); a=(g/g.mean())[...,None]*t; b=l/m*t; return srgb((a*(1-keep)+b*keep)*gain)
def out(n,d,nm=None,r=None,s=1024,q=82):
    w=lambda f,i:cv2.imwrite(f,(np.clip(cv2.resize(i,(s,s),interpolation=cv2.INTER_AREA),0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])
    w(O+n+'.webp',d)
    if nm is not None:
        if r is not None: nm=nm.copy(); nm[...,0]=cv2.resize(r,nm.shape[1::-1])      # blue holds roughness: z is rebuilt in the shader
        w(O+n+'_n.webp',nm)
    print(n,round(os.path.getsize(O+n+'.webp')/1024),'KB')
def photo(n,a,c,keep=.35,gain=1.,ao=.6,s=1024,contrast=1.):
    d=rd(P+a+'_Diffuse.jpg'); 
    if contrast!=1: d=np.clip((d-d.mean((0,1)))*contrast+d.mean((0,1)),0,1)
    d=tint(d,c,keep,gain); d*=(1-ao+ao*rd(P+a+'_AO.jpg',1)[...,None]); out(n,d,rd(P+a+'_nor_gl.jpg'),rd(P+a+'_Rough.jpg',1),s)
photo('brick','brick_wall_10','#b9714e',.25,1.12,contrast=.8); photo('tile','clay_roof_tiles_02','#a4553a',.55,.95); photo('road','asphalt_02','#6d6c70',.3); photo('stone','granite_tile_03','#a59c90',.4); photo('floor','marble_01','#c9b79c',.6,ao=.4)
photo('wood','wood_floor_deck','#7b4a2c',.4); photo('plaster','grey_plaster_03','#eadcc4',.1,ao=0,s=512,contrast=.13); photo('ijuk','thatch_roof_angled','#2c2520',.3,s=512); photo('statue','mossy_sandstone','#8d877a',.5,s=512); photo('grass','leafy_grass','#6f8f3c',.35,1.0); photo('bark','palm_tree_bark','#9a8a78',.5,s=512); photo('bark2','bark_willow','#7a6552',.5,s=512); photo('pave','volcanic_herringbone_01','#6f6660',.5)
def carve(n,k,photo,base,hi,lo,rough,depth,gold=0,s=1024):
    m=rd(f'/home/claude/as/patra_{k}.png',1); N=2048; m2=np.tile(m,(2,2))[N//2:N//2+N+0,N//2:N//2+N] if 0 else m
    d=nd.distance_transform_edt(np.pad(m>.5,64,mode='wrap'))[64:-64,64:-64].astype(np.float32); r=np.minimum(d/18,1); h=np.sqrt(np.clip(1-(1-r)**2,0,1))
    # a fine vein on every leaf, and small beads in the ground
    y,x=np.mgrid[0:N,0:N].astype(np.float32); bead=np.clip(1-np.hypot((x/32)%1-.5,(y/32+.5*((x//32)%2))%1-.5)*3.4,0,1)**.6; far=nd.distance_transform_edt(np.pad(m<.5,64,mode='wrap'))[64:-64,64:-64]>14
    h=np.where(m>.5,.25+h*.75-.10*np.clip((d-20)/8,0,1),bead*.16*far); ed=np.minimum.reduce([x,N-1-x,y,N-1-y]); fr=np.clip(1-np.abs(ed-26)/16,0,1)**.5*.8; h=np.maximum(h*np.clip((ed-44)/10,0,1),fr)
    ph=rd(P+photo+'_Diffuse.jpg',1); ph=cv2.resize(ph,(N,N)); ph=ph/ph.mean(); hh=h*depth+(ph-1)*.05*depth; hh=cv2.GaussianBlur(hh,(0,0),1.6); gx=cv2.Sobel(np.pad(hh,8,mode='wrap'),cv2.CV_32F,1,0,ksize=3)[8:-8,8:-8]/8;gy=cv2.Sobel(np.pad(hh,8,mode='wrap'),cv2.CV_32F,0,1,ksize=3)[8:-8,8:-8]/8; nz=1/np.sqrt(gx*gx+gy*gy+1); nm=np.dstack([nz*.5+.5,gy*nz*.5+.5,-gx*nz*.5+.5])
    ao=np.clip(1-(cv2.GaussianBlur(h,(0,0),22)-h)*1.7,.25,1.15); t=np.clip(h,0,1)[...,None]; c=lin(hexc(lo))*(1-t)+lin(hexc(hi))*t; c=c*(.55+.45*np.clip(ph,.3,1.8))[...,None]*ao[...,None]; ro=np.clip(rough[0]*(1-t[...,0])+rough[1]*t[...,0]+(ph-1)*.12,0.05,1); out(n,srgb(c),nm,ro,s,84)
carve('paras',1,'mossy_sandstone','','#bdb3a2','#6a6257',(.95,.8),30); carve('gold',1.5,'grey_plaster_03','','#f2c45e','#5a2413',(.8,.30),34); carve('wood3',1.1,'wood_floor_deck','','#a8683a','#3c2012',(.8,.5),28)
