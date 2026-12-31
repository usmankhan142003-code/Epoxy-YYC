# New clip 3: paint out the two pictures the AI added and keep the original garden view in the first second.
import cv2,numpy as np,os
from scipy.interpolate import PchipInterpolator as PI
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
W,H=854,480; rd=lambda d,i:cv2.imread(f'{d}/{i:03d}.png').astype('f')
def fill(im,x0,x1,y0,y1,s=4):
    x0,x1,y0,y1=[int(round(v)) for v in(max(x0,0),min(x1,W),max(y0,0),min(y1,H))]
    if x1-x0<3 or y1-y0<3: return im
    sm=cv2.resize(cv2.medianBlur(im.astype('u1'),5),(W//s+1,H//s),interpolation=cv2.INTER_AREA).astype('f'); h,w=sm.shape[:2]
    a,b,c,d=x0//s,min(w-1,x1//s),y0//s,min(h-1,y1//s); m=np.zeros((h,w),bool); m[c:d+1,a:b+1]=1
    idx=-np.ones((h,w),int); idx[m]=np.arange(m.sum()); n=m.sum(); R,C,V=[],[],[]; B=np.zeros((n,3)); D=np.zeros(n)
    for yy,xx in zip(*np.where(m)):
        i=idx[yy,xx]
        for q,p in((yy-1,xx),(yy+1,xx),(yy,xx-1),(yy,xx+1)):
            if 0<=q<h and 0<=p<w:
                D[i]+=1
                if m[q,p]: R.append(i);C.append(idx[q,p]);V.append(-1.)
                else: B[i]+=sm[q,p]
    A=coo_matrix((V+list(D),(R+list(range(n)),C+list(range(n)))),(n,n)).tocsc(); sm[m]=splu(A).solve(B)
    big=cv2.resize(sm,(W,H),interpolation=cv2.INTER_CUBIC); f=np.zeros((H,W),'f'); f[y0:y1,x0:x1]=1
    p=cv2.copyMakeBorder(f,20,20,20,20,cv2.BORDER_REPLICATE); p=cv2.GaussianBlur(cv2.erode(p,np.ones((7,7))),(0,0),2)[20:-20,20:-20,None]
    return im*(1-p)+big*p
def keys(K): 
    k=sorted(K); return [PI(k,[K[i][j] for i in k],extrapolate=True) for j in range(4)]
LA=keys({147:(875,905,0,125),148:(850,900,0,146),150:(792,900,0,212),155:(655,860,-20,304),160:(568,747,-20,336),165:(488,652,-20,364),170:(384,548,-20,404),175:(278,457,-20,460),180:(120,392,-20,520),185:(-60,318,-20,520),188:(-60,252,-20,520),191:(-60,142,-20,520),194:(-60,30,-20,520)})
BD=keys({276:(-80,-25,-20,245),280:(-50,126,-20,242),284:(172,280,-20,230),287:(296,382,-20,224),289:(354,434,-20,226)})
os.makedirs('s3c',exist_ok=True); sift=cv2.SIFT_create(3000)
def align(src,dst):
    k1,d1=sift.detectAndCompute(src.astype('u1'),None);k2,d2=sift.detectAndCompute(dst.astype('u1'),None); m=[a for a,b in cv2.BFMatcher().knnMatch(d1,d2,k=2) if a.distance<.75*b.distance]
    Hm,q=cv2.estimateAffine2D(np.float32([k1[a.queryIdx].pt for a in m]),np.float32([k2[a.trainIdx].pt for a in m]),ransacReprojThreshold=4); print('align',len(m),int(q.sum()),Hm.round(2).tolist()); return Hm
if __name__=='__main__':
    for i in (range(1,290) if len(__import__('sys').argv)<2 else range(20,28)):
        im=rd('s3b',i); P=16
        if 147<=i<=193: b=[float(f(i)) for f in LA]; im=fill(im,b[0]-P,b[1]+P,b[2]-P,b[3]+P)
        if 277<=i: b=[float(f(i)) for f in BD]; im=fill(im,b[0]-P,b[1]+P,b[2]-P,b[3]+P)
        if i<=21: im=rd('s3',min(23,round(2+(i-2)*21/19)) if i>1 else 1)
        if 22<=i<=26:
            gr=lambda f:cv2.GaussianBlur(np.abs(cv2.Sobel(cv2.cvtColor(f.astype('u1'),cv2.COLOR_BGR2GRAY),cv2.CV_32F,1,0))+np.abs(cv2.Sobel(cv2.cvtColor(f.astype('u1'),cv2.COLOR_BGR2GRAY),cv2.CV_32F,0,1)),(0,0),2)
            gn=gr(im); best=None
            for j in(i+1,i+2,i+3):
                o_=rd('s3',j); go=cv2.copyMakeBorder(gr(o_),16,16,120,120,cv2.BORDER_CONSTANT); T_=gn[:,330:].copy(); r=cv2.matchTemplate(go,T_[20:460],cv2.TM_CCOEFF_NORMED); _,v,_,p=cv2.minMaxLoc(r)
                if best is None or v>best[0]: best=(v,j,330-(p[0]-120),20-(p[1]-16),o_)
            print(i,[round(float(b),2) for b in best[:4]]); old=best[4]; M=np.float32([[1,0,best[2]],[0,1,best[3]]])
            if M is not None:
                w=cv2.warpAffine(old,M,(W,H),borderMode=cv2.BORDER_REPLICATE); sx={22:560,23:620,24:680,25:735,26:790}[i]
                a=np.clip((np.arange(W)-sx)/40+.5,0,1)[None,:,None]; st=im[60:400,sx-12:sx+12].mean((0,1))/w[60:400,sx-12:sx+12].mean((0,1)); im=im*(1-a)+np.clip(w*st,0,255)*a
        cv2.imwrite(f's3c/{i:03d}.png',np.clip(im,0,255).astype('u1'))
