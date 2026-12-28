# The team's 3D model of 2025 (the light on its pole, and the eight kiosks of the staff's test) built again, clean, on no
# ground: python model.py scene=test|states faces=DIR [numbers=1] w= h= n= out=   Then model-ground.py lays it on the page's.
import os
exec(open(os.path.dirname(os.path.abspath(__file__))+"/../archive-restage/common.py").read())
D=A['faces']
body=mat('body','#3b3d3f',.55);dark=mat('dark','#222325',.45);man=mat('man','#f7f5f1',.6)
def lit(n):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;p=t.nodes['Principled BSDF'];i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(os.path.abspath(f'{D}/{n}.png'))
    t.links.new(i.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=1;p.inputs['Base Color'].default_value=(0,0,0,1);p.inputs['Specular IOR Level'].default_value=0;return m
def box(w,d,h,loc,m,bev=.03,par=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.scale=(w,d,h);bpy.ops.object.transform_apply(scale=True);o.location=loc;o.rotation_euler=rot;o.parent=par;o.data.materials.append(m)
    b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=5;b.limit_method='ANGLE'
    for p in o.data.polygons:p.use_smooth=True
    o.modifiers.new('n','WEIGHTED_NORMAL');return o
def face(w,h,loc,m,par,rot):
    me=bpy.data.meshes.new('f');me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]);u=me.uv_layers.new()
    for i,v in enumerate(((0,0),(1,0),(1,1),(0,1))):u.data[i].uv=v
    o=link('f',me,m);o.parent=par;o.location=loc;o.rotation_euler=rot;return o
def kiosk(x,y,lamp,shot,person=0):
    e=bpy.data.objects.new('k',None);col.objects.link(e);e.location=(x,y,0);e.rotation_euler=(0,0,math.radians(float(A.get('turn',0))))
    box(1.3,.95,1.35,(0,0,.675),body,.05,e)
    t=math.radians(-14);box(1.3,.09,.92,(0,-.12,1.83),dark,.04,e,(t,0,0))
    n=Vector((0,-math.cos(t),-math.sin(t)))*.049;face(1.17,.78,Vector((0,-.12,1.83))+n,lit(shot),e,(t,0,0))
    box(.09,.09,1.5,(.42,.22,2.0),dark,.02,e);box(.62,.16,.76,(.42,.22,3.1),dark,.035,e);face(.53,.6625,(.42,.137,3.1),lit(lamp),e,(0,0,0))
    if person:   # as the test's own figures: a round head on a cone
        px,py=-1.0*person,-.75
        bpy.ops.mesh.primitive_cone_add(vertices=128,radius1=.46,radius2=.17,depth=1.45,location=(px,py,.725));c=bpy.context.object;c.parent=e;c.data.materials.append(man);b=c.modifiers.new('b','BEVEL');b.width=.05;b.segments=6;b.limit_method='ANGLE'
        for p in c.data.polygons:p.use_smooth=True
        bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=.36,location=(px,py,1.72));s=bpy.context.object;s.parent=e;s.data.materials.append(man)
        for p in s.data.polygons:p.use_smooth=True
if A['scene']=='test':
    N=lambda k:f'lamp-{k}' if A.get('numbers') else 'lamp-call'
    X,Y=3.3,6.2
    for i,(l,s,p) in enumerate((('lamp-off','s-cart',1),(N(1),'s-help',1),('lamp-off','s-cart',-1),('lamp-open','s-start',0))):kiosk(-1.5*X+i*X-X/4,Y/2,l,s,p)
    for i,(l,s,p) in enumerate(((N(3),'s-help',1),('lamp-open','s-start',0),('lamp-open','s-start',0),(N(2),'s-help',-1))):kiosk(-1.5*X+i*X+X/4,-Y/2,l,s,p)
    size,to=float(A.get('size',14.6)),(0,-.2,1.55)
else:
    for i,(l,s) in enumerate((('lamp-open','s-start'),('lamp-2','s-second'),('lamp-1','s-coming'))):kiosk(-2.1+2.1*i,.35*i-.35,l,s)
    size,to=float(A.get('size',6.9)),(0,0,1.7)
me=bpy.data.meshes.new('g');me.from_pydata([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[],[(0,1,2,3)]);g=link('g',me,mat('g','#f1f0ed',.9));g.is_shadow_catcher=True
wl=bpy.data.worlds.new('w');sc.world=wl;wl.use_nodes=True;b=wl.node_tree.nodes['Background'].inputs;b[0].default_value=(1,1,1,1);b[1].default_value=float(A.get('sky',.75))
area((-9,-7,13),(0,0,0),6,float(A.get('sun',1500)))
d=Vector([float(v) for v in A.get('dir','-3.6,-17,8.6').split(',')]);k=cam(Vector(to)+d*2,to,50);k.data.type='ORTHO';k.data.ortho_scale=size
sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA';sc.render.resolution_x=int(A['w']);sc.render.resolution_y=int(A['h']);sc.view_settings.view_transform='Standard'
bpy.ops.render.render(write_still=True)
