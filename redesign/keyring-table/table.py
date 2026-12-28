# Archive 034's charms put down on a table at the end of the day, 2026-12-27: a photographed table top, and the low sun through a window on it.
# python table.py mode=table dir=npz-folder hdr=lebombo_2k.hdr top=PATH/wood_table_worn w= h= n= out=   (top: Poly Haven, CC0, 8k: _diff _rough _nor_gl .jpg)
import sys
D=__file__.rsplit("/",1)[0]+"/../../tools/archive-restage";RAIN=True
for k in(('puff=.5','lean=0','at=-34,4,52') if RAIN else('puff=.5','lean=-1')):
    if not any(a.startswith(k.split('=')[0]+'=') for a in sys.argv):sys.argv.append(k)
src=open(D+"/keyring3d.py").read().replace('__file__.rsplit("/",1)[0]','D').split("# the place\n")[0]
G=.3
if RAIN:  # flat on the ground: each charm on it, the wire in and out of their holes
    def rep(a,b):
        global src
        assert src.count(a)==1,a;src=src.replace(a,b)
    rep("ys=[-.178,.04,.32]","ys=[.05,.19,.25]")
    i=src.index("def wy(t)");j=src.index("cu=bpy.data.curves.new('wire'")
    src=src[:i]+"""def wy(t):
    y=-.03
    for a,s in zip(at,(.15,.135,0)):y+=s*(1/(1+math.exp(-(t-a)/.03)))
    t1=at[0]-.35+2*math.pi;t0=t1-1.1
    if t>t0:y=.255-.285*(lambda u:u*u*(3-2*u))((t-t0)/(t1-t0))
    return y
"""+src[j:]
exec(src)
from mathutils import noise,Matrix,Quaternion
import random
rnd=random.Random(5)
def yaw(o,a,ax=(0,0,1)):o.rotation_quaternion=Quaternion(ax,math.radians(a))@o.rotation_quaternion
for q in bpy.data.objects['wire'].data.splines[0].points:
    a=math.atan2(q.co[2]-C[1],q.co[0]-C[0]);w=min(1,min(abs((a-b+math.pi)%(2*math.pi)-math.pi) for b in at)/.6);w*=min(1,abs(a-math.pi/2)/.5) if not RAIN else 1;k=1+w*w*(.016*math.sin(2*a+.9)+.009*math.sin(5*a+2));q.co[0]=C[0]+(q.co[0]-C[0])*k;q.co[2]=C[1]+(q.co[2]-C[1])*k
# the enamel's clear coat: poured, so not quite level, and handled
e_=bpy.data.materials['enamel'].node_tree;p_=e_.nodes['Principled BSDF'];p_.inputs['Coat Weight'].default_value=1;g_=e_.nodes.new('ShaderNodeTexCoord')
def ntex(s,d):x=e_.nodes.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=s;x.inputs['Detail'].default_value=d;e_.links.new(g_.outputs['Object'],x.inputs['Vector']);return x.outputs[0]
u_=e_.nodes.new('ShaderNodeBump');u_.inputs['Distance'].default_value=.02;u_.inputs['Strength'].default_value=.35;e_.links.new(ntex(1.6,2),u_.inputs['Height']);e_.links.new(p_.inputs['Normal'].links[0].from_socket,u_.inputs['Normal']);e_.links.new(u_.outputs[0],p_.inputs['Coat Normal'])
r_=e_.nodes.new('ShaderNodeMapRange');r_.inputs[1].default_value=.4;r_.inputs[2].default_value=.7;r_.inputs[3].default_value=.04;r_.inputs[4].default_value=.14;e_.links.new(ntex(3.5,9),r_.inputs[0]);e_.links.new(r_.outputs[0],p_.inputs['Coat Roughness'])
def worn(name,h,r0,r1,metal,s=6):  # a surface that has been outside
    m,n,b=mixmat(name);b.inputs['Base Color'].default_value=lin(h);b.inputs['Metallic'].default_value=metal;g=n.nodes.new('ShaderNodeNewGeometry');x=n.nodes.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=s;x.inputs['Detail'].default_value=11;x.inputs['Roughness'].default_value=.65;n.links.new(g.outputs['Position'],x.inputs['Vector']);r=n.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=.35;r.inputs[2].default_value=.68;r.inputs[3].default_value=r0;r.inputs[4].default_value=r1;n.links.new(x.outputs[0],r.inputs[0]);n.links.new(r.outputs[0],b.inputs['Roughness'])
    bu=n.nodes.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.006;bu.inputs['Strength'].default_value=.4;n.links.new(x.outputs[0],bu.inputs['Height']);n.links.new(bu.outputs[0],b.inputs['Normal']);return m,b
def tube(name,pts,r,m):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=10;cu.use_fill_caps=True;s=cu.splines.new('POLY');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts):p.co=(*q,1)
    s.use_smooth=True;return link(name,cu,m)
wl=bpy.data.worlds.new('w');sc.world=wl;wl.use_nodes=True;n=wl.node_tree;t=n.nodes.new('ShaderNodeTexEnvironment');t.image=bpy.data.images.load(A['hdr']);tc=n.nodes.new('ShaderNodeTexCoord');mp=n.nodes.new('ShaderNodeMapping');n.links.new(tc.outputs['Generated'],mp.inputs[0]);n.links.new(mp.outputs[0],t.inputs[0]);
# seen and mirrored as it was; but as light on the enamel nearly without its color, as a camera's white balance would have it
def hsv(s_,v_):x=n.nodes.new('ShaderNodeHueSaturation');x.inputs['Saturation'].default_value=s_;x.inputs['Value'].default_value=v_;n.links.new(t.outputs[0],x.inputs['Color']);return x.outputs[0]
lp=n.nodes.new('ShaderNodeLightPath');n.links.new(lerp(n,lp.outputs['Is Diffuse Ray'],hsv(float(A.get('sat',.85)),1),hsv(.2,float(A.get('fill',.7))),True),n.nodes['Background'].inputs[0]);n.nodes['Background'].inputs[1].default_value=float(A.get('sky',1))
V3=lambda k,d:[float(v) for v in A.get(k,d).split(',')]
if not RAIN:
    mp.inputs['Rotation'].default_value=(0,0,math.radians(float(A.get('yaw',-90))))
    yaw(dragon,-9);yaw(name,16);yaw(cloud,-14)
    y0=wy(math.pi/2);steel,_=worn('steel2','#b4b7ba',.16,.34,1);r=.23;z=2.97-.024-.05+r
    pts=[(0,y0+r*math.cos(a),z+r*math.sin(a)) for a in np.linspace(math.radians(165),math.radians(360),40)];R2=.42;zr=4.42
    pts+=[(0,y0+r,q) for q in np.linspace(z+.05,zr,12)];pts+=[(0,y0+r-R2+R2*math.cos(a),zr+R2*math.sin(a)) for a in np.linspace(.05,math.radians(205),40)];tube('hook',pts,.05,steel)
    tube('rail',[(-14,y0+r-R2,zr+R2-.05-.34),(14,y0+r-R2,zr+R2-.05-.34)],.34,worn('paint',A.get('rail','#4d5257'),.3,.55,1,3)[0])
    area(V3('keyat','-6,-9,6'),(-.5,0,-.5),float(A.get('keysize',2.5)),float(A.get('key',650)),(1,.95,.88))
    area(V3('rimat','6,7,4'),(-.3,0,0),2.5,float(A.get('rim',900)),(1,.72,.45))
    fr=area((8.5,-14,1.5),(.3,0,-1.5),8,float(A.get('front',650)),(1,.97,.93));rc=bpy.data.collections.new('metal');rc.objects.link(name);rc.objects.link(cloud);fr.light_linking.receiver_collection=rc
    at_,to=V3('cam','-1,-15,-1.8'),V3('to','-.35,0,.42');k=cam(at_,to,float(A.get('lens',61)),float(A.get('f',.065)),(-1,-.2,-1))
else:
    mp.inputs['Rotation'].default_value=[math.radians(v) for v in V3('envrot','-90,0,0')]
    yaw(dragon,1.5);yaw(dragon,-1,(1,0,0));yaw(name,-1.2,(1,0,0))
    cloud.location.y=G-.39
    # its rim, seen from the side here, was ragged: one skin, smoothed
    q=cloud.modifiers.new('one','REMESH');q.mode='VOXEL';q.voxel_size=.016;q.use_smooth_shade=True;q=cloud.modifiers.new('sm2','SMOOTH');q.factor=.5;q.iterations=30
    ov=[o for o in bpy.data.objects if o.name.startswith('o') and o.type=='CURVE' and o.name.split('.')[0]=='o']
    for i,o in enumerate(ov):o.location.y=(.2,.12,-.02)[i]
    m,n,b=mixmat('top');g=n.nodes.new('ShaderNodeNewGeometry');sp=n.nodes.new('ShaderNodeSeparateXYZ');cb=n.nodes.new('ShaderNodeCombineXYZ');n.links.new(g.outputs['Position'],sp.inputs[0]);n.links.new(sp.outputs[0],cb.inputs[0]);n.links.new(sp.outputs[2],cb.inputs[1])
    mp2=n.nodes.new('ShaderNodeMapping');s_=1/float(A.get('tile',30));mp2.inputs['Scale'].default_value=(s_,s_,1);mp2.inputs['Rotation'].default_value=(0,0,math.radians(float(A.get('grain',24))));mp2.inputs['Location'].default_value=(*V3('shift','.4,.4'),0);n.links.new(cb.outputs[0],mp2.inputs[0])
    def im(k,data=True):
        q=n.nodes.new('ShaderNodeTexImage');q.image=bpy.data.images.load(A['top']+'_'+k+'.jpg');q.interpolation='Cubic';n.links.new(mp2.outputs[0],q.inputs[0])
        if data:q.image.colorspace_settings.name='Non-Color'
        return q.outputs[0]
    hs=n.nodes.new('ShaderNodeHueSaturation');hs.inputs['Value'].default_value=float(A.get('topv',.6));hs.inputs['Saturation'].default_value=float(A.get('tops',.9));n.links.new(im('diff',False),hs.inputs['Color']);n.links.new(hs.outputs[0],b.inputs['Base Color'])
    r=n.nodes.new('ShaderNodeMapRange');r.inputs[3].default_value=float(A.get('r0',.12));r.inputs[4].default_value=float(A.get('r1',.75));n.links.new(im('rough'),r.inputs[0]);n.links.new(r.outputs[0],b.inputs['Roughness'])
    bw=n.nodes.new('ShaderNodeRGBToBW');n.links.new(im('diff'),bw.inputs[0]);bu=n.nodes.new('ShaderNodeBump');bu.inputs['Distance'].default_value=float(A.get('bump',.03));bu.inputs['Strength'].default_value=.6;n.links.new(bw.outputs[0],bu.inputs['Height']);n.links.new(bu.outputs[0],b.inputs['Normal'])
    me=bpy.data.meshes.new('g');me.from_pydata([(-30,G,-30),(30,G,-30),(30,G,30),(-30,G,30)],[],[(0,1,2,3)]);link('ground',me,m)
    l=bpy.data.lights.new('sun','SUN');l.energy=float(A.get('sun',5.4));l.angle=math.radians(float(A.get('soft',.7)));l.color=V3('suncol','1,.82,.62');o=link('sun',l);d=Vector(V3('ray','1,1.15,-.5')).normalized();o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    # the window's frame, far off between the sun and the table: panes=x0,x1,z0,z1 as they fall on the table; bars= where its bars cross
    far=Vector((0,G,0))-d*24;px=V3('pane','-4.7,2.9,-4.3,3.7');sk=float(A.get('skew',.22));bw_=float(A.get('bar',.3));vs,fs=[],[]
    def quad(x0,x1,z0,z1):
        k=len(vs)
        for x,z in((x0,z0),(x1,z0),(x1,z1),(x0,z1)):vs.append(Vector((x+sk*z,0,z-sk*.55*x))+far)
        fs.append((k,k+1,k+2,k+3))
    x0,x1,z0,z1=px;quad(-60,x0,-60,60);quad(x1,60,-60,60);quad(x0,x1,-60,z0);quad(x0,x1,z1,60)
    for x in V3('barx','-9'):quad(x-bw_/2,x+bw_/2,z0,z1)
    for z in V3('barz','1.75'):quad(x0,x1,z-bw_/2,z+bw_/2)
    me=bpy.data.meshes.new('window');me.from_pydata(vs,[],fs);wi=link('window',me,mat('wi','#000000',1));wi.visible_camera=wi.visible_glossy=wi.visible_diffuse=False
    fr=area((-2.5,-12,9),(.3,.1,-1),6,float(A.get('front',520)),(1,.95,.88));rc=bpy.data.collections.new('metal')  # the window again, in the steel
    for o in(name,cloud,bpy.data.objects['wire'],*ov):rc.objects.link(o)
    fr.light_linking.receiver_collection=rc
    # and the pale wall over the table, in the cloud alone, or it would be as dark as the room
    wa=area(V3('wall','1,-15,-2'),(1.3,0,-.9),float(A.get('wallsize',14)),float(A.get('wallp',420)),(1,.96,.9),float(A.get('wallh',16)));wc=bpy.data.collections.new('cloudonly');wc.objects.link(cloud);[wc.objects.link(o) for o in ov];wa.light_linking.receiver_collection=wc;area((2.6,-11,7.5),(1.3,0,-.9),13,float(A.get('ceil',380)),(1,.96,.9),8).light_linking.receiver_collection=wc
    area((-6,-13,7),(-.4,0,-.8),5,float(A.get('fillp',90)),(.75,.86,1))
    sc.cycles.caustics_refractive=False;sc.cycles.max_bounces=12
    at_,to=V3('cam','-1.6,-12,-9.5'),V3('to','-.45,.1,-.75');k=cam(at_,to,float(A.get('lens',62)),float(A.get('f',.16)),(-.8,.0,-1.2))
sc.camera.rotation_euler.rotate_axis('Z',math.radians(float(A.get('roll',9))));sc.camera.data.sensor_fit='VERTICAL';sc.camera.data.sensor_height=36
sc.render.resolution_x=int(A.get('w',560));sc.render.resolution_y=int(A.get('h',800))
sc.view_settings.view_transform=A.get('view','Khronos PBR Neutral');sc.view_settings.exposure=float(A.get('ev',0))
if A.get('crop'):sc.render.use_border=sc.render.use_crop_to_border=True;sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=V3('crop','')
bpy.ops.render.render(write_still=True)
