# Archive's 030 by day: the kiosk on a post, yellow only on its screen and its light. python checkout-day.py dir= (ui.png, light.png) wall= sky= out=
exec(open(__file__.rsplit("/",1)[0]+"/common.py").read())
F=lambda k,d:float(A.get(k,d))
def plate(w,h,r,dep,bev,m,loc):
    cu=bpy.data.curves.new('p','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';s=cu.splines.new('POLY');pts=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):pts+=[(cx+r*math.cos(math.radians(a0+90*i/24)),cy+r*math.sin(math.radians(a0+90*i/24))) for i in range(25)]
    s.points.add(len(pts)-1)
    for p,v in zip(s.points,pts):p.co=(*v,0,1)
    s.use_cyclic_u=True;cu.extrude=dep/2-bev;cu.bevel_depth=bev;cu.bevel_resolution=6;cu.offset=-bev;o=link('p',cu,m);o.location=loc;o.rotation_euler=(math.radians(90),0,0);return o
def face(w,h,shot,loc,rough=.12):
    me=bpy.data.meshes.new('f');me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]);u=me.uv_layers.new()
    for i,v in enumerate(((0,0),(1,0),(1,1),(0,1))):u.data[i].uv=v
    m=bpy.data.materials.new('s');m.use_nodes=True;n=m.node_tree;p=n.nodes['Principled BSDF'];t=n.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(shot);t.interpolation='Cubic'
    n.links.new(t.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=F('emit',.62);n.links.new(t.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.35;p.inputs['Coat Weight'].default_value=.35;p.inputs['Specular IOR Level'].default_value=.2;p.inputs['Coat Roughness'].default_value=.04
    link('f',me,m).location=loc
case=mat('case','#0e0f10',.42,.2)
w=3.2;sw=w*.955;sh=sw*694/970;h=sh+w*.045;z=0;lz=h/2+.26+.36
plate(w,h,.09,.13,.018,case,(0,0,0));face(sw,sh,A['dir']+'/ui.png',(0,-.0665,0))
plate(.56,.72,.035,.11,.012,case,(0,.0,lz));face(.51,.51*400/310,A['dir']+'/light.png',(0,-.0565,lz))
plate(.05,.6,.01,.05,.004,case,(0,.02,h/2+.15))
plate(.2,8,.02,.12,.01,case,(0,.03,-h/2-3.9))
g=mat('g',A.get('wall','#dfe2e4'),.9);y=F('gap',1.1);n=g.node_tree;no=n.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=9;no.inputs['Detail'].default_value=10;bu=n.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.09;bu.inputs['Distance'].default_value=.03;tc=n.nodes.new('ShaderNodeTexCoord');n.links.new(tc.outputs['Object'],no.inputs[0]);n.links.new(no.outputs[0],bu.inputs['Height']);n.links.new(bu.outputs[0],n.nodes['Principled BSDF'].inputs['Normal'])
me=bpy.data.meshes.new('w');me.from_pydata([(-40,y,-40),(40,y,-40),(40,y,40),(-40,y,40)],[],[(0,1,2,3)]);link('w',me,g)
wl=bpy.data.worlds.new('w');sc.world=wl;wl.use_nodes=True;b=wl.node_tree.nodes['Background'].inputs;b[0].default_value=lin(A.get('air','#e8edf2'));b[1].default_value=F('sky',.7)
if F('sun',0):
    l=bpy.data.lights.new('s','SUN');l.energy=F('sun',0);l.angle=math.radians(F('soft',.5));l.color=(1,.96,.9);o=link('s',l);o.rotation_euler=Vector([float(v) for v in A.get('dir_','.8,1,-.75').split(',')]).to_track_quat('-Z','Y').to_euler()
area((-7,-5,7),(0,1,1),6,F('key',160))
# the window behind the camera, seen in the glass; and light along the wall, so the ground is not one flat tone
if F('glare',0):
    o=area(tuple(float(v) for v in A.get('gl','-9,-15,7').split(',')),(0,0,.6),F('gs',5),F('glare',0));o.visible_diffuse=False
if F('wash',0):area((-9,-2,7),(1,y,-1),4,F('wash',0),(1,.98,.95))
cam((F('cx',0),-F('cy',13),F('cz',.1)),(F('tx',0),0,F('tz',.12)),F('lens',66),F('f',0),(0,-.07,0))
sc.render.resolution_x=int(A.get('w',900));sc.render.resolution_y=int(A.get('h',675))
sc.view_settings.view_transform='Khronos PBR Neutral';sc.view_settings.exposure=F('ev',0)
bpy.ops.render.render(write_still=True)
