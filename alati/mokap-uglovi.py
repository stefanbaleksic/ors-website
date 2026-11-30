import glob, numpy as np
from PIL import Image
# fill everything outside an inset rounded rect by clamping rows to the nearest inside pixel
for f in glob.glob('/tmp/claude-0/mok/scr/*hi-*.png'):
    if f.endswith('-c.png'): continue
    a=np.asarray(Image.open(f).convert('RGB')).copy(); h,w,_=a.shape
    R=int(w*0.16)
    for y in range(h):
        dy=0
        if y<R: dy=R-y
        elif y>h-1-R: dy=y-(h-1-R)
        if dy==0: continue
        dx=R-int(np.sqrt(max(R*R-dy*dy,0)))+2
        dx=min(dx,w//2-1)
        a[y,:dx]=a[y,dx]; a[y,w-dx:]=a[y,w-dx-1]
    Image.fromarray(a).save(f[:-4]+'-c.png')
print('ok')
