# AI clips -> even 60 fps, using the measured timestamps in times.py. Around the front door the two neighbours are zoom-aligned first, so thin railing bars can't be mismatched.
exec(open('ri.py').read().replace(',[8,4,2,1])',',[16,8,4,2])')); import os,glob
sys.path.insert(0,'cp'); from times import T as TT
torch.set_num_threads(1); cv2.setNumThreads(1); kproc_,nproc_=int(sys.argv[1]),int(sys.argv[2]); FILES=sorted(glob.glob('cp/jh/*.jpg')); os.makedirs('cp/r60v',exist_ok=True)
TS=TT*2; NOUT=int(TS[-1])+1
def sim(a,b):
    AIM,BIM=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in(a,b)]; p=cv2.goodFeaturesToTrack(AIM,900,.004,10); q,s,_=cv2.calcOpticalFlowPyrLK(AIM,BIM,p,None,winSize=(41,41),maxLevel=5); g=s.ravel()>0
    MSIM,_=cv2.estimateAffinePartial2D(p[g],q[g],ransacReprojThreshold=3,maxIters=4000); return MSIM
def part(MSIM,t): # the move from a to time t: zoom about its fixed point, geometric in t
    s=np.hypot(MSIM[0,0],MSIM[1,0]); 
    if abs(s-1)<2e-3: SCL=1+(s-1)*t; tr=MSIM[:,2]*t
    else: c=np.linalg.solve(np.eye(2)-MSIM[:,:2],MSIM[:,2]); SCL=s**t; tr=c*(1-SCL)
    return np.float32([[SCL,0,tr[0]],[0,SCL,tr[1]]])
inv=cv2.invertAffineTransform; CACHE={}
def inb(i,t):
    a,b=cv2.imread(FILES[i]),cv2.imread(FILES[i+1])
    if not 60<=i<150: return mid(a,b,t)
    if i not in CACHE: CACHE.clear(); CACHE[i]=sim(a,b)
    MSIM=CACHE[i]; PMAT=part(MSIM,t); full=lambda m:np.vstack([m,[0,0,1]]).astype('f8'); QMAT=(full(PMAT)@np.linalg.inv(full(MSIM)))[:2]
    w=lambda im,m,f=cv2.INTER_CUBIC:cv2.warpAffine(im,m,(1920,1080),flags=f,borderMode=cv2.BORDER_REPLICATE)
    AIM=w(a,PMAT); BIM=w(b,QMAT); ma=cv2.erode(cv2.warpAffine(np.ones((1080,1920),'f'),PMAT,(1920,1080)),np.ones((5,5))); mb=cv2.erode(cv2.warpAffine(np.ones((1080,1920),'f'),QMAT,(1920,1080)),np.ones((5,5)))
    ma,mb=[cv2.GaussianBlur(cv2.erode(m,np.ones((25,25))),(0,0),6)[...,None] for m in(ma,mb)]
    A2=AIM*ma+BIM*(1-ma); B2=BIM*mb+AIM*(1-mb); return mid(A2.clip(0,255).astype('u1'),B2.clip(0,255).astype('u1'),t)
lo,hi=int(TS[60]),int(TS[150]); ORDER=list(range(NOUT)); ORDER=ORDER[lo:hi]+ORDER[:lo]+ORDER[hi:]
for t in ORDER[kproc_::nproc_]:
    p=f'cp/r60v/{t:04d}.jpg'
    if os.path.exists(p): continue
    i=min(int(np.searchsorted(TS,t+1e-6,'right'))-1,len(FILES)-2); f=(t-TS[i])/(TS[i+1]-TS[i])
    o=cv2.imread(FILES[i]) if f<.02 else cv2.imread(FILES[i+1]) if f>.98 else inb(i,f)
    cv2.imwrite(p+'.tmp.jpg',o,[1,97]); os.replace(p+'.tmp.jpg',p)
