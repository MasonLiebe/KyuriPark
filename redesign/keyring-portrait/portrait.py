# Drafts, 2026-12-27: Archive 034 as a portrait of the dragon: it fills the frame, the ring runs out of the top, the other charms fall behind. ground=plain (one color), sky (photographed), black.
# python portrait.py ground= dir=npz-folder hdr=x.hdr w= h= n= out=
import sys
D=__file__.rsplit("/",1)[0]+"/../../tools/archive-restage";RAIN=False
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
e_=bpy.data.materials['enamel'].node_tree;p_=e_.nodes['Principled BSDF'];p_.inputs['Coat Weight'].default_value=float(A.get('coat',1));p_.inputs['Specular IOR Level'].default_value=float(A.get('spec',.5));g_=e_.nodes.new('ShaderNodeTexCoord')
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
# the photographed sun itself is held back: the lamp below is the sun
mn=n.nodes.new('ShaderNodeVectorMath');mn.operation='MINIMUM';mn.inputs[1].default_value=[float(A.get('suncap',1e6))]*3;n.links.new(t.outputs[0],mn.inputs[0])
def hsv(s_,v_):x=n.nodes.new('ShaderNodeHueSaturation');x.inputs['Saturation'].default_value=s_;x.inputs['Value'].default_value=v_;n.links.new(mn.outputs[0],x.inputs['Color']);return x.outputs[0]
lp=n.nodes.new('ShaderNodeLightPath');n.links.new(lerp(n,lp.outputs['Is Diffuse Ray'],hsv(float(A.get('sat',.85)),1),hsv(.2,float(A.get('fill',.7))),True),n.nodes['Background'].inputs[0]);n.nodes['Background'].inputs[1].default_value=float(A.get('sky',1))
V3=lambda k,d:[float(v) for v in A.get(k,d).split(',')]
mp.inputs['Rotation'].default_value=[math.radians(v) for v in V3('envrot','0,0,0')]
gr=A.get('ground','plain')
if gr!='sky':  # what the lens sees behind; the light and the reflections stay the photographed sky's
    out_=next(x for x in n.nodes if x.type=='OUTPUT_WORLD');bg=n.nodes['Background'];b2=n.nodes.new('ShaderNodeBackground');mx=n.nodes.new('ShaderNodeMixShader');w_=n.nodes.new('ShaderNodeSeparateXYZ');n.links.new(tc.outputs['Window'],w_.inputs[0])
    n.links.new(lerp(n,w_.outputs[1],lin(A.get('low','#b9c2cb')),lin(A.get('high','#ccd3da')),True),b2.inputs[0]);n.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);n.links.new(bg.outputs[0],mx.inputs[1]);n.links.new(b2.outputs[0],mx.inputs[2]);n.links.new(mx.outputs[0],out_.inputs[0])
yaw(dragon,float(A.get('turn',-14)));yaw(name,float(A.get('nturn',10)));yaw(cloud,-10)
area(V3('keyat','-8,-8,7'),(-1.4,0,-1.2),float(A.get('keysize',5)),float(A.get('key',700)),V3('keycol','1,.97,.93'))
if float(A.get('rim',0)):area(V3('rimat','5,6,4'),(-1,0,-1),2.5,float(A['rim']),V3('rimcol','1,.9,.8'))
fr=area(V3('frontat','7,-12,2'),(.3,0,-1.5),8,float(A.get('front',350)),(1,.98,.95));rc=bpy.data.collections.new('metal');rc.objects.link(name);rc.objects.link(cloud);fr.light_linking.receiver_collection=rc
at_,to=V3('cam','-6,-10,-2'),V3('to','-1.1,0,-.85');k=cam(at_,to,float(A.get('lens',76)),float(A.get('f',.16)),V3('focus','-1.45,-.2,-.6'))
sc.camera.rotation_euler.rotate_axis('Z',math.radians(float(A.get('roll',0))));sc.camera.data.sensor_fit='VERTICAL';sc.camera.data.sensor_height=36
sc.render.resolution_x=int(A.get('w',560));sc.render.resolution_y=int(A.get('h',800))
sc.view_settings.view_transform=A.get('view','Khronos PBR Neutral');sc.view_settings.exposure=float(A.get('ev',0))
bpy.ops.render.render(write_still=True)
