# 1080p: paint out the two added pictures in clip 3
import sys,re,cv2,numpy as np
s=open('tidy3.py').read(); s=s[:s.index("os.makedirs('s3c'")].replace("W,H=854,480","W,H=1920,1080").replace("s=4):","s=8):").replace("BORDER_REPLICATE); p=cv2.GaussianBlur(cv2.erode(p,np.ones((7,7))),(0,0),2)[20:-20","BORDER_REPLICATE); p=cv2.GaussianBlur(cv2.erode(p,np.ones((13,13))),(0,0),4)[20:-20")
exec(s); K=2.25; P=int(16*K); k,n=int(sys.argv[1]),int(sys.argv[2]); g=np.random.default_rng(1)
for i in ([*range(147,194)]+[*range(277,290)])[k::n]:
    im=cv2.imread(f'h3/{i:03d}.png').astype('f'); o=im.copy(); b=[float(f(i))*K for f in(LA if i<200 else BD)]
    im=fill(im,b[0]-P,b[1]+P,b[2]-P,b[3]+P); m=np.abs(im-o).max(2)>0; im[m]+=cv2.GaussianBlur(g.normal(0,1,(H,W)).astype('f'),(0,0),.7)[m][:,None]*1.6
    cv2.imwrite(f'h3t/{i:03d}.png',np.clip(im,0,255).astype('u1'))
