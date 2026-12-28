# Archive 034's charms on a black leather bag: their wire goes behind the bag's handle, just over where it is sewn on, and hangs from it.
# The charms and the wire are keyring3d.py's. python keyring-bag.py dir=npz-folder tex=folder (Poly Haven, CC0: fabric_leather_0N_*_2k.jpg, neuer_zollhof_2k.hdr) w= h= n= out=
D=__file__.rsplit("/",1)[0]
import sys
for k in('late=3.2','back=.6','puff=.48','lean=-5'):
    if not any(a.startswith(k.split('=')[0]+'=') for a in sys.argv):sys.argv.append(k)
exec(open(D+"/keyring3d.py").read().split("# the place\n")[0])
import random
T=A['tex'];G=.74;SW=float(A.get('strap',1.25))/2;SX=0;UP=2.4
def leather(name,h,which,tile,rough,bump,off,grain,deep):  # off: where x=0 falls on the picture, so its own seam stays behind the handle
    m,n,b=mixmat(name);g=n.nodes.new('ShaderNodeNewGeometry');s=n.nodes.new('ShaderNodeSeparateXYZ');c=n.nodes.new('ShaderNodeCombineXYZ');n.links.new(g.outputs['Position'],s.inputs[0]);n.links.new(s.outputs[0],c.inputs[0]);n.links.new(s.outputs[2],c.inputs[1])
    mp=n.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/tile,1/tile,1);mp.inputs['Location'].default_value=(off,.1,0);n.links.new(c.outputs[0],mp.inputs[0])
    def im(k,data=True):
        t=n.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f'{T}/fabric_leather_{which}_{k}_2k.jpg');t.interpolation='Cubic'
        if data:t.image.colorspace_settings.name='Non-Color'
        n.links.new(mp.outputs[0],t.inputs[0]);return t.outputs[0]
    # the photograph's own lights and darks, in our color
    bw=n.nodes.new('ShaderNodeRGBToBW');n.links.new(im('diff',False),bw.inputs[0]);mr=n.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=.06 if which=='01' else .08;mr.inputs[2].default_value=.3 if which=='01' else .36;mr.inputs[3].default_value=.45;mr.inputs[4].default_value=2.1;n.links.new(bw.outputs[0],mr.inputs[0])
    mu=n.nodes.new('ShaderNodeVectorMath');mu.operation='SCALE';mu.inputs[0].default_value=lin(h)[:3];n.links.new(mr.outputs[0],mu.inputs['Scale']);n.links.new(mu.outputs[0],b.inputs['Base Color'])
    r=n.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=.2;r.inputs[2].default_value=.8;r.inputs[3].default_value=rough-.1;r.inputs[4].default_value=rough+.12;n.links.new(im('rough'),r.inputs[0]);n.links.new(r.outputs[0],b.inputs['Roughness'])
    bu=n.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=1;bu.inputs['Distance'].default_value=bump;n.links.new(im('disp'),bu.inputs['Height']);
    # its pebbles, never two alike, flatter where it is worn
    no=n.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=3;no.inputs['Detail'].default_value=3;n.links.new(c.outputs[0],no.inputs['Vector']);ad=n.nodes.new('ShaderNodeVectorMath');ad.operation='MULTIPLY_ADD';ad.inputs[1].default_value=(.16,.16,.16);n.links.new(no.outputs['Color'],ad.inputs[0]);n.links.new(c.outputs[0],ad.inputs[2])
    vo=n.nodes.new('ShaderNodeTexVoronoi');vo.feature='SMOOTH_F1';vo.inputs['Smoothness'].default_value=.35;vo.inputs['Scale'].default_value=grain;n.links.new(ad.outputs[0],vo.inputs['Vector'])
    wr=n.nodes.new('ShaderNodeMapRange');wr.inputs[1].default_value=.3;wr.inputs[2].default_value=.65;wr.inputs[3].default_value=.35;wr.inputs[4].default_value=1;n.links.new(no.outputs[0],wr.inputs[0])
    pb=n.nodes.new('ShaderNodeBump');pb.invert=True;pb.inputs['Distance'].default_value=deep;n.links.new(wr.outputs[0],pb.inputs['Strength']);n.links.new(vo.outputs['Distance'],pb.inputs['Height']);n.links.new(bu.outputs[0],pb.inputs['Normal']);n.links.new(pb.outputs[0],b.inputs['Normal']);return m
from mathutils import noise
def sag(x,z):  # the soft hollows of a bag that is used: only ever away from the charms
    v=noise.noise(Vector((x*.22+3,z*.3,1.7)))+.45*noise.noise(Vector((x*.6+z*.25,z*.35,5.1)));u=min(1,max(0,abs(x-SX)-SW)/1.2)
    q=noise.noise(Vector((x*.5+z*.42,z*.16-x*.1,9.3)));w=noise.noise(Vector((x*1.3-z*.7,z*.5+x*.4,2.2)))  # and its creases, thin and slanting
    return float(A.get('sag',.5))*max(0,.5+v)*u+float(A.get('crease',.022))*(max(0,1-abs(q)*7)**2+.4*max(0,1-abs(w)*7)**2)*(.35+.65*u)
def sheet(name,x0,x1,z0,z1,step,y,m,thick=0,bev=0):
    nx=int((x1-x0)/step)+1;nz=int((z1-z0)/step)+1;v=[];f=[]
    for j in range(nz):
        for i in range(nx):x=x0+(x1-x0)*i/(nx-1);z=z0+(z1-z0)*j/(nz-1);v.append((x,y(x,z),z))
    for j in range(nz-1):
        for i in range(nx-1):a=j*nx+i;f.append((a,a+1,a+nx+1,a+nx))
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f)
    for p in me.polygons:p.use_smooth=True
    o=link(name,me,m)
    if thick:
        s=o.modifiers.new('t','SOLIDIFY');s.thickness=thick;s.offset=-1;b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=4;b.limit_method='ANGLE';b.angle_limit=math.radians(60)
    return o
lift=lambda z:.36*(lambda u:u*u*(3-2*u))(min(1,max(0,(z-UP)/.45)))
TH=.09;PIT=.195;E=SW-.12;front=lambda x,z:G-TH-lift(z)+.03*(1-math.cos((x-SX)/SW*1.2))+.02*noise.noise(Vector((x*.8,z*.7,4)))+math.exp(-((abs(x-SX)-E)/.045)**2)*(.012+.016*math.cos(math.pi*z/PIT)**8)
TOP=float(A.get('top',3.55))
bag=sheet('bag',-7,7,-7.5,TOP,.035,lambda x,z:G+sag(x,z)*min(1,max(.12,(TOP-z)/1.6)),leather('hide',A.get('hide','#121214'),A.get('grainof','02'),float(A.get('tile',8)),float(A.get('hr',.42)),float(A.get('bump',.05)),.395,float(A.get('peb',17)),float(A.get('deep',.013))),.13,.05)
sheet('handle',SX-SW,SX+SW,-7.5,9,.022,front,leather('strap',A.get('strapc','#0d0d0e'),'01',4,.4,.03,.5,19,.014),TH,.025)
# its stitches: down both edges, and across under the wire
th=mat('thread',A.get('thread','#6f6a62'),.7);bm=bmesh.new()
import mathutils
def stitch(p,q):
    d=q-p;M=mathutils.Matrix.Translation((p+q)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4()@mathutils.Matrix.Diagonal((.021,.021,d.length/2,1));bmesh.ops.create_uvsphere(bm,u_segments=12,v_segments=8,radius=1,matrix=M)
rnd=random.Random(4)
def seam(a,b,y):  # waxed thread, each stitch a little aslant, its ends down in the holes
    a,b=Vector(a),Vector(b);n=round((b-a).length/PIT);u=(b-a)/n;s=Vector((-u.y,u.x)).normalized()*.011
    for i in range(n):
        p=a+u*(i+.07)-s+u*rnd.uniform(-.02,.02);q=a+u*(i+.93)+s+u*rnd.uniform(-.02,.02);stitch(*[Vector((v.x,y(v.x,v.y)+.004,v.y)) for v in(p,q)])
Z0=-38.5*PIT
for s in(-1,1):seam((SX+s*E,Z0),(SX+s*E,Z0+80*PIT),front)
for d in(.1,.24):seam((SX-E+.06,UP-d),(SX+E-.06,UP-d),front)
if TOP<8:
    for x0,x1 in((-7,SX-SW-.06),(SX+SW+.06,7)):seam((x0,TOP-.3),(x1,TOP-.3),lambda x,z:G+sag(x,z)*min(1,max(.12,(TOP-z)/1.6)))
me=bpy.data.meshes.new('st');bm.to_mesh(me)
for p in me.polygons:p.use_smooth=True
link('stitches',me,th)
# the light: a real street all round, its own low sun and most of its color taken out, and a sun of ours
wl=bpy.data.worlds.new('w');sc.world=wl;wl.use_nodes=True;n=wl.node_tree;t=n.nodes.new('ShaderNodeTexEnvironment');t.image=bpy.data.images.load(T+'/neuer_zollhof_2k.hdr');tc=n.nodes.new('ShaderNodeTexCoord');mp=n.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,math.radians(float(A.get('yaw',0))));n.links.new(tc.outputs['Generated'],mp.inputs[0]);n.links.new(mp.outputs[0],t.inputs[0]);hs=n.nodes.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=float(A.get('skysat',.12));mn=n.nodes.new('ShaderNodeVectorMath');mn.operation='MINIMUM';mn.inputs[1].default_value=(float(A.get('cap',4)),)*3;n.links.new(t.outputs[0],mn.inputs[0]);n.links.new(mn.outputs[0],hs.inputs['Color']);n.links.new(hs.outputs[0],n.nodes['Background'].inputs[0])
# (what the camera sees of the street, over the bag, keeps more of its color and stays quiet)
lp=n.nodes.new('ShaderNodeLightPath');h2=n.nodes.new('ShaderNodeHueSaturation');h2.inputs['Saturation'].default_value=float(A.get('seesat',.6));h2.inputs['Value'].default_value=float(A.get('see',.55));n.links.new(mn.outputs[0],h2.inputs['Color']);n.links.new(lerp(n,lp.outputs['Is Camera Ray'],hs.outputs[0],h2.outputs[0],True),n.nodes['Background'].inputs[0]);n.nodes['Background'].inputs[1].default_value=float(A.get('sky',.6))
l=bpy.data.lights.new('sun','SUN');l.energy=float(A.get('sun',4));l.angle=math.radians(float(A.get('soft',.6)));l.color=(1,.93,.83);o=link('sun',l);d=Vector([float(v) for v in A.get('ray','1,1.05,-.95').split(',')]);o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
# a white card in front for the name and the cloud only, and a window from the side, along the leather's folds
fr=area((0,-20,1),(0,0,0),14,float(A.get('front',900)));rc=bpy.data.collections.new('metal');rc.objects.link(name);rc.objects.link(cloud);fr.light_linking.receiver_collection=rc
area((-8,-3.2,5),(0,.7,-.5),4,float(A.get('rake',500)),(.93,.96,1))
sc.render.resolution_x=int(A.get('w',560));sc.render.resolution_y=int(A.get('h',800))
at=[float(v) for v in A.get('at','-2.2,-15,.4').split(',')];to=[float(v) for v in A.get('to','-.4,0,-.35').split(',')];cam(at,to,float(A.get('lens',62)),float(A.get('f',2.8))*.05,(-1,-.2,-1))
sc.camera.data.sensor_fit='VERTICAL';sc.camera.data.sensor_height=36
sc.view_settings.view_transform=A.get('view','Khronos PBR Neutral');sc.view_settings.exposure=float(A.get('ev',0))
bpy.ops.render.render(write_still=True)
