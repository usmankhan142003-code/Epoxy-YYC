import cv2,numpy as np,sys
from scipy import ndimage as nd
P={'F':'foyer2','N':'N2'}
def run(n):
    z=np.load(f'zp/{n}.npz');iz=z['iz'][0];ids=z['id'][0];soft=z['soft'];names=z['names'];lo,hi=z['lo'],z['hi'];H,W=ids.shape
    img=cv2.imread(f'gen/{P.get(n,n)}.png');im=cv2.resize(img,(W,H),interpolation=3)
    mono=np.load(f'zp/{P.get(n,n)}_mono.npy');k=ids//8
    M=z['cam'];f=float(z['f']);C=M[:3,3];yy,xx=np.mgrid[:H,:W];u=(xx+.5)/W-.5;v=-((yy+.5)/H-.5)*H/W
    dirs=np.stack([u,v,-np.full_like(u,f)],-1)@M[:3,:3].T   # world point = C + dirs/(f*iz)... z depth = 1/iz
    pos=C+dirs/f/np.maximum(iz,1e-4)[...,None]
    # outside the house = far away
    main=n in'KLNF';out=(ids<0)|(pos[...,0]<-.05)|((pos[...,0]>50.8)&(not main))|(pos[...,1]<-.1)|(pos[...,1]>23.6)
    sf=np.zeros((H,W),bool);sf[ids>=0]=soft[k[ids>=0]]
    hard=~out&~sf
    inn=nd.binary_erosion(hard,iterations=6)
    A=np.c_[mono[inn],np.ones(inn.sum())];w=np.ones(len(A));y=iz[inn]
    for _ in range(12):
        c=np.linalg.lstsq(A*w[:,None],y*w,rcond=None)[0];r=np.abs(A@c-y);w=1/np.sqrt(1+(r/(np.median(r)*1.5+1e-6))**2)
    ma=np.maximum(mono*c[0]+c[1],.012)
    # local correction from the exact surfaces
    rt=np.log(np.maximum(iz,1e-3)/ma);good=(inn&(np.abs(rt)<.35)).astype('f');g=lambda a,s:cv2.GaussianBlur(a.astype('f'),(0,0),s)
    corr=0;wt=1e-6
    for s,q in((18,1),(60,.08),(200,.005)):corr=corr+q*g(rt*good,s);wt=wt+q*g(good,s)
    ma=ma*np.exp(corr/wt)
    # surfaces as exact planes, borders snapped to the photo
    lab=np.where(out,-2,np.where(sf,-3,ids));L=[l for l in np.unique(lab) if l>=0 and (lab==l).sum()>30]
    best=np.full((H,W),1e9,'f');val=np.full((H,W),.0166,'f');who=np.full((H,W),-2,'i4');R=16
    st=lambda a:np.log(np.maximum(a,.004))
    lm=st(ma)
    for l in L+[-2,-3]:
        m=lab==l
        if not m.any():continue
        d=cv2.distanceTransform((~m).astype('u1'),2,5);near=d<(R if l!=-3 else 10)
        if l>=0:
            ok=m;AA=np.c_[u[ok],v[ok],np.ones(ok.sum())];pc=np.linalg.lstsq(AA,iz[ok],rcond=None)[0];pl=np.maximum(pc[0]*u+pc[1]*v+pc[2],.004)
            co=np.abs(st(pl)-lm)
        elif l==-2:pl=np.full((H,W),.0166,'f');co=np.where(m,.0,np.maximum(0,lm-st(np.array(.045)))+.05)
        else:pl=ma;co=np.full((H,W),.05,'f')
        co=np.where(near,co+d*.006,1e9).astype('f')
        if l!=-2:co=np.where(m,co-.04,co)
        # vote along the picture's own edges
        c2=np.minimum(co,1.5);
        c2=cv2.ximgproc.guidedFilter(im,c2,7,60.) if hasattr(cv2,'ximgproc') else cv2.blur(c2,(5,5))
        c2=np.where(near,c2,1e9);t=c2<best;best[t]=c2[t];val[t]=pl[t];who[t]=l
    val=val.astype('f');np.savez_compressed(f'zp/{n}_d.npz',iz=val,who=who,ma=ma)
    cv2.imwrite(f'zp/{n}_d.jpg',np.hstack([cv2.applyColorMap(np.uint8(np.clip((st(x)+4.3)/3.6,0,1)*255),cv2.COLORMAP_TURBO) for x in(val,ma)]+[im]))
    print(n,'fit',np.median(np.abs(rt[inn])).round(3),flush=True)
for n in sys.argv[1:]:run(n)
