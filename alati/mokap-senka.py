import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
def senka(im, phones=None, pad_frac=0.07, opacity=0.30):
    """Doda meku senku ispod svakog telefona (phones: lista (L,R) kolona), sa providnim prostorom ispod."""
    im=im.convert('RGBA'); a=np.asarray(im)[...,3]; H,W=a.shape
    pad=int(H*pad_frac)
    out=Image.new('RGBA',(W,H+pad),(0,0,0,0))
    sh=Image.new('L',(W,H+pad),0); d=ImageDraw.Draw(sh)
    if phones is None:
        cols=np.where((a>200).sum(0)>H*0.3)[0]; phones=[(cols.min(),cols.max())]
    for L,R in phones:
        rows=np.where(a[:,L:R].max(1)>200)[0]; B=rows.max()
        w=R-L; cx=(L+R)/2; eh=max(6,int(w*0.045))
        d.ellipse((cx-w*0.46,B-eh*0.9,cx+w*0.46,B+eh*1.1),fill=int(255*opacity))
    sh=sh.filter(ImageFilter.GaussianBlur(max(4,int(W*0.012))))
    shade=Image.new('RGBA',(W,H+pad),(40,20,35,255)); shade.putalpha(sh)
    out.alpha_composite(shade); out.alpha_composite(im,(0,0))
    return out
