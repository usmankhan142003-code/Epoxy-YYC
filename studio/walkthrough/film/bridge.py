# 1080p: clip 3 starts a little ahead of where clip 2 ends; build the missing frames of the turn and keep clip 2's garden outside.
import cv2,numpy as np
from scipy.linalg import fractional_matrix_power as fp
A=cv2.imread('h2/265.png'); W,H=1920,1080; sf=cv2.SIFT_create(8000,contrastThreshold=.01)
from scipy.optimize import least_squares
K=np.array([[1321.,0,960],[0,1321,540],[0,0,1]]); KI=np.linalg.inv(K)
def RH(v): return K@cv2.Rodrigues(np.array(v,float))[0]@KI
def hom(a,b,x0,x1):
    ka,da=sf.detectAndCompute(a,None); M=np.zeros((H,W),'u1'); M[:,x0:x1]=255; kb,db=sf.detectAndCompute(b,M)
    m=[p for p,q in cv2.BFMatcher().knnMatch(da,db,k=2) if p.distance<.8*q.distance]
    P=np.float32([ka[p.queryIdx].pt for p in m]);Q=np.float32([kb[p.trainIdx].pt for p in m]); k=(Q[:,0]-P[:,0]>200); P,Q=P[k],Q[k]
    best=None
    for g in np.linspace(.15,.6,10):
        r=least_squares(lambda v:(cv2.perspectiveTransform(P[None],RH(v))[0]-Q).ravel(),[0,g,0],loss='cauchy',f_scale=4)
        if best is None or r.cost<best.cost: best=r
    e=np.linalg.norm(cv2.perspectiveTransform(P[None],RH(best.x))[0]-Q,axis=1); print('matches',len(P),'within 8px',int((e<8).sum()),'rot deg',np.degrees(best.x).round(2)); return RH(best.x)
hs={i:hom(A,cv2.imread(f'h3/{i:03d}.png'),500,W) for i in(2,3,4)}
door=np.array([[1135.,430]])
px=lambda h:cv2.perspectiveTransform(door[None],h)[0,0]
for i in hs: print(i,'door edge at',px(hs[i]).round())
B=cv2.imread('h3/002.png').astype('f'); Af=A.astype('f'); h=hs[2]; tot=px(h)[0]-1135
st=np.linspace(48,100,60); n=next(n for n in range(3,14) if np.linspace(48,100,n).sum()>=tot); c=np.cumsum(np.linspace(48,100,n))/np.linspace(48,100,n).sum()
gain=None
wA=cv2.warpPerspective(Af,h,(W,H)); mA=cv2.warpPerspective(np.ones((H,W),'f'),h,(W,H))
def ease(x,a,b): return np.clip((x-a)/(b-a),0,1)
for j,t in enumerate(c[:-1],1):
    Ha=np.real(fp(h,t)); Hb=np.real(fp(h,t-1))
    a=cv2.warpPerspective(Af,Ha,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); b=cv2.warpPerspective(B,Hb,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    d=px(Ha)[0]; X=np.arange(W)[None]; left=cv2.perspectiveTransform(np.float32([[[0,540]]]),Ha)[0,0,0]
    w=ease(X,left+30,left+330)[...,None]; w=w*w*(3-2*w)
    # clip 2's light on the left edge fades towards clip 3's through the blend
    f=a*w+b*(1-w); kb=int(8+t*14); f=cv2.blur(f,(kb,1))*.7+f*.3
    cv2.imwrite(f'h3t/b{j}.png',np.clip(f,0,255).astype('u1')); print('bridge',j,'door',round(float(d)),'A from',round(float(left)))
def edge(img,y,x0,x1):
    g=cv2.GaussianBlur(cv2.cvtColor(img.astype('u1'),6).astype('f'),(0,0),2)[y-6:y+7].mean(0); d=np.gradient(g)[x0:x1]; return x0+int(np.argmin(d))
ea=[(edge(A,y,1050,1250),y) for y in(300,500,700)]; print('edge clip2',ea)
for i in hs:
    f=cv2.imread(f'h3/{i:03d}.png').astype('f'); a=cv2.warpPerspective(Af,hs[i],(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); y=np.arange(H)
    X=np.arange(W)[None]; p=cv2.perspectiveTransform(np.float32([ea]),hs[i])[0]; q=np.array([(edge(f,int(yy),max(0,int(xx)-110),min(W,int(xx)+110)),yy) for xx,yy in p]); print(i,'predicted',p.round().tolist(),'real',q.round().tolist())
    c1=np.polyfit(p[:,1],p[:,0],1); c2=np.polyfit(q[:,1],q[:,0],1); sh=np.polyval(c2,y)-np.polyval(c1,y); mx=(X-sh[:,None]).astype('f'); my=np.repeat(y[:,None],W,1).astype('f'); a=cv2.remap(a,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    e=np.polyval(c2,y); w=(np.clip((X-(e[:,None]+2))/8,0,1)*np.clip((y-172)/8,0,1)[:,None])[...,None]; f=f*(1-w)+cv2.blur(a,(17,1))*w
    cv2.imwrite(f'h3t/{i:03d}.png',np.clip(f,0,255).astype('u1'))
