# As a compact camera's flash and film leave it: a little spill round the lights, darker corners, soft toe and shoulder, cooler shadows, grain with some size. python film.py in.png out.jpg
import sys,numpy as np
from PIL import Image,ImageFilter
im=Image.open(sys.argv[1]).convert('RGB');W,H=im.size;a=np.asarray(im).astype('float32')/255
br=Image.fromarray((np.clip((a-.6)/.4,0,1)*a*255).astype('uint8'));s=sum(k*np.asarray(br.filter(ImageFilter.GaussianBlur(W*r))).astype('float32')/255 for r,k in((.004,.4),(.02,.3),(.06,.3)))
a=1-(1-a)*(1-np.clip(s*.07,0,1))
y,x=np.mgrid[0:H,0:W];d=np.hypot((x-W*.46)/(W*.5),(y-H*.5)/(H*.5));a*=(1-.16*np.clip(d-.35,0,1.2)**1.6)[...,None]
a=a*.965+.018;a=a+.10*(a-.5)*(4*a*(1-a))
L=a.mean(2,keepdims=True);a+=(1-L)**2*np.array([-.006,0,.010])+L**2*np.array([.008,.002,-.010])
g=np.random.default_rng(7).normal(0,1,(H,W)).astype('float32');g=g+.5*(np.roll(g,1,0)+np.roll(g,1,1)+np.roll(g,-1,0)+np.roll(g,-1,1));g=g/g.std()
a+=(g*.007)[...,None]*(.4+2.4*L*(1-L))
Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(sys.argv[2],quality=93,subsampling=0)
