# The self-checkout's cover: Archive's kiosk (tools/archive-restage/checkout-day.py), wide, the sun through a window on the wall behind it.
# python cover-day.py dir=DIR w= h= n= out=   dir= has ui.png and light.png; the rest as in README.md
import os
exec(open(os.path.dirname(os.path.abspath(__file__))+"/../archive-restage/common.py").read())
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
w=3.2;sw=w*.955;sh=sw*694/970;h=sh+w*.045;lz=h/2+.26+.36
def far(h1,k,to='#cfd5dd'):return '#'+''.join('%02x'%round(int(h1[i:i+2],16)*(1-k)+int(to[i:i+2],16)*k) for i in(1,3,5))
def kiosk(x,y,ui,light,k=0):   # k: how far gone into the haze
    P=lambda a,b,c:(x+a,y+b,c);case=mat('case',far('#0e0f10',k),.42,.2*(1-k))
    plate(w,h,.09,.13,.018,case,P(0,0,0));face(sw,sh,A['dir']+'/'+ui,P(0,-.0665,0))
    plate(.56,.72,.035,.11,.012,case,P(0,.0,lz));face(.51,.51*400/310,A['dir']+'/'+light,P(0,-.0565,lz))
    plate(.05,.6,.01,.05,.004,case,P(0,.02,h/2+.15));plate(.2,8,.02,.12,.01,case,P(0,.03,-h/2-3.9))
kiosk(0,0,'ui.png','light.png')
for q in A.get('line','').split(';'):
    if q:x,y,k,s=q.split(',');kiosk(float(x),float(y),f'far-{s}-{k}.png',f'far-light-{s}-{k}.png',float(k))
g=mat('g',A.get('wall','#dfe2e4'),.9);y=F('gap',1.1);n=g.node_tree;no=n.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=9;no.inputs['Detail'].default_value=10;bu=n.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.09;bu.inputs['Distance'].default_value=.03;tc=n.nodes.new('ShaderNodeTexCoord');n.links.new(tc.outputs['Object'],no.inputs[0]);n.links.new(no.outputs[0],bu.inputs['Height']);n.links.new(bu.outputs[0],n.nodes['Principled BSDF'].inputs['Normal'])
me=bpy.data.meshes.new('w');me.from_pydata([(-40,y,-40),(40,y,-40),(40,y,40),(-40,y,40)],[],[(0,1,2,3)]);link('w',me,g)
wl=bpy.data.worlds.new('w');sc.world=wl;wl.use_nodes=True;b=wl.node_tree.nodes['Background'].inputs;b[0].default_value=lin(A.get('air','#e8edf2'));b[1].default_value=F('sky',.7)
if F('sun',0):
    l=bpy.data.lights.new('s','SUN');l.energy=F('sun',0);l.angle=math.radians(F('soft',.5));l.color=(1,.96,.9);o=link('s',l);o.rotation_euler=Vector([float(v) for v in A.get('dir_','.8,1,-.75').split(',')]).to_track_quat('-Z','Y').to_euler()
if A.get('win'):
    d=Vector([float(v) for v in A['dir_'].split(',')]).normalized();q=d.to_track_quat('-Z','Y');X,Y=q@Vector((1,0,0)),q@Vector((0,1,0));C=Vector([float(v) for v in A['winat'].split(',')])-d*9;bl=mat('card','#000000',1);W,H2,nx,bar=[float(v) for v in A['win'].split(',')];B=400
    def card(x0,x1,y0,y1):
        me=bpy.data.meshes.new('k');me.from_pydata([C+X*a+Y*b for a,b in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[],[(0,1,2,3)]);k=link('k',me,bl);k.visible_camera=k.visible_glossy=k.visible_diffuse=False
    card(-B,-W,-B,B);card(W,B,-B,B);card(-W,W,H2,B);card(-W,W,-B,-H2);card(-W,W,-bar,bar)
    for i in range(1,int(nx)):
        a=-W+2*W*i/nx;card(a-bar,a+bar,-H2,H2)
if F('spill',0):area((0,y-1.2,.3),(-1.2,y,.2),3,F('spill',0),(1,.78,.25))
area((-7,-5,7),(0,1,1),6,F('key',160))
# the window behind the camera, seen in the glass; and light along the wall, so the ground is not one flat tone
if F('glare',0):
    o=area(tuple(float(v) for v in A.get('gl','-9,-15,7').split(',')),(0,0,.6),F('gs',5),F('glare',0));o.visible_diffuse=False
if F('wash',0):area((-9,-2,7),(1,y,-1),4,F('wash',0),(1,.98,.95))
cam((F('cx',0),-F('cy',13),F('cz',.1)),(F('tx',0),0,F('tz',.12)),F('lens',66),F('f',0),(0,-.07,0))
sc.camera.data.shift_x=float(A.get('shift',0));sc.camera.data.shift_y=float(A.get('lift',0))
sc.render.resolution_x=int(A.get('w',900));sc.render.resolution_y=int(A.get('h',675))
sc.view_settings.view_transform='Khronos PBR Neutral';sc.view_settings.exposure=F('ev',0)
bpy.ops.render.render(write_still=True)
