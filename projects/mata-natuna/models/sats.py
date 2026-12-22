"""Original concept models, not copies of any real satellite. Needs bpy: python sats.py"""
import bpy, math, sys
from mathutils import Vector
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(n,c,metal=0.,rough=.5,img=None,nrm=None,ns=1.,emit=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    if img: q=t.nodes.new('ShaderNodeTexImage'); q.image=bpy.data.images.load(f'//{img}' if bpy.data.filepath else __import__('os').path.abspath(img)); t.links.new(q.outputs[0],b.inputs['Base Color'])
    if nrm:
        q=t.nodes.new('ShaderNodeTexImage'); q.image=bpy.data.images.load(__import__('os').path.abspath(nrm)); q.image.colorspace_settings.name='Non-Color'
        k=t.nodes.new('ShaderNodeNormalMap'); k.inputs[0].default_value=ns; t.links.new(q.outputs[0],k.inputs[1]); t.links.new(k.outputs[0],b.inputs['Normal'])
    return m
def mats():
    return dict(gold=mat('foil_gold',(.83,.52,.16),1,.28,nrm='foil_n.png'),silver=mat('foil_silver',(.72,.73,.75),1,.3,nrm='foil_n.png'),
      solar=mat('solar',(1,1,1),.35,.22,img='solar.png'),array=mat('array',(1,1,1),.15,.5,img='array.png'),alu=mat('alu',(.55,.57,.6),1,.35),
      black=mat('black',(.025,.027,.03),.2,.45),white=mat('white',(.82,.83,.84),0,.4),osr=mat('radiator',(.78,.82,.88),.9,.08),copper=mat('copper',(.7,.33,.16),1,.35),lens=mat('lens',(.01,.012,.03),.6,.05))
def box(n,s,l,m,bev=.006,uv=1.,r=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=l,rotation=r); o=bpy.context.object; o.name=n; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    u=o.data.uv_layers.active.data
    for p in o.data.polygons:          # box UVs in metres, times texel density
        a=[abs(v) for v in p.normal]; k=a.index(max(a)); ax=[i for i in range(3) if i!=k]
        for li in p.loop_indices:
            c=o.data.vertices[o.data.loops[li].vertex_index].co; u[li].uv=(c[ax[0]]*uv+.5,c[ax[1]]*uv+.5)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2; b.limit_method='ANGLE'
    o.data.materials.append(m); return o
def cyl(n,r,h,l,m,rot=(0,0,0),r2=None,v=28):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=l,rotation=rot,vertices=v)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r2,depth=h,location=l,rotation=rot,vertices=v,end_fill_type='NOTHING')
    o=bpy.context.object; o.name=n; o.data.materials.append(m); bpy.ops.object.shade_auto_smooth() if hasattr(bpy.ops.object,'shade_auto_smooth') else None; return o
def rod(n,a,b,r,m):
    a,b=Vector(a),Vector(b); d=b-a; o=cyl(n,r,d.length,(a+b)/2,m,v=10); o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); return o
def wing(M,x0,sg,n,w,h,z,y=0):
    for i in range(n):
        x=x0+sg*(w/2+i*(w+.03)); box(f'panel{sg}{i}',(w,h,.016),(x,y,z),M['solar'],.003,1/w); box(f'back{sg}{i}',(w*.985,h*.985,.006),(x,y,z-.012),M['black'],0)
        for q in (-.3,.3): rod(f'rib{sg}{i}{q}',(x-w/2,y+q*h,z-.022),(x+w/2,y+q*h,z-.022),.008,M['alu'])
        for q in (-.36,.36): cyl(f'hinge{sg}{i}{q}',.013,.07,(x-sg*(w/2+.015),y+q*h,z),M['alu'],(math.pi/2,0,0),v=12)
def tracker(M,l,r):
    cyl('st_base',.045,.05,l,M['alu'],r); v=Vector((0,0,1)); v.rotate(__import__('mathutils').Euler(r)); c=Vector(l)
    cyl('st_baffle',.036,.13,c+v*.09,M['black'],r,.062); cyl('st_lens',.03,.004,c+v*.028,M['lens'],r)
def thruster(M,l,r,s=1):
    cyl('noz',.05*s,.08*s,l,M['copper'],r,.022*s)
def sar():
    M=mats(); box('bus',(1.0,.62,.56),(0,0,.36),M['gold'],.012,2.2)
    for x in (-.51,.51): box('frame',(.022,.65,.59),(x,0,.36),M['alu'],.004)
    for y in (-.325,.325):
        for z in (.08,.64): rod('rail',(-.51,y,z),(.51,y,z),.012,M['alu'])
    box('rad1',(.56,.014,.36),(-.12,.322,.37),M['osr'],.002); box('rad2',(.56,.014,.36),(-.12,-.322,.37),M['osr'],.002)
    for i in range(5):                     # five-panel radar antenna, facing Earth (-Z)
        x=(i-2)*.68; box(f'sar{i}',(.66,.74,.035),(x,0,-.02),M['array'],.004,1.5); box(f'sarb{i}',(.62,.68,.03),(x,0,.013),M['silver'],.004,2.5)
        for y in (-.24,.24): box('tr',(.5,.1,.028),(x,y,.04),M['black'],.003)
        if i<4:
            for y in (-.28,.28): cyl('hj',.018,.09,(x+.34,y,.012),M['alu'],(math.pi/2,0,0),v=12)
    for sx in (-1,1):
        for y in (-.26,.26): rod('strut',(sx*.5,y*1.05,.46),(sx*1.22,y,.03),.011,M['alu'])
    for sg in (-1,1):
        rod('boom',(sg*.5,0,.6),(sg*.74,0,.72),.02,M['alu']); wing(M,sg*.74,sg,2,.78,.86,.72)
    tracker(M,(.2,.2,.66),(-.6,.25,0)); tracker(M,(-.22,.2,.66),(-.6,-.25,0))
    box('deck',(.9,.54,.02),(0,0,.65),M['silver'],.004,2.4); cyl('gps1',.035,.02,(.36,-.18,.67),M['white']); cyl('gps2',.035,.02,(-.36,-.18,.67),M['white'])
    cyl('xb_mast',.02,.12,(0,-.17,.71),M['alu']); cyl('xb_dish',.03,.07,(0,-.17,.8),M['white'],(0,0,0),.12,40)
    thruster(M,(.56,.13,.36),(0,-math.pi/2,0)); thruster(M,(.56,-.13,.36),(0,-math.pi/2,0)); cyl('tank',.1,.2,(-.56,0,.36),M['silver'],(0,math.pi/2,0)); cyl('adapter',.17,.03,(.525,0,.36),M['alu'],(0,math.pi/2,0),v=40)
def rf():
    M=mats(); box('bus',(.46,.46,.4),(0,0,.2),M['gold'],.01,3.6)
    for x in (-.23,.23):
        for y in (-.23,.23): box('rail',(.022,.022,.44),(x,y,.2),M['alu'],.003)
    for z in (-.01,.41): box('plate',(.48,.48,.014),(0,0,z),M['alu'],.003)
    for y in (-.236,.236): box('body_solar',(.38,.008,.33),(0,y,.2),M['solar'],.001,2.6)
    box('rad',(.008,.3,.28),(-.236,0,.2),M['osr'],.001)
    for i in range(2):
        for j in range(2): box('patch',(.17,.17,.014),((i-.5)*.2,(j-.5)*.2,-.028),M['white'],.004); box('patchc',(.11,.11,.004),((i-.5)*.2,(j-.5)*.2,-.037),M['copper'],.001)
    for a in range(4):                     # four slanted rod antennas for reception
        t=math.pi/4+a*math.pi/2; c,s=math.cos(t),math.sin(t); rod('mono',(c*.31,s*.31,-.02),(c*.78,s*.78,-.42),.007,M['copper']); cyl('feed',.018,.05,(c*.31,s*.31,-.02),M['black'],v=14)
    for sg in (-1,1): rod('boom',(sg*.23,0,.4),(sg*.31,0,.43),.013,M['alu']); wing(M,sg*.31,sg,2,.42,.5,.43)
    tracker(M,(.1,.12,.44),(-.5,.3,0)); cyl('gps',.032,.018,(-.12,-.12,.43),M['white']); cyl('sb',.012,.16,(.14,-.14,.5),M['white']); thruster(M,(.265,0,.2),(0,-math.pi/2,0),.7)
def render(p,cam,tgt,lens=50):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=40; s.cycles.use_denoising=False; s.render.resolution_x=900; s.render.resolution_y=560
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.07,.1,1)
    for l,e,sz in (((4,-4,5),900,1.5),((-5,-1,1),160,4),((0,5,3),220,3)):
        bpy.ops.object.light_add(type='AREA',location=l); o=bpy.context.object; o.data.energy=e; o.data.size=sz; o.rotation_euler=(Vector(tgt)-Vector(l)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(location=cam); c=bpy.context.object; c.rotation_euler=(Vector(tgt)-Vector(cam)).to_track_quat('-Z','Y').to_euler(); c.data.lens=lens; s.camera=c; s.view_settings.view_transform='AgX'; s.render.filepath=p; bpy.ops.render.render(write_still=True)
for n,f,cam,t in (('sar',sar,(3.4,-4.2,-1.5),(0,0,.3)),('rf',rf,(1.7,-2.3,-.9),(0,0,.12))):
    clear(); f()
    bpy.ops.object.select_all(action='SELECT'); bpy.context.view_layer.objects.active=bpy.data.objects['bus']; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); o=bpy.context.object; o.name=n; bpy.ops.object.transform_apply()
    print(n,len(o.data.polygons)); bpy.ops.export_scene.gltf(filepath=f'../{n}.glb',export_format='GLB',use_selection=True,export_image_format='JPEG',export_jpeg_quality=85)
    render(__import__('os').path.abspath(f'{n}.png'),cam,t)
