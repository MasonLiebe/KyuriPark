# The team's drawings on one paper in the project's own colors: python3 drawings.py IN OUT (folders). The drawing is
# theirs, line for line: its ink made black and even, its yellow, green and red the page's, the scan's frame taken off.
# IN holds sheet-customer.png, sheet-staff.png, sketch.png and lights.png as cut from the reports.
import sys,os,numpy as np
from PIL import Image,ImageFilter,ImageChops
I,O=sys.argv[1:3];PAPER=np.array([241,240,237.]);INK=np.array([20,19,18.])
PAL={'y':(255,217,94),'g':(88,169,108),'r':(232,35,59)}
step=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def redraw(im,k,lo=.13,hi=.55):
    im=im.convert('RGB').resize((im.width*k,im.height*k),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.35*k));a=np.asarray(im).astype(float)/255
    mx,mn=a.max(2),a.min(2);sat=(mx-mn)/np.maximum(mx,.01);r,g,b=a[...,0],a[...,1],a[...,2]
    c=step(sat,.1,.3)*step(mx,.35,.6);hue=np.where((r>g*1.25)[...,None],np.array(PAL['r'],float),np.where((g>r*1.1)[...,None],np.array(PAL['g'],float),np.array(PAL['y'],float)))
    ink=step(1-mx,lo,hi);o=PAPER*(1-c[...,None])+hue*c[...,None];return o*(1-ink[...,None])+INK*ink[...,None]
save=lambda a,n:Image.fromarray(a.clip(0,255).round().astype('uint8')).save(os.path.join(O,n),optimize=True)
# The storyboards, one picture (the user, 2026-12-27: not in pieces): the two sheets of the report whole, frames, lights
# and all, without their typed captions; the customer's row over the staff's. In thousandths of a sheet's width:
# a frame's corner, then how far its drawing runs over it (left, top, right).
F={'customer':[(42,99,28,55,4),(518,99,8,50,6),(49,552,8,42,8),(525,552,8,63,25),(38,1008,8,36,28),(514,1008,4,8,8)],
   'staff':[(29,113,8,4,3),(511,113,38,70,22),(36,572,8,44,8),(518,572,8,8,8),(25,1033,8,8,8),(507,1033,14,8,8)]}
sheets={k:Image.open(f'{I}/sheet-{k}.png').convert('RGB') for k in F}
def sheet(cols,name,gap=52,row=92,edge=64):
    n=len(F['customer']);rows=[(k,F[k][r:r+cols]) for k in F for r in range(0,n,cols)]
    W=edge*2+cols*442+(cols-1)*gap;H=edge*2+30+len(rows)*306+(len(rows)-1)*row;o=Image.new('RGB',(W*3,H*3),'white')
    for y,(k,fs) in enumerate(rows):
        for x,(fx,fy,l,u,r) in enumerate(fs):
            c=sheets[k].crop(((fx-l)*3,(fy-u)*3,(fx+442+r)*3,(fy+309)*3));at=((edge+x*(442+gap)-l)*3,(edge+30+y*(306+row)-u)*3)
            o.paste(ImageChops.darker(c,o.crop((*at,at[0]+c.width,at[1]+c.height))),at)
    save(redraw(o.resize((o.width*2//3,o.height*2//3),Image.LANCZOS),1),name)
sheet(6,'story.png');sheet(3,'story-tall.png')
for n in('sketch','lights'):
    a=redraw(Image.open(f'{I}/{n}.png'),1);on=np.abs(a-PAPER).max(2)>60;y=np.where(on.any(1))[0];x=np.where(on.any(0))[0]
    save(a[y[0]:y[-1]+1,x[0]:x[-1]+1],n+'.png')   # to the drawing's own edge: the page gives the margin
