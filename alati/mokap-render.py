import sys, json, numpy as np
from PIL import Image
from psd_tools import PSDImage

def coeffs(dst, src):
    # PIL PERSPECTIVE: maps output(dst) -> input(src)
    A=[];B=[]
    for (x,y),(u,v) in zip(dst,src):
        A.append([x,y,1,0,0,0,-u*x,-u*y]);B.append(u)
        A.append([0,0,0,x,y,1,-v*x,-v*y]);B.append(v)
    return np.linalg.solve(np.array(A,float),np.array(B,float))

def render(psd_path, keep_group, screens, out, hide=(), width=None, nobg=False, force=False):
    """screens: list of image paths in order of smart objects found (bottom->top) within keep_group (or whole psd)."""
    psd=PSDImage.open(psd_path)
    root=psd
    if keep_group is not None:
        for g in psd:
            g.visible = (g.name==keep_group)
        root=[g for g in psd if g.name==keep_group][0]
    sos=[l for l in root.descendants() if l.kind=='smartobject' and l.visible]
    for l in root.descendants():
        if l.name in hide or (nobg and l.name=='BG'): l.visible=False
    if nobg:
        for l in psd:
            if l.name in ('BG','Background'): l.visible=False
    for l,sp in zip(sos,screens):
        if sp is None: continue
        x0,y0,x1,y1=l.bbox; W,H=x1-x0,y1-y0
        tb=l.smart_object.transform_box
        quad=[(tb[0]-x0,tb[1]-y0),(tb[2]-x0,tb[3]-y0),(tb[4]-x0,tb[5]-y0),(tb[6]-x0,tb[7]-y0)]
        orig_shape=l.numpy('shape')
        scr=Image.open(sp).convert('RGBA')
        sw,sh=scr.size
        p=int(sw*0.08)
        arr0=np.asarray(scr); arr0=np.pad(arr0,((p,p),(p,p),(0,0)),mode='edge'); scr=Image.fromarray(arr0)
        c=coeffs(quad,[(p,p),(sw+p,p),(sw+p,sh+p),(p,sh+p)])
        # supersample
        big=scr.transform((W,H),Image.PERSPECTIVE,tuple(c),Image.BICUBIC)
        arr=np.asarray(big).astype(np.float32)/255
        color=arr[...,:3]
        sa=arr[...,3]
        os_=orig_shape.reshape(H,W) if orig_shape.size==H*W else orig_shape[...,0]
        # fill holes in the placeholder mask column by column (convex screen)
        op=os_>0.5; fill=os_.copy()
        anyc=op.any(0); top=np.argmax(op,0); bot=H-1-np.argmax(op[::-1],0)
        yy=np.arange(H)[:,None]
        inside=(yy>=top[None,:])&(yy<=bot[None,:])&anyc[None,:]
        fill[inside]=np.maximum(fill[inside],1.0)
        shape=(sa*fill).astype(np.float32)
        osh=orig_shape.shape
        def fake(channel=None, real_mask=True, _c=color, _s=shape, _osh=osh, _orig=l.numpy):
            if channel=='color': return _c
            if channel=='shape': return _s.reshape(_osh)
            return _orig(channel, real_mask=real_mask) if channel=='mask' else _orig(channel)
        l.numpy=fake
    im=psd.composite(force=force)
    bb=im.getbbox() if nobg else None
    if bb: im=im.crop(bb)
    if width: im=im.resize((width,round(im.height*width/im.width)),Image.LANCZOS)
    im.save(out)
    print(out, im.size, 'sos', len(sos))

if __name__=='__main__':
    a=json.loads(sys.argv[1]); render(**a)
