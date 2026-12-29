# Build aligned finish layers: each option = its picture cut to the area that finish owns.
import numpy as np, sys, os, json
from PIL import Image, ImageFilter
from concurrent.futures import ProcessPoolExecutor
W,H=1920,1080
G='gen/'; O='/home/user/Epoxy-YYC/studio/elegance/img/'
os.makedirs(O,exist_ok=True)
ld=lambda n:np.asarray(Image.open(G+n+'.png').convert('RGB').resize((W,H),Image.LANCZOS)).astype(np.float32)
def clean(m,close,blur,opn=3):
    im=Image.fromarray((m*255).astype(np.uint8))
    if opn: im=im.filter(ImageFilter.MinFilter(opn)).filter(ImageFilter.MaxFilter(opn))
    im=im.filter(ImageFilter.MaxFilter(close)).filter(ImageFilter.MinFilter(close))
    return np.asarray(im).astype(np.float32)/255
from scipy import ndimage as nd
def fill(m,maxpx,keep=400):
    b=m>.5
    lab,n=nd.label(~b); sz=nd.sum(~b,lab,range(1,n+1)); b|=np.isin(lab,[i+1 for i,v in enumerate(sz) if v<maxpx])
    lab,n=nd.label(b); sz=nd.sum(b,lab,range(1,n+1)); b&=~np.isin(lab,[i+1 for i,v in enumerate(sz) if v<keep])
    return b.astype(np.float32)
soft=lambda m,b:np.asarray(Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(b))).astype(np.float32)/255
d=lambda a,b:np.abs(a-b).max(2)
ROOMS={'k':('kitchen0',{'cab':['black','green','cream'],'stone':['black','gold','sand'],'floor':['dark','herr','nat'],'metal':['black','brass','gold']}),
 'l':('living',{'cab':['black','green','cream'],'fire':['steel','brick','trav'],'floor':['dark','herr','nat']}),
 'b':('bath',{'cab':['black','green','cream'],'tile':['char','green','trav'],'metal':['black','brass','gold']})}
def room(r):
    bn,els=ROOMS[r]; base=ld(bn); V={e:{o:ld(f'{r}_{e}_{o}') for o in os_} for e,os_ in els.items()}
    M={}
    for e in els:
        k=os_=els[e]
        if e=='metal':
            m=np.maximum(d(V[e]['black'],base)>62, 0).astype(np.float32); M[e]=fill(clean(m,3,1,0),6,14)
        else:
            dark=[o for o in ('black','char','steel','dark') if o in V[e]][0]
            m=(d(V[e][dark],base)>38).astype(np.float32)
            if e=='tile': m=np.maximum(m,(d(V[e]['green'],base)>45).astype(np.float32))
            M[e]=clean(m,7,1)
            if r in 'l': M[e]=fill(M[e],3000)
            if e=='tile': M[e][950:,780:1140]=1; M[e]=fill(M[e],60)
    # who wins where areas meet: metal > cabinets > stone/fire > floor/tile
    if r=='k': M['stone']*=1-M['cab']; M['floor']*=(1-M['cab'])*(1-M['stone'])
    if r=='l': M['fire']*=1-M['cab']; M['floor']*=(1-M['cab'])*(1-M['fire'])
    if r=='b': M['tile']*=1-M['cab']
    st=np.ones((3,3),bool); dl=lambda m,n:nd.binary_dilation(m>.5,st,iterations=n)
    A=[e for e in els if e!='metal']; orig={e:M[e].copy() for e in A}; Z={}
    for e in A:
        o=np.zeros((H,W),bool)
        for f in A:
            if f!=e: o|=dl(orig[f],4)
        Z[e]=o&dl(orig[e],4); M[e]=np.maximum(orig[e],(Z[e]&dl(orig[e],2)).astype(np.float32))
    meta={}
    Image.fromarray(base.astype(np.uint8)).save(O+r+'_base.webp',quality=84,method=6)
    for e in els:
        m=soft(M[e],.8); ys,xs=np.where(m>.02); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
        meta[e]=[int(x0),int(y0),int(x1-x0),int(y1-y0)]
        Image.fromarray((M[e]*255).astype(np.uint8)).resize((640,360)).save(f'gen/_m_{r}_{e}.png')
        if e!='metal':
            core=nd.binary_erosion(M[e]>.5,iterations=5,border_value=1); idx=nd.distance_transform_edt(~core,return_distances=False,return_indices=True)
            dist=nd.distance_transform_edt(~core)
            use=(dist>0)&(dist<14)&Z[e]
            bak={}
            for o in els[e]:
                P=V[e][o].copy(); P[use]=V[e][o][idx[0][use],idx[1][use]]; bak[o]=P
        else: bak={o:(V[e][o]*(.62 if o=='black' else 1)) for o in els[e]}
        for o in els[e]:
            a=np.dstack([bak[o],m*255])[y0:y1,x0:x1].clip(0,255).astype(np.uint8)
            Image.fromarray(a,'RGBA').save(f'{O}{r}_{e}_{o}.webp',quality=82,method=4)
    return r,meta
if __name__=='__main__':
    with ProcessPoolExecutor(3) as p: meta=dict(p.map(room,ROOMS))
    json.dump(meta,open(O+'layers.json','w')); print(json.dumps(meta))
