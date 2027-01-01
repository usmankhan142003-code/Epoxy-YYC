import cv2,numpy as np,sys,json
from scipy import ndimage as nd
P={'M':'Mv','U':'Uv','T':'Tv','S':'Sv','F':'foyer2','N':'N2'}
def run(n):
    a=np.load(f'zp/{n}_d.npz');z=np.load(f'zp/{n}.npz') if n!='snow' else dict(cam=np.array([[0,0,1,0],[1,0,0,0],[0,1,0,5.2]],'f'),f=.62);iz,who,ma=a['iz'].copy(),a['who'],a['ma'];H,W=iz.shape
    # things on top of the model that the model does not have (tap, bowls)
    ex=(who!=-2)&(ma/np.maximum(iz,1e-3)>1.13);l,k=nd.label(nd.binary_opening(ex,iterations=1));sz=nd.sum(ex,l,range(1,k+1)) if k else [];
    keep=np.isin(l,[i+1 for i,s in enumerate(sz) if s>120]);keep=nd.binary_dilation(keep,iterations=2)&(ma>iz*1.05);iz[keep]=ma[keep]
    o=(who==-2) if n!='snow' else np.zeros((H,W),bool)
    if n!='snow' and o.any():
        ring=nd.binary_dilation(o,iterations=12)&~nd.binary_dilation(o,iterations=5);iz[o]=np.median(iz[ring])
    iz=cv2.medianBlur(iz.astype('f'),5);iz=nd.maximum_filter(iz,7).astype('f')
    img=cv2.imread(f'gen/{P.get(n,n)}.png');s=1360
    # what sits behind each near edge
    lz=np.log(iz);far=nd.minimum_filter(lz,9);edge=(lz-far)>.07
    d=cv2.distanceTransform((~edge).astype('u1'),2,5);near=np.zeros((H,W),bool)
    lo=nd.minimum_filter(lz,5);B=150
    band=(d<B)
    # near side = clearly nearer than the far side found at the closest edge pixel
    _,ix=nd.distance_transform_edt(~edge,return_indices=True);fe=far[ix[0],ix[1]];near=band&((lz-fe)>.05)
    small=cv2.resize(img,(W,H),interpolation=3);m=nd.binary_dilation(near,iterations=2).astype('u1')*255
    # where to borrow the picture from for what is hidden behind things (so it follows the chosen finish)
    Y,X=np.mgrid[:H,:W];M_=m>0;_,jx=nd.distance_transform_edt(M_,return_indices=True);dy,dx=jx[0]-Y,jx[1]-X;dn=np.hypot(dy,dx)+1e-6;out=o[jx[0],jx[1]];oy=np.zeros((H,W));ox=np.zeros((H,W));done=~M_
    for k_ in((1.,.35,.15,0) if n=='snow' else (.8,.35,.15,0)):
        kk=np.where(out|(n=='snow'),k_,min(k_,.35));sy=np.clip(jx[0]+(5/dn+kk)*dy,0,H-1);sx=np.clip(jx[1]+(5/dn+kk)*dx,0,W-1);iy,ix_=sy.astype(int),sx.astype(int)
        ok=~done&~M_[iy,ix_]&(np.abs(lz[iy,ix_]-lz[jx[0],jx[1]])<.12)&(o[iy,ix_]==out);oy[ok]=(sy-Y)[ok];ox[ok]=(sx-X)[ok];done|=ok
    oy[~done]=dy[~done];ox[~done]=dx[~done]
    ex=np.clip(np.round((ox[::2,::2]+512)*4),0,4095).astype('u2')[:382,:680];ey=np.clip(np.round((oy[::2,::2]+512)*4),0,4095).astype('u2')[:382,:680]
    from PIL import Image;Image.fromarray(np.dstack([ex>>4,((ex&15)<<4)|(ey>>8),ey&255]).astype('u1')).save(f'w3/{n}-o.webp',lossless=True,exact=True)
    bz=np.where(m>0,0,iz).astype('f');w=(m==0).astype('f');q=bz.copy();ww=w.copy();acc=np.zeros_like(iz);aw=np.zeros_like(iz)+1e-9
    fz=np.exp(fe);bz=np.where(m>0,cv2.GaussianBlur(np.where(near,fz,iz).astype('f'),(0,0),2),iz)
    def enc(x):
        e=np.clip(x/.8*65535,1,65535).astype('u2');e=cv2.resize(e,(1020,574),interpolation=0);o=np.zeros((574,1020,3),'u1');o[...,2]=e>>8;o[...,1]=e&248;return o
    cv2.imwrite(f'w3/{n}-z.png',np.vstack([enc(iz),enc(bz)]));from PIL import Image;Image.open(f'w3/{n}-z.png').save(f'w3/{n}-z.webp',lossless=True,method=4,exact=True)
    cv2.imwrite(f'w3/{n}.webp',cv2.resize(img,(2560,1440),interpolation=3),[cv2.IMWRITE_WEBP_QUALITY,88])
    return n,dict(m=[float(x) for x in z['cam'][:3].flatten()],f=float(z['f']))
J=dict(run(n) for n in sys.argv[1:]);json.dump(J,open(f'w3/cam-{sys.argv[1]}.json','w'))
