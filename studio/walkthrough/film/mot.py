# measured movement between neighbouring AI frames -> true, even timestamps
import cv2,numpy as np
from multiprocessing import Pool
N=872
def m(i):
    cv2.setNumThreads(1); a,b=[cv2.resize(cv2.imread(f'jh/{j:04d}.jpg',0),(960,540),interpolation=3) for j in(i,i+1)]
    p=cv2.goodFeaturesToTrack(a,500,.004,10)
    if p is None or len(p)<12: return np.nan,0
    q,s,_=cv2.calcOpticalFlowPyrLK(a,b,p,None,winSize=(25,25),maxLevel=5); r,s2,_=cv2.calcOpticalFlowPyrLK(b,a,q,None,winSize=(25,25),maxLevel=5)
    k=(s.ravel()>0)&(s2.ravel()>0)&(np.linalg.norm((r-p)[:,0],axis=1)<1); 
    return (np.nan,0) if k.sum()<10 else (float(np.median(np.linalg.norm((q-p)[k,0],axis=1))),int(k.sum()))
if __name__=='__main__':
    with Pool(4) as pool: R=pool.map(m,range(N-1),8)
    d=np.array([r[0] for r in R]); np.save('mot.npy',d); print('missing',int(np.isnan(d).sum()))
    for a,b in((40,97),(97,150),(200,240),(330,372),(400,440),(480,520),(560,600),(690,740),(800,840)): print(a,np.round(d[a:b],1).tolist())
