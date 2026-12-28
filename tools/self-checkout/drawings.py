# The team's drawings on one paper in the project's own colors: python3 drawings.py IN OUT (folders). The drawing is
# theirs, line for line: its ink made black and even, its yellow, green and red the page's, the scan's frame taken off.
# IN holds board-01..12.png, sketch.png, lights.png and wireframe.png as cut from the reports.
import sys,os,numpy as np
from PIL import Image,ImageFilter
I,O=sys.argv[1:3];PAPER=np.array([241,240,237.]);INK=np.array([20,19,18.])
PAL={'y':(255,217,94),'g':(88,169,108),'r':(232,35,59)}
step=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def redraw(im,k,lo=.2,hi=.62):
    im=im.convert('RGB').resize((im.width*k,im.height*k),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.35*k));a=np.asarray(im).astype(float)/255
    mx,mn=a.max(2),a.min(2);sat=(mx-mn)/np.maximum(mx,.01);r,g,b=a[...,0],a[...,1],a[...,2]
    c=step(sat,.1,.3)*step(mx,.35,.6);hue=np.where((r>g*1.25)[...,None],np.array(PAL['r'],float),np.where((g>r*1.1)[...,None],np.array(PAL['g'],float),np.array(PAL['y'],float)))
    ink=step(1-mx,lo,hi);o=PAPER*(1-c[...,None])+hue*c[...,None];return o*(1-ink[...,None])+INK*ink[...,None]
save=lambda a,n:Image.fromarray(a.clip(0,255).round().astype('uint8')).save(os.path.join(O,n),optimize=True)
for n in(2,3,4,5,8,9,10,11):   # the four moments the page shows, from both sides
    im=Image.open(f'{I}/board-{n:02d}.png').convert('RGB');a=np.asarray(im).copy();d=255-a.max(2).astype(int)
    y=70+int(np.argmax(d[70:105].mean(1)))                    # the frame's top line, where nothing drawn crosses it
    for x in range(a.shape[1]):
        if d[y-9:y-5,x].max()<40 or d[y+6:y+10,x].max()<40:
            if a[y-5:y+6,x].max()>0:a[y-5:y+6,x]=np.where(d[y-9:y-5,x].max()<d[y+6:y+10,x].max(),a[y-7,x],a[y+8,x])
    save(redraw(Image.fromarray(a[2:427,9:499]),3),f'board-{n:02d}.png')
for n in('sketch','lights'):
    a=redraw(Image.open(f'{I}/{n}.png'),1);on=np.abs(a-PAPER).max(2)>60;y=np.where(on.any(1))[0];x=np.where(on.any(0))[0]
    save(a[y[0]:y[-1]+1,x[0]:x[-1]+1],n+'.png')   # to the drawing's own edge: the page gives the margin
