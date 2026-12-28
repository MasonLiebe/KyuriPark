# Thin nylon, sewn down round its edge with more cloth than room, crumpling. CPU only. python cloth.py out.npz x0 x1 z0 z1 step extra seed frames depth-of-first-folds bending
import bpy,sys,time,numpy as np
from mathutils import noise,Vector
out=sys.argv[1];x0,x1,z0,z1,st,ex=map(float,sys.argv[2:8]);seed=int(sys.argv[8]);fr=int(sys.argv[9]);amp=float(sys.argv[10]);bend=float(sys.argv[11])
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.gravity=(0,0,-2)
nx=int((x1-x0)/st)+1;nz=int((z1-z0)/st)+1
v=[];
for j in range(nz):
    for i in range(nx):
        x=x0+(x1-x0)*i/(nx-1);z=z0+(z1-z0)*j/(nz-1);e=min(i,nx-1-i,j,nz-1-j)
        v.append((x,(-amp*(.5+noise.noise(Vector((x*.75+z*.55,z*.3-x*.2,seed))))-amp*.5*noise.noise(Vector((x*.9-z*1.3,z*.3+x*.35,seed+5)))-.02*noise.noise(Vector((x*3,z*2,seed+9))))*min(1,e*st/.7),z))
f=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(nz-1) for i in range(nx-1)]
me=bpy.data.meshes.new('c');me.from_pydata(v,[],f);o=bpy.data.objects.new('c',me);sc.collection.objects.link(o)
g=o.vertex_groups.new(name='pin');g.add([j*nx+i for j in range(nz) for i in range(nx) if min(i,nx-1-i,j,nz-1-j)==0],1,'REPLACE')
m=o.modifiers.new('cl','CLOTH');s=m.settings;s.vertex_group_mass='pin';s.shrink_min=-ex;s.shrink_max=-ex;s.quality=6;s.mass=.15;s.tension_stiffness=s.compression_stiffness=25;s.shear_stiffness=8;s.bending_stiffness=bend;s.air_damping=2;s.tension_damping=s.compression_damping=10
m.collision_settings.use_collision=True;m.collision_settings.distance_min=.012;m.point_cache.frame_end=fr
# the padding behind it
b=bpy.data.meshes.new('b');b.from_pydata([(x0-1,.06,z0-1),(x1+1,.06,z0-1),(x1+1,.06,z1+1),(x0-1,.06,z1+1)],[],[(0,1,2,3)]);bo=bpy.data.objects.new('b',b);sc.collection.objects.link(bo);bo.modifiers.new('k','COLLISION');bo.collision.thickness_outer=.01
t=time.time()
for k in range(1,fr+1):sc.frame_set(k)
d=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;P=np.array([p.co[:] for p in d.vertices]).reshape(nz,nx,3);np.savez(out,P=P);print('secs',time.time()-t,'verts',nx*nz,'y',P[...,1].min(),P[...,1].max())
from PIL import Image
a=np.gradient(P[...,1],axis=1)/st;c=np.gradient(P[...,1],axis=0)/st;n=np.stack([a,-np.ones_like(a),c],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);l=np.array([-.5,-.6,.6]);l/=np.linalg.norm(l);Image.fromarray((np.clip(n@l,0,1)*255).astype('uint8')[::-1]).resize((nx*3,nz*3)).save(out+'.png')
