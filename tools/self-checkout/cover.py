# The self-checkout's cover: one kiosk in the dark, whole, its screen and the light over it the only bright things, as
# TypeLab's display is (tools/typelab-hero/scene.py). python cover.py shot=ui.png light=light.png w= h= n= out= [lens= to= turn=]
# What staff see: python cover.py scene=row dir=DIR w= h= n= out= [dim=1, the light of number 1 at its blink]
import os
exec(open(os.path.dirname(os.path.abspath(__file__))+"/../archive-restage/common.py").read())
V=lambda k,d:Vector([float(x) for x in A.get(k,d).split(",")])
def plate(name,w,h,r,dep,bev,m,parent,loc):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';s=cu.splines.new('POLY');pts=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):pts+=[(cx+r*math.cos(math.radians(a0+90*i/24)),cy+r*math.sin(math.radians(a0+90*i/24))) for i in range(25)]
    s.points.add(len(pts)-1)
    for p,v in zip(s.points,pts):p.co=(*v,0,1)
    s.use_cyclic_u=True;cu.extrude=dep/2-bev;cu.bevel_depth=bev;cu.bevel_resolution=6;cu.offset=-bev;o=link(name,cu,m);o.parent=parent;o.location=loc;return o
def round_(name,r,z0,z1,m,base,y=0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=160,radius=r,depth=z1-z0,location=(0,y,(z0+z1)/2));o=bpy.context.object;o.name=name;o.data.materials.append(m);o.parent=base
    b=o.modifiers.new('b','BEVEL');b.width=.012;b.segments=4;b.limit_method='ANGLE'
    for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
    return o
case=mat('case','#26272a',.34,.85);glass=mat('glass','#050506',.14,0,.6)
w=3.6;sw=w*.95;sh=sw*694/970;h=sh+w*.05;Z=float(A.get('stand',1.0));top=Z+h;lh,lw=.86,.68;gap=float(A.get('gap',.3));lz=top+gap+lh/2
def screen(name,sw,sh,m,parent,z):
    me=bpy.data.meshes.new(name);me.from_pydata([(-sw/2,-sh/2,z),(sw/2,-sh/2,z),(sw/2,sh/2,z),(-sw/2,sh/2,z)],[],[(0,1,2,3)]);u=me.uv_layers.new()
    for i,v in enumerate(((0,0),(1,0),(1,1),(0,1))):u.data[i].uv=v
    o=link(name,me,m);o.parent=parent;return o
E=float(A.get('emit',1.14))
def lit(name,shot,E=E):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;p=n.nodes['Principled BSDF'];t=n.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.abspath(shot));t.interpolation='Cubic'
    n.links.new(t.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=E;p.inputs['Base Color'].default_value=(.01,.01,.01,1);p.inputs['Roughness'].default_value=.2;return m
def kiosk(at,turn,shot,light,e=None):
    base=bpy.data.objects.new('base',None);col.objects.link(base);base.location=(*at,0);base.rotation_euler=(0,0,math.radians(turn))
    head=bpy.data.objects.new('head',None);col.objects.link(head);head.parent=base;head.location=(0,0,Z+h/2);head.rotation_euler=(math.radians(90-5),0,0)
    plate('body',w,h,.12,.14,.02,case,head,(0,0,-.07));plate('glass',w-.03,h-.03,.105,.012,.003,glass,head,(0,0,.003))
    screen('screen',sw,sh,lit('scr',shot,e or E),head,.0105)
    # the light over it: its post, its case, its yellow face and the number, all a part of the kiosk
    round_('post',.035,top-.1,top+gap+.04,case,base,.06)
    lamp=bpy.data.objects.new('lamp',None);col.objects.link(lamp);lamp.parent=base;lamp.location=(0,.0,lz);lamp.rotation_euler=(math.radians(90),0,0)
    plate('lampcase',lw,lh,.05,.14,.015,case,lamp,(0,0,-.075))
    screen('face',lw-.06,lh-.06,lit('yel',light),lamp,.002)
    # its foot
    round_('stem',.11,.05,Z+.5,case,base,.16);round_('foot',.86,0,.05,case,base,.1)
D=A.get('dir','.');row=A.get('scene')=='row'
if row:   # what staff see: one line of eight going back into the dark, the three that call lit, the others only a green light
    for i,s in enumerate(A.get('line','2,free,1,free,free,3,free,free').split(',')):
        x,y=V('from','3.9,-5,0').xy+V('step','-1.75,3.1,0').xy*i;u={'free':'cart','1':'first','2':'ui','3':'third'}[s]
        kiosk((x,y),float(A.get('turn',14)),f'{D}/{u}.png',f'{D}/{"dim" if s=="1" and A.get("dim") else s}.png',float(A.get('rest',.1)) if s=='free' else None)
else:
    kiosk((0,0),float(A.get('turn',14)),A['shot'],A['light'])
    for i,q in enumerate(x for x in A.get('behind','').split(';') if x):   # the store's others, out of focus: free, or 1
        x,y,s=q.split(',');kiosk((float(x),float(y)),float(A.get('turn',14)),f'{D}/{"stuck" if s=="free" else "first"}.png',f'{D}/{s}.png',float(A.get('rest',.1)) if s=='free' else None)
# the room
st=mat('set','#1b1c1e',float(A.get('floor',.22 if row else .62)));st.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=float(A.get('shine',.5));me=bpy.data.meshes.new('cove');R=2.6;B=30 if row or A.get('behind') else 7;pr=[(-40,0),(B-R,0)]+[(B-R+R*math.sin(math.pi/2*i/40),R-R*math.cos(math.pi/2*i/40)) for i in range(41)]+[(B,40)];v=[];q=[]
for y,z in pr:v+=[(-60,y,z),(60,y,z)]
for i in range(len(pr)-1):q.append((2*i,2*i+1,2*i+3,2*i+2))
me.from_pydata(v,[],q)
for x in me.polygons:x.use_smooth=True
link('cove',me,st)
wl=bpy.data.worlds.new('w');sc.world=wl;wl.use_nodes=True;b=wl.node_tree.nodes['Background'].inputs;b[0].default_value=lin('#cfd8ea');b[1].default_value=.012
only=bpy.data.collections.new('kiosk')
for o in list(sc.objects):
    if o.type in('MESH','CURVE','FONT') and o.name!='cove':only.objects.link(o)
def edge(*a,**k):
    o=area(*a,**k);o.light_linking.receiver_collection=only;return o
if row:
    for x in(-4.5,4.5):edge((x*.8,4,9.5),(x,4,3),2,700,(.95,.97,1),sy=24)
    for x in(-12,12):edge((x,6,4),(x*.45,5,3),2,260,(.94,.97,1),sy=22)
    cam(V('at','0,-17,3.4'),V('to','0,4,1.25'),float(A.get('lens',28)),float(A.get('f',0)),V('focus','0,0,2'))
else:
    # its edges, its stand, and a breath of light on the wall behind, so that the whole of it is seen
    k=float(A.get('edge',1))
    edge((-6,2.2,3.4),(0,0,2.6),.9,900*k,(.94,.97,1),sy=6);edge((6.5,3,3.2),(0,0,2.4),.9,420*k,(.94,.97,1),sy=6);edge((-.4,.5,9),(0,0,3),4,420*k,(.95,.97,1),sy=.6);edge((-3.5,-6,.5),(0,0,.5),3,110*k,(.94,.97,1),sy=1)
    g=float(A.get('glow',1.2));area(V('wallat','0,1.6,3'),V('wallto','0,7,3.4'),g,float(A.get('wall',26)),V('warm','1,.86,.55'),sy=g)
    cam(V('at','0,-17,3.0'),V('to','0,0,2.3'),float(A.get('lens',58)),float(A.get('f',0)),V('focus',A.get('to','0,0,2.3')))
sc.camera.data.sensor_fit='VERTICAL' if A.get('tall') else 'HORIZONTAL'
sc.render.resolution_x=int(A.get('w',960));sc.render.resolution_y=int(A.get('h',600))
sc.view_settings.view_transform='Khronos PBR Neutral';sc.view_settings.exposure=float(A.get('ev',0))
bpy.ops.render.render(write_still=True)
