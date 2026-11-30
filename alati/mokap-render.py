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

def render(psd_path, keep_group, screens, out, hide=(), width=None, nobg=False, force=False, recolor=None, crop=None):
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
    if recolor:
        import colorsys
        for l in psd.descendants():
            key=(l.parent.name+'/' if l.parent is not psd else '')+l.name
            if l.kind!='pixel' or key not in recolor: continue
            c=l.numpy('color').copy(); rules=recolor[key]
            r,g,b=c[...,0],c[...,1],c[...,2]
            mx=c.max(2); mn=c.min(2); d=mx-mn+1e-6
            h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60
            S=np.where(mx>0,(mx-mn)/(mx+1e-6),0); V=mx
            outc=c.copy()
            for (hlo,hhi,smin,vmin,th,ks,kv) in rules:
                inh=((h>=hlo)&(h<=hhi)) if hlo<=hhi else ((h>=hlo)|(h<=hhi))
                w=np.clip((S-smin)/0.04,0,1)*np.clip((V-vmin)/0.05,0,1)*inh
                ns=np.clip(S*ks,0,1); nv=np.clip(V*kv,0,1)
                hh=(th/60.0); i=np.floor(hh)%6; f=hh-np.floor(hh)
                p=nv*(1-ns); q=nv*(1-ns*f); t=nv*(1-ns*(1-f))
                sel=[(nv,t,p),(q,nv,p),(p,nv,t),(p,q,nv),(t,p,nv),(nv,p,q)][int(i)]
                nc=np.stack(sel,-1)
                outc=outc*(1-w[...,None])+nc*w[...,None]
            def fk(channel=None, real_mask=True, _c=outc.astype(np.float32), _o=l.numpy):
                if channel=='color': return _c
                return _o(channel, real_mask=real_mask) if channel=='mask' else _o(channel)
            l.numpy=fk
    im=psd.composite(force=force)
    if crop: im=im.crop(tuple(crop))
    bb=im.getbbox() if nobg else None
    if bb: im=im.crop(bb)
    if width: im=im.resize((width,round(im.height*width/im.width)),Image.LANCZOS)
    im.save(out)
    print(out, im.size, 'sos', len(sos))

if __name__=='__main__':
    a=json.loads(sys.argv[1]); render(**a)
