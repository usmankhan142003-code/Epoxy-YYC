# Cuts each finish picture down to just the part it changes, lined up to the base photo.
# python make-layers.py <folder with the full pictures>
import numpy as np, sys, json, cv2
from scipy import ndimage as nd
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1); W,H=2560,1440; G=sys.argv[1]+'/'; O=sys.argv[2]+'/'
ROOMS={'k':('K',{'cab':['black','green','cream'],'stone':['black','gold','sand'],'floor':['dark','herr'],'metal':['black']}),
 'l':('L',{'fire':['steel','brick','trav'],'floor':['dark','herr']}),
 'b':('E',{'cab':['black','green','cream'],'tile':['char','green','trav'],'metal':['black']})}
ld=lambda n:np.asarray(Image.open(G+n+'.png').convert('RGB').resize((W,H),Image.LANCZOS)).astype(np.float32)
gr=lambda a:cv2.resize(cv2.cvtColor(a.clip(0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY),(960,540)).astype(np.float32)
def edges(a): g=cv2.GaussianBlur(gr(a),(0,0),1.5); return np.hypot(cv2.Sobel(g,5,1,0),cv2.Sobel(g,5,0,1)).clip(0,120)
def align(a,b):
    M=np.eye(2,3,dtype=np.float32)
    try: _,M=cv2.findTransformECC(edges(b),edges(a),M,cv2.MOTION_AFFINE,(3,120,1e-6),None,5)
    except cv2.error: return a,0
    S=np.diag([W/960,H/540,1.]).astype(np.float32); F=(S@np.vstack([M,[0,0,1]])@np.linalg.inv(S))[:2].astype(np.float32)
    c=np.array([[0,0,1],[W,H,1]]).T; mv=np.abs(F@c-c[:2]).max()
    if mv>6: return a,0
    return cv2.warpAffine(a,F,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE),mv
def fill(b,hole,keep):
    for inv,lim in((True,hole),(False,keep)):
        q=~b if inv else b; lab,n=nd.label(q); sz=np.bincount(lab.ravel()); sm=sz<lim; sm[0]=False; s=sm[lab]; b=b|s if inv else b&~s
    return b
def room(r):
    bn,els=ROOMS[r]; base=ld(bn); V={}; M={}; info=[]
    for e,os_ in els.items():
        for o in os_: V[e,o],mv=align(ld(f'{bn}_{e}_{o}'),base); info.append(f'{e}_{o}:{mv:.1f}')
        # tone-match on the untouched area, then difference
        D=[]
        for o in os_:
            d=np.abs(V[e,o]-base).max(2); q=d<18; V[e,o]=V[e,o]+(base[q]-V[e,o][q]).mean(0); D.append(cv2.GaussianBlur(np.abs(V[e,o]-base).max(2),(0,0),1.1))
        if e=='metal': M[e]=fill(D[0]>34,55,105)
        else:
            m=(D[0]>30)|(sum(D[1:])/max(1,len(D)-1)>42 if len(D)>1 else False)
            m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3))); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((11,11)))>0; M[e]=fill(m,4400 if e in('fire','cab','floor') else 1250,1600)
    if r=='l': M['fire'][:,:1813]=False; M['floor'][:1000]=False
    if r=='k': M['floor'][:747]=False; M['stone'][:507]=False
    if r=='b': M['cab'][:,:1533]=False; M['cab'][:853]=False; M['cab']=fill(M['cab'],4400,1600)
    A=[e for e in els if e!='metal']; own=np.zeros((H,W),bool)
    for e in A: M[e]&=~own; own|=M[e]
    if 'metal' in M:
        lum=base.mean(2)/255
        for o,c in(('black',(34,34,36)),('brass',(186,140,72)),('gold',(226,186,118))):
            V['metal',o]=np.clip(np.array(c,np.float32)*(np.clip(lum,0,1)[...,None]**1.05)*(1.75 if o!='black' else 1.2),0,255); els['metal']+=[o]*(o not in els['metal'])
    st=np.ones((3,3),bool); meta={}
    Image.fromarray(base.clip(0,255).astype(np.uint8)).save(O+r+'_base.webp',quality=88,method=4)
    for e in els:
        others=np.zeros((H,W),bool)
        for f in A:
            if f!=e and e!='metal': others|=nd.binary_dilation(M[f],st,iterations=3)
        grow=M[e]|(nd.binary_dilation(M[e],st,iterations=2)&others)
        a=cv2.GaussianBlur(grow.astype(np.float32),(0,0),.8); ys,xs=np.where(a>.02); x0,x1,y0,y1=int(xs.min()),int(xs.max())+1,int(ys.min()),int(ys.max())+1
        meta[e]=[x0,y0,x1-x0,y1-y0]
        for o in els[e]:
            P=V[e,o].copy()
            if e!='metal':
                core=nd.binary_erosion(M[e],st,iterations=3,border_value=1); idx=nd.distance_transform_edt(~core,return_distances=False,return_indices=True); u=grow&~core&others; P[u]=P[idx[0][u],idx[1][u]]
            Image.fromarray(np.dstack([P,a*255])[y0:y1,x0:x1].clip(0,255).astype(np.uint8),'RGBA').save(f'{O}{r}_{e}_{o}.webp',quality=84,method=4)
        # small map used to know which item was tapped
    hit=np.zeros((108,192),np.uint8)
    for i,e in enumerate(els): 
        m=nd.binary_dilation(M[e],st,iterations=11) if e=='metal' else M[e]; hit[cv2.resize(m.astype(np.float32),(192,108),interpolation=cv2.INTER_AREA)>(.25 if e=='metal' else .4)]=i+1
    meta['hit']=''.join(map(str,hit.ravel())); return r,meta,info
if __name__=='__main__':
    with ProcessPoolExecutor(3) as p: R=list(p.map(room,ROOMS))
    json.dump({r:m for r,m,_ in R},open(O+'layers.json','w'))
    for r,m,i in R: print(r,{k:v for k,v in m.items() if k!='hit'},i)
