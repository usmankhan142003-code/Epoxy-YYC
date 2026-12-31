# Joins the 1080p clips (with the fixed frames), applies the same light/orange balance as join.py, writes graded frames to jh/.
import cv2,numpy as np,os,sys
from multiprocessing import Pool
cv2.setNumThreads(1)
def pick(d,i):
    for q in(f'fh/h{d}_{i:03d}.png' if d<3 else f'h3t/{i:03d}.png' if d==3 else '',f'h{d}/{i:03d}.png'):
        if q and os.path.exists(q): return q
P=[pick(1,i) for i in range(1,98)]+[pick(2,i) for i in range(2,266)]+[f'h3t/b{j}.png' for j in range(1,8)]+[pick(3,i) for i in range(2,290)]+[pick(4,i) for i in range(2,218)]
def small(p): return cv2.resize(cv2.imread(p),(107,60),interpolation=cv2.INTER_AREA).astype('f')/255
def sm(a,r=14):
    k=np.exp(-.5*(np.arange(-3*r,3*r+1)/r)**2);k/=k.sum();return np.convolve(np.pad(a,3*r,mode='edge'),k,'valid')
def out(a):
    i,p,w,g=a; x=cv2.imread(p).astype('f')/255; y=np.clip(x/w,0,1)**g; cv2.imwrite(f'jh/{i:04d}.jpg',(np.clip(y,0,1)*255+.5).astype('u1'),[1,97])
if __name__=='__main__':
    n=len(P); os.makedirs('jh',exist_ok=True)
    with Pool(4) as pool:
        S=pool.map(small,P,8); L=np.array([np.percentile(s.mean(2),60) for s in S]); W=[]
        for s in S:
            m=(s.max(2)-s.min(2)<.28*s.max(2)+.02)&(s.mean(2)>.2)&(s.mean(2)<.93); W.append(s[m].mean(0)/s[m].mean() if m.sum()>300 else np.ones(3))
        W=np.array(W); L=sm(L); W=np.stack([sm(W[:,c]) for c in range(3)],1); ins=np.clip((np.arange(n)-100)/24,0,1)
        g=np.clip(np.log(.66)/np.log(np.clip(L,.05,.95)),.62,1); g=1-(1-g)*ins*.85
        pool.map(out,[(i,P[i],(1+(W[i]-1)*.55*ins[i]).astype('f'),float(g[i])) for i in range(n)],4)
    print('frames',n,'bridge at',P.index('h3t/b1.png'),'gamma',g[::80].round(2))
