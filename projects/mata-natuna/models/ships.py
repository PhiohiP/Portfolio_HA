"""Three original generic vessels, no flag or hull number. Units: metres. Needs bpy: python ships.py"""
import bpy, math, os, sys, numpy as np
from PIL import Image, ImageFilter
import runpy
S=runpy.run_path('sats.py',run_name='lib') if False else None
src=open('sats.py').read().split('\nfor n,f,cam,t in')[0]; exec(src)
rng=np.random.default_rng(2)
def paint(n,c,k=.22,streak=1):
    a=rng.random((512,512)); a=np.array(Image.fromarray((a*255).astype('uint8')).filter(ImageFilter.GaussianBlur(5)),float); a=(a-a.min())/(a.max()-a.min())
    b=np.array(Image.fromarray((rng.random((8,512))*255).astype('uint8')).resize((512,512),Image.BICUBIC),float)/255
    v=1-k*(.6*a+.55*b*streak); im=np.clip(np.array(c)[None,None]*v[...,None],0,1); r=(a>.8)[...,None]*.5; im=im*(1-r)+np.array([.32,.17,.09])*r
    for y in range(0,512,46): im[y:y+3]*=.72
    Image.fromarray((im*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.6)).save(n)
paint('h_blue.png',(.10,.30,.47)); paint('h_white.png',(.80,.80,.76)); paint('h_green.png',(.13,.42,.36)); paint('h_red.png',(.45,.13,.10)); paint('h_navy.png',(.10,.13,.18),.12); paint('wood.png',(.46,.36,.25),.35)
def M2():
    M=mats(); 
    for k,f in dict(blue='h_blue',cream='h_white',green='h_green',anti='h_red',navy='h_navy',wood='wood').items(): M[k]=mat(k,(1,1,1),0,.62,img=f+'.png')
    M['net']=mat('net',(.05,.22,.18),0,.95); M['net2']=mat('net2',(.35,.2,.07),0,.95); M['rust']=mat('rust',(.3,.16,.09),.4,.7); M['glass']=mat('glass',(.02,.03,.04),.3,.08); M['buoy']=mat('buoy',(.9,.28,.05),0,.5); M['lamp']=mat('lamp',(1,.93,.78),0,.3)
    b=M['lamp'].node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.86,.6,1); b.inputs['Emission Strength'].default_value=4
    cols=[('c1',(.42,.12,.09)),('c2',(.10,.22,.36)),('c3',(.55,.55,.52)),('c4',(.13,.32,.24)),('c5',(.62,.36,.10))]
    for k,c in cols: M[k]=mat(k,c,.1,.6)
    return M
def hull(M,L,B,D,draft,bow,stern,col,rail,bul=.8,box_=.22,fine=2.2,boot=.35):
    N,K=34,10; V=[];F=[];mi=[];uv=[]
    def sec(t):
        w=B/2*min(1,(1-t)*fine)**.62*(.80+.20*min(1,t*4)); z1=D+bow*max(0,(t-.45)/.55)**2.2+stern*max(0,(.35-t)/.35)**2; z0=-draft*(1-max(0,(t-.72)/.28)**2.4*1.15); return max(w,.03),z0,z1
    for i in range(N+1):
        t=i/N; w,z0,z1=sec(t); e=box_+.75*max(0,(t-.5)/.5)
        for s in (1,-1):
            for j in range(K+1):     # row 3 always sits on the paint line, to keep it straight
                zb=min(max(boot,z0+.02),z1-.1); z=z0+(zb-z0)*j/3 if j<=3 else zb+(z1-zb)*(j-3)/(K-3); v=(z-z0)/(z1-z0)
                V.append((-L/2+L*t+(.05*L*v*max(0,(t-.8)/.2)),s*w*(v**e),z))
    idx=lambda i,s,j:i*2*(K+1)+s*(K+1)+j
    for i in range(N):
        for s in (0,1):
            for j in range(K):
                q=[idx(i,s,j),idx(i+1,s,j),idx(i+1,s,j+1),idx(i,s,j+1)]; F.append(q if s==0 else q[::-1]); mi.append(0 if j<3 else 2 if j==K-1 else 1)
    for j in range(K): F.append([idx(0,0,j),idx(0,0,j+1),idx(0,1,j+1),idx(0,1,j)]); mi.append(0 if j<3 else 1)
    for i in range(N):                       # deck below the bulwark
        n=len(V); 
        for ii in (i,i+1):
            t=ii/N; w,z0,z1=sec(t); x=-L/2+L*t
            for s in (1,-1): V.append((x,s*w*.97,z1-bul))
        F.append([n,n+1,n+3,n+2]); mi.append(3)
    me=bpy.data.meshes.new('hull'); me.from_pydata(V,[],F); me.update(); u=me.uv_layers.new()
    for p in me.polygons:
        p.material_index=mi[p.index]; p.use_smooth=mi[p.index]!=3
        for li in p.loop_indices: c=me.vertices[me.loops[li].vertex_index].co; u.data[li].uv=(c.x/6,(c.y if mi[p.index]==3 else c.z)/3)
    o=bpy.data.objects.new('hull',me); bpy.context.collection.objects.link(o)
    for m in (M['anti'],M[col],M[rail],M['wood']): me.materials.append(m)
    so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.07; so.offset=0
    return lambda t:sec(t)
def windows(M,x,y,z,w,n,h=.6,side=0,gap=.16):
    for i in range(n):
        a=-w/2+(i+.5)*w/n; box('win',((w/n-gap),.03,h) if side else (.03,(w/n-gap),h),((x+a),y,z) if side else (x,y+a,z),M['glass'],0)
def house(M,x,z,l,b,h,m,roof,over=.35,n=4):
    box('house',(l,b,h),(x,0,z+h/2),M[m],.04,.3); box('roof',(l+over*2,b+over*2,.12),(x-.1,0,z+h+.06),M[roof],.03,.3); windows(M,x+l/2+.01,0,z+h*.66,b*.92,n)
    for s in (-1,1): windows(M,x,s*(b/2+.01),z+h*.66,l*.8,max(2,int(l/1.1)),.55,1)
def net(M,c,r,k,m='net'):
    for i in range(k):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=r*rng.uniform(.55,1),location=(c[0]+rng.normal(0,r*.7),c[1]+rng.normal(0,r*.8),c[2]+rng.uniform(0,.25)*r)); o=bpy.context.object; o.scale=(1.25,1.1,.55); o.data.materials.append(M[m if i%4 else 'net2'])
def tyres(M,xs,y,z):
    for x in xs:
        for s in (-1,1): bpy.ops.mesh.primitive_torus_add(major_radius=.36,minor_radius=.13,major_segments=16,minor_segments=8,location=(x,s*y(x),z),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(M['black'])
def rig(M,p): 
    for a,b,r in p: rod('rig',a,b,r,M['rust'] if r>.05 else M['black'])
def trawler():                               # wooden trawler, about 24 m
    M=M2(); L=24; sec=hull(M,L,6.4,1.75,1.7,2.3,.55,'blue','cream'); z=1.0
    house(M,-5.4,z+.1,6.4,4.3,2.3,'cream','blue'); house(M,-4.2,z+2.55,3.1,3.3,2.0,'cream','blue',.45,5)
    box('win2',(1.0,.9,.7),(-7.6,0,z+2.9),M['cream'],.03,.3); cyl('stack',.24,1.7,(-7.2,1.1,z+3.3),M['black'])
    rig(M,[((1.6,0,z),(1.6,0,z+7.4),.12),((-8.9,1.7,z),(-8.9,1.7,z+4.2),.1),((-8.9,-1.7,z),(-8.9,-1.7,z+4.2),.1),((-8.9,-1.9,z+4.2),(-8.9,1.9,z+4.2),.1),((1.6,0,z+1.6),(7.2,2.4,z+5.4),.08),((1.6,0,z+1.6),(7.2,-2.4,z+5.4),.08),((1.6,0,z+7.3),(11.6,0,z+3.0),.02),((1.6,0,z+7.3),(-8.9,1.7,z+4.2),.02),((1.6,0,z+7.3),(-8.9,-1.7,z+4.2),.02),((1.6,0,z+7.3),(7.2,2.4,z+5.4),.02),((1.6,0,z+7.3),(7.2,-2.4,z+5.4),.02)])
    cyl('winch',.42,2.4,(-.6,0,z+.7),M['rust'],(math.pi/2,0,0)); 
    for s in (-1,1): cyl('fl',.62,.08,(-.6,s*1.2,z+.7),M['rust'],(math.pi/2,0,0)); cyl('fl2',.25,.5,(-8.9,s*.8,z+3.9),M['rust'],(math.pi/2,0,0))
    net(M,(4.2,0,z+.45),.95,11); net(M,(-10.2,0,z+.55),.7,6)
    box('hatch',(1.6,1.6,.5),(7.0,0,z+.55),M['wood'],.04,.3)
    for i in range(7): bpy.ops.mesh.primitive_uv_sphere_add(radius=.2,location=(2.2+rng.uniform(-.4,.6),rng.uniform(-2.1,2.1),z+.25),segments=12,ring_count=8); bpy.context.object.data.materials.append(M['buoy'])
    for i in range(3): cyl('drum',.29,.85,(8.4,-.7+i*.7,z+1.0),M['c2'])
    tyres(M,(-7,-3,1,5),lambda x:sec((x+12)/24)[0]*.98+.1,.95)
    for p in ((1.6,0,z+7.5),(-5.8,0,z+5.0)): box('lamp',(.2,.2,.2),p,M['lamp'],0)
    rod('ant',(-4.6,.9,z+4.6),(-4.6,.9,z+7.4),.03,M['white']); box('radar',(.18,1.3,.14),(-4.0,0,z+5.5),M['white'],.02); cyl('rm',.06,.8,(-4.0,0,z+5.05),M['alu'])
def local():                                 # local fishing boat, about 15 m, with lamps
    M=M2(); L=15; sec=hull(M,L,3.7,1.1,1.0,1.9,.7,'cream','green',.55); z=.6
    house(M,-2.9,z,3.6,2.4,1.9,'green','cream',.3,3); box('canopy',(5.0,3.1,.08),(1.6,0,z+2.55),M['c2'],.02)
    rig(M,[((x,s*1.3,z),(x,s*1.3,z+2.55),.04) for x in (-.7,1.4,3.3) for s in (-1,1)]+[((-.9,0,z),(-.9,0,z+5.2),.07),((-.9,0,z+5.1),(6.9,0,z+2.2),.018),((-.9,0,z+5.1),(-7,0,z+1.2),.018)])
    for i in range(6):
        for s in (-1,1): box('lamp',(.22,.16,.2),(-.4+i*.8,s*1.55,z+2.36),M['lamp'],0)
    net(M,(1.6,0,z+.2),.5,7); net(M,(-6.0,0,z+.35),.42,4)
    for i in range(3): box('crate',(.7,.5,.38),(3.9,-.5+i*.5,z+.35),M['c3'],.02)
    rod('ant',(-2.9,.5,z+2),(-2.9,.5,z+4),.02,M['white']); cyl('vms',.12,.14,(-2.4,-.5,z+2.1),M['white'])
    tyres(M,(-3,1),lambda x:sec((x+7.5)/15)[0]*.98+.08,.55)
def cargo():                                 # feeder container ship, about 130 m
    M=M2(); L=130; hull(M,L,20,9.5,6.5,4.2,.6,'navy','navy',1.2,.12,4.6,1.2); z=8.6
    box('acc',(11,17,17),(-49,0,z+8.5),M['cream'],.15,.05); box('br',(8,20.5,3.1),(-47.5,0,z+18.4),M['cream'],.1,.05); windows(M,-43.4,0,z+18.8,19.6,14,1.1,0,.3)
    for f in range(5): windows(M,-43.45,0,z+2.4+f*3,15,8,.9,0,1.0)
    box('stack',(6,5,8),(-57.5,0,z+13),M['c2'],.2); rod('mast',(-47,0,z+20),(-47,0,z+28),.25,M['white']); box('radar',(.5,4.5,.5),(-47,0,z+25),M['white'],0); rod('fm',(58,0,z+3),(58,0,z+15),.3,M['white'])
    for i in range(12):
        x=-37+i*7.2
        if i in (4,8): rig(M,[((x-3.4,s*8.5,z),(x-3.4,s*8.5,z+13),.3) for s in (-1,1)])
        for j in range(7):
            for k in range(int(rng.integers(2,5))):
                if abs((j-3)*2.55)>9-max(0,i-8)*2: continue
                box('box',(6.1,2.44,2.55),(x,(j-3)*2.55,z+1.4+k*2.6),M['c'+str(int(rng.integers(1,6)))],0)
    for p in ((-47,0,z+28.4),(58,0,z+15.3)): box('lamp',(.8,.8,.8),p,M['lamp'],0)
C=dict(trawler=(trawler,(23,-25,8),(0,0,2.2)),local=(local,(14,-16,5.5),(0,0,1.2)),cargo=(cargo,(115,-125,42),(0,0,9)))
for n,(f,cam,t) in C.items():
    clear(); f(); bpy.ops.object.select_all(action='SELECT'); bpy.context.view_layer.objects.active=bpy.data.objects['hull']; bpy.ops.object.convert(target='MESH')
    for o in bpy.context.selected_objects:
        for u in list(o.data.uv_layers): u.name='UVMap'
    bpy.ops.object.join(); o=bpy.context.object; o.name=n; bpy.ops.object.transform_apply()
    print('SHIP',n,len(o.data.polygons)); bpy.ops.export_scene.gltf(filepath=os.path.abspath(f'../{n}.glb'),export_format='GLB',use_selection=True,export_image_format='JPEG',export_jpeg_quality=80)
    bpy.ops.mesh.primitive_plane_add(size=900); bpy.context.object.data.materials.append(mat('sea',(.02,.05,.06),0,.18)); s=100 if n=='cargo' else 14
    bpy.context.scene.render.engine='CYCLES'; sc=.0
    _r=render
    k=(28 if n=='cargo' else 5 if n=='trawler' else 3.2)
    def rr(p,cam,tgt):
        s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=28; s.cycles.use_denoising=False; s.render.resolution_x=760; s.render.resolution_y=480; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.45,.55,1)
        bpy.ops.object.light_add(type='SUN',rotation=(.9,.2,.6)); bpy.context.object.data.energy=3
        bpy.ops.object.camera_add(location=cam); c=bpy.context.object; c.rotation_euler=(Vector(tgt)-Vector(cam)).to_track_quat('-Z','Y').to_euler(); c.data.lens=50; c.data.clip_end=2000; s.camera=c; s.view_settings.view_transform='AgX'; s.render.filepath=p; bpy.ops.render.render(write_still=True)
    rr(os.path.abspath(n+'.png'),cam,t)
