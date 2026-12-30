# Evens out a clip's speed and fills in extra frames so scrolling is smooth. smooth.py scene clip quality [last source frame]
import sys,os,glob
from ri import *
torch.set_num_threads(1);cv2.setNumThreads(1)
n,cl,q,L,lim,sh,ns=sys.argv[1:8];L=float(L);lim=int(lim);sh=int(sh);ns=int(ns);O='/home/user/Epoxy-YYC/studio/elegance/img/film/';I=O[:-5]
W,H=1440,810;c=cv2.VideoCapture(f'gen/{cl}.mp4');F=[]
while len(F)<lim:
    ok,f=c.read()
    if not ok:break
    if n=='t':h,w=f.shape[:2];f=f[int(h*.08):int(h*.08)+int(h*.89),:int(w*.89)]
    F.append(cv2.resize(f,(W,H),interpolation=cv2.INTER_AREA if f.shape[1]>=W else cv2.INTER_CUBIC))
g=[cv2.cvtColor(cv2.resize(f,(480,270),interpolation=cv2.INTER_AREA),6) for f in F];d=[0]
for a,b in zip(g,g[1:]):fl=cv2.calcOpticalFlowFarneback(a,b,None,.5,3,21,3,5,1.1,0);d.append(float(np.percentile(np.hypot(fl[...,0],fl[...,1]),90))*3)
cum=np.cumsum(np.array(d)+np.r_[0,np.full(len(d)-1,.15)]);tot=cum[-1];K=int(max(tot/8,L*50,30))
pos=np.interp(np.linspace(0,tot,K),cum,np.arange(len(F)))
base=lambda b:cv2.resize(cv2.imread(I+b+'_base.webp'),(W,H),interpolation=cv2.INTER_AREA)
# colour: same small correction for every clip, measured where the film meets the photo
cc=cv2.VideoCapture('gen/cL.mp4');_,a=cc.read();a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA).reshape(-1,3)[::50].astype('f');b=base('k').reshape(-1,3)[::50].astype('f');fit=[np.polyfit(a[:,i],b[:,i],1) for i in range(3)]
lut=[np.clip(np.arange(256)*p[0]+p[1],0,255).round().astype('u1') for p in fit]
M=None
if n in'fl':
    G=lambda x:cv2.GaussianBlur(cv2.cvtColor(cv2.resize(x,(960,540)),6),(0,0),1).astype('f');M=np.eye(2,3,dtype='f')
    _,M=cv2.findTransformECC(G(base('k' if n=='f' else 'l')),G(F[-1]),M,cv2.MOTION_AFFINE,(3,200,1e-6),None,5);M[:,2]*=1.5
for k,p in enumerate(pos):
    if k*ns//K!=sh:continue
    i=int(p);t=p-i;x=F[i] if t<.04 or i+1>=len(F) else F[i+1] if t>.96 else mid(F[i],F[i+1],float(t))
    if M is not None:
        s=np.clip((k/(K-1)-.55)/.45,0,1);s=s*s*(3-2*s)
        if s:x=cv2.warpAffine(x,np.eye(2,3)*(1-s)+M*s,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    x=cv2.merge([cv2.LUT(x[...,j],lut[j]) for j in range(3)]);cv2.imwrite(f'{O}{n}{k:03d}.webp',x,[cv2.IMWRITE_WEBP_QUALITY,int(q)])
print(n,'src',len(F),'->',K,'travel',round(float(tot)),'MB',round(sum(os.path.getsize(f) for f in glob.glob(O+n+'[0-9]*.webp'))/1e6,1),'fit',np.round(fit[1],3),flush=True)
