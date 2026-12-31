# Swaps the dark brick panel behind the sidelight for the real light-oak entry closet (taken from clip 3).
from doorfix import *
from scipy.interpolate import PchipInterpolator as PI
def texture():
    im=cv2.imread('cmp/432.png'); c=lambda x,y:(330+x/3,y/3)
    q=np.float32([c(172,295),c(441,209),c(441,1132),c(172,1072)]); DW,DH=255,500
    h=cv2.warpPerspective(im,cv2.getPerspectiveTransform(q,np.float32([(0,0),(DW,0),(DW,DH),(0,DH)])),(DW,DH),flags=cv2.INTER_CUBIC)
    h[355:DH,0:26]=h[355-150:DH-150,0:26][:145]                       # remove the handle that overlaps the seam
    h=np.vstack([h,h[::-1][:350]]); t=np.hstack([h[:,::-1],h]).astype('f')
    t=cv2.GaussianBlur(t,(0,0),1); t[:,253:257]*=.62; t[:,:3]*=.75
    for x in(236,264): t[330:530,x+7:x+12]*=.86; t[330:530,x:x+8]=(188,194,198); t[330:530,x:x+2]=(150,156,160)
    return t
KL={-13:290,-8:286,-2:275,2:265,6:245,10:227,14:198,16:173,18:149,20:134,22:97,24:70,26:23,28:-40,33:-200}
KR={-13:302,-8:298,-2:290,2:278,6:266,10:246,12:239,14:222,16:212,18:195,20:183,22:166,24:151,26:127,28:104,30:63,32:24,33:4}
L=PI(list(KL),list(KL.values()));R=PI(list(KR),list(KR.values()))
def comp(f):
    d,k,t=f; n=k if d=='s2' else k-97+1; p=f'fx/{d}_{k:03d}.png'; im=(cv2.imread(p) if os.path.exists(p) else rd(f)).astype('f')
    q=np.float32([pj(t,p) for p in((41.6,2.3,8.5),(36.6,2.3,8.5),(36.6,2.3,0),(41.6,2.3,0))])
    r=float(R(min(n,26)))+(0 if n<=26 else q[1,0]-pj(240+25/24*60,(36.6,2.3,8.5))[0]); q[:,0]+=r-q[1,0]
    Tx=cv2.warpPerspective(TT,cv2.getPerspectiveTransform(np.float32([(0,0),(510,0),(510,850),(0,850)]),q),(W,H),flags=cv2.INTER_AREA,borderValue=(-1,-1,-1))
    in_=cv2.warpPerspective(np.ones((850,510),'f'),cv2.getPerspectiveTransform(np.float32([(0,0),(510,0),(510,850),(0,850)]),q),(W,H))
    yy=np.arange(H)[:,None];xx=np.arange(W)[None]; tilt=-.011*(yy-235)
    l=L(n)+tilt; rr=R(n)+tilt; top=pj(t,(41.7,4.4,8))[1]-4
    m=np.clip(xx-l+.5,0,1)*np.clip(rr-xx+.5,0,1)*np.clip(yy-top,0,1)
    x0=int(R(min(n,26)))+3; wall=np.median(im[max(int(q[1,1])-4,int(top)+4):int(q[1,1])+30,x0:x0+5].reshape(-1,3),0) if n<=26 else comp.w
    comp.w=wall
    above=np.clip(q[1,1]+(xx-q[1,0])*(q[0,1]-q[1,1])/(q[0,0]-q[1,0])-yy+.5,0,1); in_=in_*(1-above) if n<30 else in_
    new=np.maximum(cv2.warpPerspective(cv2.copyMakeBorder(TT,40,0,0,0,cv2.BORDER_REPLICATE),cv2.getPerspectiveTransform(np.float32([(0,40),(510,40),(510,890),(0,890)]),q),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),0)*.86*in_[...,None]+wall*((1-in_)*above)[...,None]+im*((1-in_)*(1-above))[...,None]
    a=m*np.clip((n+13)/9,0,1); new=new*.93+im*.07
    return im*(1-a[...,None])+new*a[...,None]
TT=texture()
if __name__=='__main__':
    cv2.imwrite('tx0.png',TT); os.makedirs('fy',exist_ok=True)
    for f in [('s1',k,(k-1)/24*60) for k in range(85,98)]+[('s2',k,240+(k-1)/24*60) for k in range(2,33)]: cv2.imwrite(f'fy/{f[0]}_{f[1]:03d}.png',np.clip(comp(f),0,255).astype('u1'))
    for k,e in((33,29),(34,18),(35,5)):   # leftover brick on the frame edge -> black frame
        im=rd(('s2',k)).astype('f'); xx=np.arange(W)[None]; a=np.clip(e+-.011*(np.arange(H)[:,None]-235)-xx+.5,0,1)[...,None]
        cv2.imwrite(f'fy/s2_{k:03d}.png',np.clip(im*(1-a)+a*(15,16,18),0,255).astype('u1'))
