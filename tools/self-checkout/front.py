# The kiosk to press, from straight ahead at the counter of counter.py, in the same sun. Its screen and its light are white:
# the page's live screen and the light's color are multiplied over them, so the window's shadow falls on them too.
# python front.py w= h= n= out= [tall=1, a phone's]   It prints where the screen and the light are, in % of the picture.
import os
exec(open(os.path.dirname(os.path.abspath(__file__))+"/../archive-restage/common.py").read())
V=lambda k,d:Vector([float(x) for x in A.get(k,d).split(",")])
T=bool(A.get('tall'))
def rr(w,h,r,dep,bev,m,loc):
    cu=bpy.data.curves.new('p','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';s=cu.splines.new('POLY');pts=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):pts+=[(cx+r*math.cos(math.radians(a0+90*i/24)),cy+r*math.sin(math.radians(a0+90*i/24))) for i in range(25)]
    s.points.add(len(pts)-1)
    for p,v in zip(s.points,pts):p.co=(*v,0,1)
    s.use_cyclic_u=True;cu.extrude=dep/2-bev;cu.bevel_depth=bev;cu.bevel_resolution=8;cu.offset=-bev;o=link('p',cu,m);o.location=loc;o.rotation_euler=(math.radians(90),0,0);return o
def lathe(prof,m,loc,n=160):
    v=[];f=[];k=len(prof)
    for i in range(n):
        a=2*math.pi*i/n;v+=[(r*math.cos(a),r*math.sin(a),z) for r,z in prof]
    for i in range(n):
        for j in range(k-1):f.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1))
    me=bpy.data.meshes.new('l');me.from_pydata(v,[],f)
    for p in me.polygons:p.use_smooth=True
    o=link('l',me,m);o.location=loc;b=o.modifiers.new('e','EDGE_SPLIT');b.split_angle=math.radians(35);return o
case=mat('case','#17171a',.3,.45,.3);glass=mat('glass','#070708',.08,0,1)
paper=mat('paper','#ffffff',.5,0,0,1);paper.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=float(A.get('emit',.36));paper.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.1
sw,sh=(2.5,3.3) if T else (3.42,3.42/1.4);b=.09;w,h=sw+2*b,sh+2*b;Z=.42 if T else .72;top=Z+h;lh=.72 if T else .86;lw=lh*.8;gap=.2 if T else .26;lz=top+gap+lh/2;t=.1
rr(w,h,.13,t,.03,case,(0,t/2,Z+h/2));rr(w-.03,h-.03,.115,.012,.003,glass,(0,-.003,Z+h/2))
rr(sw,sh,.045,.004,.001,paper,(0,-.0105,Z+h/2))
# the light over it: its post, its case, its face
lathe([(.035,top-.1),(.035,top+gap+.05)],case,(0,t/2,0));rr(lw+.08,lh+.08,.06,.09,.02,case,(0,t/2,lz));rr(lw,lh,.03,.004,.001,paper,(0,-.0,lz))
# its foot
lathe([(.13,.03),(.13,Z+.6)],case,(0,.42,0));lathe([(0,.075),(.86,.075),(.88,.055),(.88,0)],case,(0,.36,0))
# the counter and the wall, one stone, as counter.py's
st=mat('stone',A.get('wall','#d6d2cc'),.8);n=st.node_tree;no=n.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=5;no.inputs['Detail'].default_value=12;no.inputs['Roughness'].default_value=.65;gc=n.nodes.new('ShaderNodeTexCoord');bu=n.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.16;bu.inputs['Distance'].default_value=.04;n.links.new(gc.outputs['Object'],no.inputs[0]);n.links.new(no.outputs[0],bu.inputs['Height']);n.links.new(bu.outputs[0],n.nodes['Principled BSDF'].inputs['Normal'])
G=2.6
for v in([(-40,-40,0),(40,-40,0),(40,G,0),(-40,G,0)],[(-40,G,0),(40,G,0),(40,G,40),(-40,G,40)]):
    me=bpy.data.meshes.new('g');me.from_pydata(v,[],[(0,1,2,3)]);link('g',me,st)
wl=bpy.data.worlds.new('w');sc.world=wl;wl.use_nodes=True;wl.node_tree.nodes['Background'].inputs[0].default_value=lin('#e6e1da');wl.node_tree.nodes['Background'].inputs[1].default_value=float(A.get('sky',.85))
l=bpy.data.lights.new('sun','SUN');l.energy=float(A.get('sun',3.4));l.angle=math.radians(.6);l.color=(1,.93,.84);o=link('sun',l);d=V('sundir','1,.95,-.95').normalized();q=d.to_track_quat('-Z','Y');o.rotation_euler=q.to_euler()
X,Y=q@Vector((1,0,0)),q@Vector((0,1,0));C=V('winat','.5,-.3,2.5')-d*9;bl=mat('card','#000000',1);W,H2,nx,bar=[float(x) for x in A.get('win','3.1,2.6,3,.1').split(',')];B=40
def card(x0,x1,y0,y1):
    me=bpy.data.meshes.new('k');me.from_pydata([C+X*x+Y*y for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[],[(0,1,2,3)]);k=link('k',me,bl);k.visible_camera=False;k.visible_glossy=False;k.visible_diffuse=False
card(-B,-W,-B,B);card(W,B,-B,B);card(-W,W,H2,B);card(-W,W,-B,-H2);card(-W,W,-bar,bar)
for i in range(1,int(nx)):
    x=-W+2*W*i/nx;card(x-bar,x+bar,-H2,H2)
# level, so that the screen stays a rectangle; the lens shifts to what is under it
RX,RY=int(A['w']),int(A['h']);sc.render.resolution_x,sc.render.resolution_y=RX,RY
full=float(A.get('full',5.55 if T else 5.75));low=float(A.get('low',-.42 if T else -.5));dist=float(A.get('dist',15));cz=float(A.get('eye',4.6))
k=bpy.data.cameras.new('c');k.sensor_fit='VERTICAL';k.sensor_height=24;k.lens=24*dist/full;k.shift_y=(low+full/2-cz)/full;o=link('c',k);o.location=(0,-dist,cz);o.rotation_euler=(math.radians(90),0,0);sc.camera=o
wide=full*RX/RY
for name,x,z,ww,hh in(('screen',0,Z+h/2,sw,sh),('light',0,lz,lw,lh)):print('PLACE',name,'left %.3f top %.3f width %.3f height %.3f'%((.5+(x-ww/2)/wide)*100,(1-(z+hh/2-low)/full)*100,ww/wide*100,hh/full*100))
sc.view_settings.view_transform='Khronos PBR Neutral';sc.view_settings.exposure=float(A.get('ev',0))
bpy.ops.render.render(write_still=True)
