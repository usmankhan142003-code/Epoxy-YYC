# Precise tracks: the wall/door frame (outside plane) and the staircase (behind), as similarity moves from h2/014.
import cv2,numpy as np
S=cv2.SIFT_create(12000,contrastThreshold=.008); ref=cv2.imread('h2/014.png')
def ft(im,rects):
    M=np.zeros((1080,1920),'u1')
    for x0,y0,x1,y1 in rects: M[int(max(0,y0)):int(max(0,y1)),int(max(0,x0)):int(max(0,x1))]=255
    return S.detectAndCompute(im,M)
def fit(a,b,thr=1.5):
    m=[p for p,q in cv2.BFMatcher().knnMatch(a[1],b[1],k=2) if p.distance<.75*q.distance]
    if len(m)<8: return None,0,0
    P=np.float32([a[0][p.queryIdx].pt for p in m]);Q=np.float32([b[0][p.trainIdx].pt for p in m]); M,q=cv2.estimateAffinePartial2D(P,Q,ransacReprojThreshold=thr,maxIters=5000)
    if M is None: return None,0,0
    r=np.linalg.norm(P@M[:,:2].T+M[:,2]-Q,axis=1); return M,int(q.sum()),float(np.median(r[q.ravel()>0]))
# reference: opening position in h2/014 (HD px)
import doorfix as D
D.rd=lambda f:cv2.imread(f'h{f[0]}/{f[1]:03d}.png')
print('ref R,T',[round(float(v)*2.249,1) for v in D.measure(('s2',14,0))[:2]])
