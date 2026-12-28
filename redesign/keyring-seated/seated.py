# Drafts, 2026-12-27: Archive 034's dragon seated on the ground before a quiet backdrop, as the hanbok figure (028) stands: propped on the chrome cloud, the ring fallen behind its back, the nameplate lying beside it.
# python seated.py dir=npz-folder hdr=x.hdr top=PATH/concrete_floor_worn_001 high= low= ground= w= h= n= out=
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
Q=lambda ax,a:Quaternion(ax,math.radians(a));X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
for o in[o for o in bpy.data.objects if o.name in('wire','lock') or (o.type=='CURVE' and o.name.split('.')[0]=='o')]:
    if o.name!='wire' and o.name!='lock':continue
    o.hide_render=True
def vs(o):
    bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();a=np.array([e.matrix_world@v.co for v in m.vertices]);e.to_mesh_clear();return a
def put(o,q,x,y,z=0):  # its lowest point on the ground
    o.rotation_mode='QUATERNION';o.rotation_quaternion=q;o.location=(0,0,0);o.location=(x,y,z-vs(o)[:,2].min())
put(dragon,Q(Z,float(A.get('face',-6)))@Q(X,-float(A.get('back',9)))@Q(Y,float(A.get('sit',36)))@Q(X,90),0,0);v=vs(dragon);dragon.location.x-=(v[:,0].min()+v[:,0].max())/2
v=vs(dragon);print('DRAGON',v.min(0),v.max(0),'hole',tuple(dragon.location),flush=True);hx_,hy_,hz_=dragon.location
q=cloud.modifiers.new('one','REMESH');q.mode='VOXEL';q.voxel_size=.016;q.use_smooth_shade=True;q=cloud.modifiers.new('sm2','SMOOTH');q.factor=.5;q.iterations=30
put(cloud,Q(Z,-12)@Q(X,90),*V3('cloudat','1.15,.75'));v=vs(cloud);print('CLOUD',v.min(0),v.max(0),flush=True);cx_,cy_,cz_=cloud.location
put(name,Q(Z,float(A.get('nturn',-38))),*V3('nameat','1.55,1.75'),.0);nx,ny,nz=name.location;v=vs(name);print('NAME',v.min(0),v.max(0),flush=True)
ov=[o for o in bpy.data.objects if o.type=='CURVE' and o.name.split('.')[0]=='o']
for i,o in enumerate(ov):o.location=(cx_,cy_+.02,cz_+.13+(2-i)*.25)
top=(cx_,cy_+.02,cz_+.13+.5+.12)
# the ring, a soft steel cable: through the dragon's eye, over it, and down behind its back
K=[(hx_,hy_-.10,hz_),(hx_,hy_+.12,hz_-.02),(hx_-.12,hy_+.5,hz_-.5),(hx_-.25,hy_+1.0,hz_-1.7),(hx_-.1,1.75,.35),(.7,2.1,.05),(nx-.25,ny+.12,.05),(nx,ny,nz+.05),(nx+.2,ny-.1,.3),(top[0]+.1,top[1]+.1,top[2]-.25),(top[0],top[1],top[2]),(top[0]-.3,top[1]+.0,top[2]+.5),(hx_+.1,hy_+.42,hz_-.12),(hx_+.02,hy_+.12,hz_+.16),(hx_,hy_-.10,hz_+.13)]
cu=bpy.data.curves.new('cable','CURVE');cu.dimensions='3D';cu.bevel_depth=.024;cu.bevel_resolution=6;s=cu.splines.new('BEZIER');s.bezier_points.add(len(K)-1);s.use_cyclic_u=True;cu.resolution_u=40
for p,c in zip(s.bezier_points,K):p.co=c;p.handle_left_type=p.handle_right_type='AUTO'
link('cable',cu,wm)
# the ground: a photographed floor, painted one color
m,n,b=mixmat('top');g=n.nodes.new('ShaderNodeNewGeometry');mp2=n.nodes.new('ShaderNodeMapping');s_=1/float(A.get('tile',26));mp2.inputs['Scale'].default_value=(s_,s_,1);mp2.inputs['Location'].default_value=(.3,.55,0);n.links.new(g.outputs['Position'],mp2.inputs[0])
def im(k):
    q=n.nodes.new('ShaderNodeTexImage');q.image=bpy.data.images.load(A['top']+'_'+k+'.jpg',check_existing=True);q.image.colorspace_settings.name='Non-Color';n.links.new(mp2.outputs[0],q.inputs[0]);bw=n.nodes.new('ShaderNodeRGBToBW');n.links.new(q.outputs[0],bw.inputs[0]);return bw.outputs[0]
d_=im('diff');r=n.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=.2;r.inputs[2].default_value=.6;r.inputs[3].default_value=.72;r.inputs[4].default_value=1.2;n.links.new(d_,r.inputs[0]);c_=n.nodes.new('ShaderNodeVectorMath');c_.operation='SCALE';c_.inputs[0].default_value=lin(A.get('floor','#5d6848'))[:3];n.links.new(r.outputs[0],c_.inputs['Scale']);n.links.new(c_.outputs[0],b.inputs['Base Color'])
b.inputs['Roughness'].default_value=.82;b.inputs['Specular IOR Level'].default_value=.25;bu=n.nodes.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.05;bu.inputs['Strength'].default_value=.7;n.links.new(d_,bu.inputs['Height']);n.links.new(bu.outputs[0],b.inputs['Normal'])
me=bpy.data.meshes.new('g');far=float(A.get('far',16));me.from_pydata([(-60,-20,0),(60,-20,0),(60,far,0),(-60,far,0)],[],[(0,1,2,3)]);link('ground',me,m)
area(V3('keyat','-8,-8,10'),(0,0,1.4),float(A.get('keysize',3)),float(A.get('key',1900)),V3('keycol','1,.96,.9'))
fr=area(V3('frontat','6,-12,5'),(1,0,.6),8,float(A.get('front',300)),(1,.98,.95));rc=bpy.data.collections.new('metal');rc.objects.link(name);rc.objects.link(cloud);fr.light_linking.receiver_collection=rc
at_,to=V3('cam','-1.2,-15,3.3'),V3('to','.42,0,1.95');k=cam(at_,to,float(A.get('lens',88)),float(A.get('f',.13)),V3('focus','0,-.1,1.5'))
sc.camera.rotation_euler.rotate_axis('Z',math.radians(float(A.get('roll',0))));sc.camera.data.sensor_fit='VERTICAL';sc.camera.data.sensor_height=36
sc.render.resolution_x=int(A.get('w',560));sc.render.resolution_y=int(A.get('h',800))
sc.view_settings.view_transform=A.get('view','Khronos PBR Neutral');sc.view_settings.exposure=float(A.get('ev',0))
bpy.ops.render.render(write_still=True)
