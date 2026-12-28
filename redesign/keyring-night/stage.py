# Drafts, 2026-12-27: Archive 034's charms in a real evening. mode=rail: on an S-hook from a steel rail, a photographed harbor at blue hour behind, out of focus.
# mode=rain: lying on wet black, drops round them and on them. python stage.py mode= dir=npz-folder hdr=golden_bay_8k.hdr w= h= n= out=
import sys
D=__file__.rsplit("/",1)[0]+"/../../tools/archive-restage";RAIN='mode=rain' in sys.argv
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
    mp.inputs['Rotation'].default_value=[math.radians(v) for v in V3('envrot','90,0,0')]
    yaw(dragon,1.5);yaw(dragon,-1,(1,0,0));yaw(name,-1.2,(1,0,0))
    cloud.location.y=G-.39
    ov=[o for o in bpy.data.objects if o.name.startswith('o') and o.type=='CURVE' and o.name.split('.')[0]=='o']
    for i,o in enumerate(ov):o.location.y=(.2,.12,-.02)[i]
    m,b=worn('wet',A.get('ground','#08090a'),.03,.16,0,1.6);b.inputs['Specular IOR Level'].default_value=.7
    me=bpy.data.meshes.new('g');me.from_pydata([(-30,G,-30),(30,G,-30),(30,G,30),(-30,G,30)],[],[(0,1,2,3)]);link('ground',me,m)
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update();dg_=bpy.context.evaluated_depsgraph_get();vs,fs=[],[]
    for o in(dragon,name,cloud,bpy.data.objects['wire'],bpy.data.objects['lock'],*ov):
        ev=o.evaluated_get(dg_);q=ev.to_mesh();k=len(vs);vs+=[ev.matrix_world@w.co for w in q.vertices];fs+=[tuple(k+i for i in p.vertices) for p in q.polygons];ev.to_mesh_clear()
    tree=BVHTree.FromPolygons(vs,fs);hit=lambda x,z:tree.ray_cast(Vector((x,-5,z)),Vector((0,1,0)))[0]
    drops=[];cell={}
    def free(x,z,r):
        for i in range(-1,2):
            for j in range(-1,2):
                for a,c,q in cell.get((int(x//.4)+i,int(z//.4)+j),()):
                    if (a-x)**2+(c-z)**2<(q+r)**2*.94:return False
        return True
    for k in range(int(A.get('tries',26000))):
        x,z=rnd.uniform(-4.2,3.6),rnd.uniform(-5.4,4.6);r=min(.19,.017*(1-rnd.random())**-.62);r*=(.75+.6*noise.noise(Vector((x*.5,z*.5,3))));r=max(.012,r)
        hs=[hit(x+a*r*1.1,z+c*r*1.1) for a,c in((0,0),(1,0),(-1,0),(0,1),(0,-1))]
        if all(h is None for h in hs):y=G
        elif all(h is not None for h in hs) and max(h.y for h in hs)-min(h.y for h in hs)<.012 and rnd.random()<float(A.get('ondrops',.35)):y=hs[0].y
        else:continue
        if free(x,z,r):drops.append((x,y,z,r));cell.setdefault((int(x//.4),int(z//.4)),[]).append((x,z,r))
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=14,radius=1);base=[v.co.copy() for v in bm.verts];bf=[tuple(v.index for v in f.verts) for f in bm.faces];V,F=[],[]
    for x,y,z,r in drops:
        k=len(V);s=rnd.random()*99;hh=.62 if r<.06 else .5
        for c in base:
            u=1+.16*noise.noise(Vector((c.x*.9+s,c.z*.9,s)))*min(1,r/.05);V.append((x+c.x*r*u,y+c.y*r*hh*(1 if c.y<0 else .12),z+c.z*r*u))
        F+=[tuple(k+i for i in f) for f in bf]
    me=bpy.data.meshes.new('drops');me.from_pydata(V,[],F)
    for p in me.polygons:p.use_smooth=True
    wm=mat('water','#ffffff',0.0);q=wm.node_tree.nodes['Principled BSDF'].inputs;q['Transmission Weight'].default_value=1;q['IOR'].default_value=1.33;link('drops',me,wm);print('DROPS',len(drops),flush=True)
    area(V3('keyat','-7,-5,8'),(-.4,0,-.6),float(A.get('keysize',2.2)),float(A.get('key',900)),(1,.9,.78))
    area(V3('rimat','8,-6,-3'),(-.3,0,-.6),6,float(A.get('rim',260)),(.55,.7,1))
    sc.cycles.caustics_refractive=False;sc.cycles.max_bounces=12
    at_,to=V3('cam','-1.2,-14,-4.4'),V3('to','-.4,0,-.35');k=cam(at_,to,float(A.get('lens',62)),float(A.get('f',.16)),(-.8,.0,-1.2))
sc.camera.rotation_euler.rotate_axis('Z',math.radians(float(A.get('roll',-2 if not RAIN else 7))));sc.camera.data.sensor_fit='VERTICAL';sc.camera.data.sensor_height=36
sc.render.resolution_x=int(A.get('w',560));sc.render.resolution_y=int(A.get('h',800))
sc.view_settings.view_transform=A.get('view','Khronos PBR Neutral');sc.view_settings.exposure=float(A.get('ev',0))
bpy.ops.render.render(write_still=True)
