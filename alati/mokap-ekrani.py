import glob, numpy as np
from PIL import Image
out='/tmp/claude-0/mok/scr/'
for f in sorted(glob.glob('/tmp/claude-0/pdfimg/ioshi-*.png')+glob.glob('/tmp/claude-0/pdfimg/andhi-*.png')):
    im=Image.open(f).convert('RGB'); a=np.asarray(im).astype(int)
    H,W,_=a.shape; lum=a.mean(2)
    dark=lum<70
    # left phone: columns 0..W/2
    geo=None
    for side,(x0,x1) in (('l',(0,W//2)),('r',(W//2,W))):
        d=dark[:,x0:x1]
        if side=='l':
            cols=np.where(d.sum(0)>H*0.3)[0]; rows=np.where(d.sum(1)>(x1-x0)*0.3)[0]
            L,R=cols.min()+x0,cols.max()+x0; T,B=rows.min(),rows.max()
            mid=(T+B)//2; t=0
            while dark[mid,L+t]: t+=1
            tt=0
            # top bezel thickness at center column? island interferes; use t
            geo=(L-0,T,R,B,t)
        else:
            L2=L+ (np.where(dark[mid,W//2:])[0].min()+W//2 - L)
            g=(L2,T,L2+(R-L),B,t)
        LL,TT,RR,BB,t=geo if side=='l' else g
        i=t+2
        box=(LL+i,TT+i,RR-i+1,BB-i+1)
        s=im.crop(box)
        n=f.split('/')[-1][:-4]+('' if side=='l' else '-tamno')
        s.save(out+n+'.png'); print(n,box,s.size, round(s.size[0]/s.size[1],3))
