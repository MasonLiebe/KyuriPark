# Draft, 2026-12-27: Archive 034's charms on a thin nylon bag, in a camera's flash. Its cloth is cloth.py's (body.npz, yoke.npz in cloth=).
# python nylon.py dir=npz-folder cloth=folder hdr=file body=#hex yoke=#hex web=#hex w= h= n= out=
import sys
D=__file__.rsplit("/",1)[0]+"/../../tools/archive-restage"
for k in('late=3.2','back=.6','puff=.48','lean=-5'):
    if not any(a.startswith(k.split('=')[0]+'=') for a in sys.argv):sys.argv.append(k)
exec(open(D+"/keyring3d.py").read().replace('__file__.rsplit("/",1)[0]','D').split("# the place\n")[0])
from mathutils import noise,Matrix,Quaternion
# as things are when they hang: turned a little, each its own way; the wire no perfect circle, but true at the holes
for o,a in((dragon,float(A.get('yawd',-7))),(name,float(A.get('yawn',5)))):o.rotation_quaternion=Quaternion((0,0,1),math.radians(a))@o.rotation_quaternion
for q in bpy.data.objects['wire'].data.splines[0].points:
    a=math.atan2(q.co[2]-C[1],q.co[0]-C[0]);w=min(1,min(abs((a-b+math.pi)%(2*math.pi)-math.pi) for b in at)/.6);k=1+w*w*(.016*math.sin(2*a+.9)+.009*math.sin(5*a+2));q.co[0]=C[0]+(q.co[0]-C[0])*k;q.co[2]=C[1]+(q.co[2]-C[1])*k
# the enamel's clear coat: poured, so not quite level, and handled
e_=bpy.data.materials['enamel'].node_tree;p_=e_.nodes['Principled BSDF'];p_.inputs['Coat Weight'].default_value=1;g_=e_.nodes.new('ShaderNodeTexCoord')
def ntex(s,d):x=e_.nodes.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=s;x.inputs['Detail'].default_value=d;e_.links.new(g_.outputs['Object'],x.inputs['Vector']);return x.outputs[0]
u_=e_.nodes.new('ShaderNodeBump');u_.inputs['Distance'].default_value=.02;u_.inputs['Strength'].default_value=.35;e_.links.new(ntex(1.6,2),u_.inputs['Height']);e_.links.new(p_.inputs['Normal'].links[0].from_socket,u_.inputs['Normal']);e_.links.new(u_.outputs[0],p_.inputs['Coat Normal'])
r_=e_.nodes.new('ShaderNodeMapRange');r_.inputs[1].default_value=.4;r_.inputs[2].default_value=.7;r_.inputs[3].default_value=.05;r_.inputs[4].default_value=.17;e_.links.new(ntex(3.5,9),r_.inputs[0]);e_.links.new(r_.outputs[0],p_.inputs['Coat Roughness'])
G=.8;Y0=1.02;SW=.52;UP=2.4;SEAM=1.7;TH=.05
def nylon(name,h,rough,shine):  # very thin: a soft satin, some light coming through, paler where it lies on what is behind it
    m,n,b=mixmat(name);g=n.nodes.new('ShaderNodeNewGeometry');at=n.nodes.new('ShaderNodeAttribute');at.attribute_name='touch'
    c=lin(h);pale=[q*.55+.45*w for q,w in zip(c,lin('#e2d8d2'))]
    no=n.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1.3;no.inputs['Detail'].default_value=5;n.links.new(g.outputs['Position'],no.inputs['Vector']);mu=n.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';n.links.new(at.outputs['Fac'],mu.inputs[0]);n.links.new(no.outputs[0],mu.inputs[1])
    col=lerp(n,mu.outputs[0],c,(*pale[:3],1),True);n.links.new(col,b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=float(A.get('spec',.45));b.inputs['Sheen Weight'].default_value=float(A.get('sheen',.3));b.inputs['Sheen Roughness'].default_value=.5
    prev=None  # its threads, across and down, and the least unevenness of the weave
    for dr,sc_ in(('X',55),('Z',55)):
        w=n.nodes.new('ShaderNodeTexWave');w.bands_direction=dr;w.inputs['Scale'].default_value=sc_;w.inputs['Distortion'].default_value=1.2;w.inputs['Detail Scale'].default_value=3;n.links.new(g.outputs['Position'],w.inputs['Vector']);bu=n.nodes.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.0016;bu.inputs['Strength'].default_value=float(A.get('weave',.05));n.links.new(w.outputs['Fac'],bu.inputs['Height'])
        if prev:n.links.new(prev.outputs[0],bu.inputs['Normal'])
        prev=bu
    nn=n.nodes.new('ShaderNodeTexNoise');nn.inputs['Scale'].default_value=4;nn.inputs['Detail'].default_value=9;nn.inputs['Roughness'].default_value=.6;n.links.new(g.outputs['Position'],nn.inputs['Vector']);bu=n.nodes.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.03;bu.inputs['Strength'].default_value=float(A.get('crinkle',.5));n.links.new(nn.outputs[0],bu.inputs['Height']);n.links.new(prev.outputs[0],bu.inputs['Normal']);prev=bu
    n.links.new(prev.outputs[0],b.inputs['Normal'])
    tr=n.nodes.new('ShaderNodeBsdfTranslucent');n.links.new(col,tr.inputs[0]);mx=n.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=float(A.get('thin',.2))
    # the satin: the threads' own shine, wide and pale
    gl=n.nodes.new('ShaderNodeBsdfAnisotropic');gl.inputs['Roughness'].default_value=float(A.get('satin',.62));gl.inputs['Color'].default_value=[*[min(1,q*.4+.6) for q in c[:3]],1];n.links.new(prev.outputs[0],gl.inputs['Normal']);ms=n.nodes.new('ShaderNodeMixShader');ms.inputs[0].default_value=shine;n.links.new(b.outputs[0],ms.inputs[1]);n.links.new(gl.outputs[0],ms.inputs[2]);o=n.nodes['Material Output'];n.links.new(ms.outputs[0],mx.inputs[1]);n.links.new(tr.outputs[0],mx.inputs[2]);n.links.new(mx.outputs[0],o.inputs[0]);return m
def sheet_(name,f,m,k):
    P=np.load(A['cloth']+'/'+f+'.npz')['P'].copy();nz,nx,_=P.shape;y=Y0+P[...,1]*k
    lo=.71+.0*y;y=np.where(y<lo+.08,lo+.08*np.exp((y-lo-.08)/.08),y)  # never as far as the charms
    if f=='yoke':
        u=np.clip((np.abs(P[...,0])-SW)/.35,0,1);y=np.maximum(y,G+.012-(.3*u*u))
        u=np.exp(-np.clip(np.abs(P[...,0])-SW+.1,0,9)/.12)*np.exp(-((P[...,2]-2.05)/.5)**2);y=y*(1-u)+(G+.012)*u
    touch=np.clip(1-(Y0+.03-y)/.07,0,1);P[...,1]=y;me=bpy.data.meshes.new(name);me.from_pydata(P.reshape(-1,3).tolist(),[],[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(nz-1) for i in range(nx-1)])
    me.attributes.new('touch','FLOAT','POINT').data.foreach_set('value',touch.ravel().astype('f'))
    for p in me.polygons:p.use_smooth=True
    o=link(name,me,m);s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=1;return P
body=sheet_('body','body',nylon('nb',A.get('body','#dfc7c2'),float(A.get('nr',.53)),float(A.get('shine',.035))),float(A.get('fold',1.75)))
yoke=sheet_('yoke','yoke',nylon('ny',A.get('yoke','#a19d99'),float(A.get('nr',.53))+.1,.03),.8)
me=bpy.data.meshes.new('lining');me.from_pydata([(-6,Y0+.1,-8),(6,Y0+.1,-8),(6,Y0+.1,7),(-6,Y0+.1,7)],[],[(0,1,2,3)]);link('lining',me,mat('lining','#d9d4cf',.8))
# the handle: ribbed webbing, tucked into the seam, sewn, then lifting off
lift=lambda z:.36*(lambda u:u*u*(3-2*u))(min(1,max(0,(z-UP)/.45)))
front=lambda x,z:G-TH-lift(z)+.28*math.exp(-max(0,z-SEAM)/.09)+.012*noise.noise(Vector((x,z*.9,4)))+.02*(x/SW)**4
m,n,b=mixmat('web');b.inputs['Base Color'].default_value=lin(A.get('web','#a7adb9'));b.inputs['Roughness'].default_value=.5;b.inputs['Sheen Weight'].default_value=.4
g=n.nodes.new('ShaderNodeNewGeometry');wv=n.nodes.new('ShaderNodeTexWave');wv.bands_direction='Z';wv.inputs['Scale'].default_value=11;wv.inputs['Distortion'].default_value=.6;wv.inputs['Detail Scale'].default_value=6;n.links.new(g.outputs['Position'],wv.inputs['Vector']);bu=n.nodes.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.011;bu.inputs['Strength'].default_value=.8;n.links.new(wv.outputs['Fac'],bu.inputs['Height']);w2=n.nodes.new('ShaderNodeTexWave');w2.bands_direction='X';w2.inputs['Scale'].default_value=17;w2.inputs['Distortion'].default_value=1.5;n.links.new(g.outputs['Position'],w2.inputs['Vector']);b2=n.nodes.new('ShaderNodeBump');b2.inputs['Distance'].default_value=.005;b2.inputs['Strength'].default_value=.7;n.links.new(w2.outputs['Fac'],b2.inputs['Height']);n.links.new(bu.outputs[0],b2.inputs['Normal']);n.links.new(b2.outputs[0],b.inputs['Normal'])
nw=n.nodes.new('ShaderNodeTexNoise');nw.inputs['Scale'].default_value=5;nw.inputs['Detail'].default_value=8;n.links.new(g.outputs['Position'],nw.inputs['Vector']);cw=lin(A.get('web','#a7adb9'));n.links.new(lerp(n,nw.outputs[0],[q*.72 for q in cw[:3]]+[1],[min(1,q*1.2) for q in cw[:3]]+[1],True),b.inputs['Base Color'])
nx,nz=40,260;z1=6.4;v=[];
for j in range(nz):
    for i in range(nx):x=-SW+2*SW*i/(nx-1);z=SEAM-.02+(z1-SEAM)*j/(nz-1);v.append((x,front(x,z),z))
me=bpy.data.meshes.new('h');me.from_pydata(v,[],[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(nz-1) for i in range(nx-1)])
for p in me.polygons:p.use_smooth=True
o=link('handle',me,m);s=o.modifiers.new('t','SOLIDIFY');s.thickness=TH;s.offset=-1;s=o.modifiers.new('b','BEVEL');s.width=.016;s.segments=3;s.limit_method='ANGLE';s.angle_limit=math.radians(60)
# the thread
import random
rnd=random.Random(4);bm=bmesh.new();PIT=.115
def seam(a,b,y,r=.0125):
    a,b=Vector(a),Vector(b);n=round((b-a).length/PIT);u=(b-a)/n
    for i in range(n):
        p,q=[a+u*(i+t+rnd.uniform(-.03,.03)) for t in(.1,.9)];p,q=[Vector((w.x,y(w.x,w.y),w.y)) for w in(p,q)];d=q-p
        bmesh.ops.create_uvsphere(bm,u_segments=10,v_segments=6,radius=1,matrix=Matrix.Translation((p+q)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((r,r,d.length/2,1)))
e=SW-.07
for z in(UP-.12,UP-.18,UP-.24):seam((-e,z),(e,z),front)
for a,b in(((-e,2),(e,2)),((-e,2),(-e,UP-.12)),((e,2),(e,UP-.12)),((-e,2),(e,UP-.12)),((e,2),(-e,UP-.12))):seam(a,b,front)
def ony(x,z):
    P=yoke;j=int(np.argmin(abs(P[:,P.shape[1]//2,2]-z)));i=int(np.argmin(abs(P[j,:,0]-x)));return float(P[j,i,1])-.004
for s in(-1,1):seam((s*(SW+.05),SEAM+.1),(s*4.9,SEAM+.1),ony)
me=bpy.data.meshes.new('st');bm.to_mesh(me)
for p in me.polygons:p.use_smooth=True
link('stitches',me,mat('thread',A.get('thread','#d8c6c2'),.6))
# the light: a dim street all round, and the flash, a little above the lens and to its left
wl=bpy.data.worlds.new('w');sc.world=wl;wl.use_nodes=True;n=wl.node_tree;t=n.nodes.new('ShaderNodeTexEnvironment');t.image=bpy.data.images.load(A['hdr']);mn=n.nodes.new('ShaderNodeVectorMath');mn.operation='MINIMUM';mn.inputs[1].default_value=(4,)*3;hs=n.nodes.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.12;n.links.new(t.outputs[0],mn.inputs[0]);n.links.new(mn.outputs[0],hs.inputs['Color']);n.links.new(hs.outputs[0],n.nodes['Background'].inputs[0]);n.nodes['Background'].inputs[1].default_value=float(A.get('sky',.55))
area([float(q) for q in A.get('flashat','-6,-12.5,7.5').split(',')],(-.4,.8,-.6),float(A.get('flashsize',.9)),float(A.get('flash',2700)),(1,.97,.93))
fr=area((0,-20,1),(0,0,0),14,float(A.get('front',500)));rc=bpy.data.collections.new('metal');rc.objects.link(name);rc.objects.link(cloud);fr.light_linking.receiver_collection=rc
gl_=area((-7,-14,-3.2),(-1.4,0,-1.4),4.2,float(A.get('glare',1100)),(1,.98,.95),7);gl_.rotation_euler.rotate_axis('Z',.45);rd=bpy.data.collections.new('enamel');rd.objects.link(dragon);gl_.light_linking.receiver_collection=rd  # a window, only for the enamel to shine in
sc.render.resolution_x=int(A.get('w',700));sc.render.resolution_y=int(A.get('h',1000))
at=[float(v) for v in A.get('at','-2.5,-11.5,.7').split(',')];to=[float(v) for v in A.get('to','-.42,0,-.4').split(',')];cam(at,to,float(A.get('lens',50)),float(A.get('f',.8)),(-1,.2,-1));sc.camera.rotation_euler.rotate_axis('Z',math.radians(float(A.get('roll',-2.5))));sc.camera.data.sensor_fit='VERTICAL';sc.camera.data.sensor_height=36
sc.view_settings.view_transform=A.get('view','Khronos PBR Neutral');sc.view_settings.exposure=float(A.get('ev',-.04))
bpy.ops.render.render(write_still=True)
