import os,cv2,numpy as np,glob,subprocess
F=[];cut=[]
for d in(1,2,3,4):
    P=sorted(glob.glob(f's{d}/*.png')); P=P if d==1 else P[1:]
    cut.append(len(F)); F+=[cv2.imread(next((q for q in(f'fy/s{d}_{p[-7:-4]}.png',f'fx/s{d}_{p[-7:-4]}.png') if os.path.exists(q)),p)) for p in P]
n=len(F);print('frames',n,'cuts',cut)
S=[cv2.resize(f,(107,60)).astype('f')/255 for f in F]
# light level and orange tint of the pale (low-colour) areas, smoothed over time
L=np.array([np.percentile(s.mean(2),60) for s in S]); W=[]
for s in S:
    m=(s.max(2)-s.min(2)<.28*s.max(2)+.02)&(s.mean(2)>.2)&(s.mean(2)<.93); W.append(s[m].mean(0)/s[m].mean() if m.sum()>300 else np.ones(3))
W=np.array(W)
def sm(a,r=14):
    k=np.exp(-.5*(np.arange(-3*r,3*r+1)/r)**2);k/=k.sum();return np.convolve(np.pad(a,3*r,mode='edge'),k,'valid')
L=sm(L);W=np.stack([sm(W[:,c]) for c in range(3)],1); inside=np.clip((np.arange(n)-100)/24,0,1)
g=np.clip(np.log(.66)/np.log(np.clip(L,.05,.95)),.62,1); g=1-(1-g)*inside*.85
o=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 854x480 -r 24 -i - -c:v libx264 -crf 15 -pix_fmt yuv420p -movflags +faststart walk-real-rough-3.mp4'.split(),stdin=subprocess.PIPE)
for i,f in enumerate(F):
    x=f.astype('f')/255; x=x/(1+(W[i]-1)*.55*inside[i]); y=np.clip(x,0,1)**g[i]; o.stdin.write((np.clip(y,0,1)*255+.5).astype('u1').tobytes())
o.stdin.close();o.wait();print('gamma',g[::60].round(2))
