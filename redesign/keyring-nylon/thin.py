# Very thin nylon, gathered under the handle and pulled down and aside, so its creases are long, fine and straight, with flat cloth between. CPU only.
# python thin.py out.npz x0 x1 z0 z1 step extra=.03 side=.8 reach=5 amp=.1 bend=.3 seed=8 fr=18
import bpy,sys,time,numpy as np
from mathutils import noise,Vector
out=sys.argv[1];x0,x1,z0,z1,st=map(float,sys.argv[2:7]);A=dict(a.split('=') for a in sys.argv[7:]);F=lambda k,d:float(A.get(k,d))
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.gravity=(0,0,-1)
nx=int((x1-x0)/st)+1;nz=int((z1-z0)/st)+1;v=[];pin=[];sd=int(F('seed',8))+.37;am=F('amp',.1);top=F('top',1)
for j in range(nz):
    for i in range(nx):
        x=x0+(x1-x0)*i/(nx-1);z=z0+(z1-z0)*j/(nz-1);e=min(i,nx-1-i,j,nz-1-j)*st
        y=0  # folds run out from under the handle, and from where the sides are held
        for cx,cz,w,s_ in((0,z1+1.0,1,0),(x0-1.2,-1.8,F('side',.8),20),(x1+1.2,-3.4,F('side',.8),40)):
            a=(np.arctan2(z-cz,abs(x-cx)) if s_ else np.arctan2(x-cx,cz-z))+.09*noise.noise(Vector((x*.45,z*.45,sd+s_+9)));d=np.hypot(x-cx,z-cz);y-=am*w*np.exp(-(d/F('reach',5))**2)*(.6+noise.noise(Vector((a*7,d*.2,sd+s_)))+.6*noise.noise(Vector((a*17,d*.25,sd+s_+4))))
        y=(y-am*.2*noise.noise(Vector((x*1.6,z*1.6,sd+8))))*(lambda q:q*q*(3-2*q))(min(1,e/.9))
        v.append((x,y,z))
        if e<1e-6:pin.append(j*nx+i)
f=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(nz-1) for i in range(nx-1)]
me=bpy.data.meshes.new('c');me.from_pydata(v,[],f);o=bpy.data.objects.new('c',me);sc.collection.objects.link(o)
g=o.vertex_groups.new(name='pin');g.add(pin,1,'REPLACE')
m=o.modifiers.new('cl','CLOTH');s=m.settings;s.vertex_group_mass='pin';s.shrink_min=s.shrink_max=-F('extra',.03);s.quality=8;s.mass=.05;s.tension_stiffness=40;s.compression_stiffness=30;s.shear_stiffness=12;s.bending_stiffness=F('bend',.3);s.air_damping=2;s.tension_damping=s.compression_damping=8
fr=int(F('fr',18));m.point_cache.frame_end=fr
t=time.time()
for q in range(1,fr+1):sc.frame_set(q)
d=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;P=np.array([p.co[:] for p in d.vertices]).reshape(nz,nx,3);
P[...,1]=.04-.03*np.logaddexp(0,(.04-P[...,1])/.03)  # what is behind it: there the cloth lies flat
for ax in(0,1):  # the last roughness of the grid, not the cloth's
    Q=P[...,1];lo=np.roll(Q,1,ax);hi=np.roll(Q,-1,ax);W=(lo+2*Q+hi)/4;W[0]=Q[0];W[-1]=Q[-1];W[:,0]=Q[:,0];W[:,-1]=Q[:,-1];P[...,1]=W
np.savez(out,P=P);print('secs',round(time.time()-t),'y',P[...,1].min().round(3),P[...,1].max().round(3))
from PIL import Image
a=np.gradient(P[...,1],axis=1)/st;c=np.gradient(P[...,1],axis=0)/st;n=np.stack([a,-np.ones_like(a),c],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);l=np.array([-.5,-.7,.5]);l/=np.linalg.norm(l);Image.fromarray((np.clip(n@l,0,1)*255).astype('uint8')[::-1]).resize((820,710)).save(out+'.png')
