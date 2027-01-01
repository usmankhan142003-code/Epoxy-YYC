# 1080p version of doorfix2: measures on 854x480 copies (hs1, hs2), composites on the 1920x1080 frames (h1, h2).
import doorfix as D0; from doorfix import *
rd=lambda f:cv2.imread(f'h{f[0]}/{f[1]:03d}.png'); D0.rd=rd
hd=lambda f:cv2.imread(f'h{f[0][1]}/{f[1]:03d}.png').astype('f')
WH,HH=1920,1080; kx,ky=WH/W,HH/H; X=((np.arange(WH)+.5)/kx-.5)[None]; Y=(np.arange(HH)+.5)/ky-.5
DD=np.array([[kx,0,(kx-1)/2],[0,ky,(ky-1)/2],[0,0,1]]); DI=np.linalg.inv(DD)
src=hd(SRC); Q=(34,6,4); HT=(42.4,8.05,8); HL=(42.4,4.6,8)
def sm(a,r=1.6):
    k=np.exp(-.5*(np.arange(-5,6)/r)**2);k/=k.sum();a=np.array(a,float);n=5
    p=np.concatenate([2*a[0]-a[n:0:-1],a,2*a[-1]-a[-2:-n-2:-1]]);return np.convolve(p,k,'valid')
F=[f for f in A if f[0]=='s2' or f[1]>=86]+[SRC]; M_=[measure(f) for f in F]
Rr=sm([m[0] for m in M_]);T=sm([m[1] for m in M_]); d=[fit(m[2])[0] for m in M_]; m=[fit(m[3])[0] for m in M_]
wd=sm([Rr[i]-np.polyval(m[i],T[i]+60) for i in range(len(F))]); S=[]
for i,f in enumerate(F):
    t=f[2]; ph,pl,pq=pj(t,HT),pj(t,HL),pj(t,Q); a=wd[i]/abs(ph[0]-pl[0]); x,y,z,yw,pt=cam(t); dep=(np.array(Q)-[x,y,z])@[math.cos(yw)*math.cos(pt),math.sin(yw)*math.cos(pt),math.sin(pt)]
    S.append((np.array([Rr[i],T[i]])+(pq-ph)*a,a*foc/dep))
ps,ss=S[-1]; os.makedirs('fh',exist_ok=True)
for i,f in enumerate(F[:-1]):
    p,s=S[i]; r=s/ss; Mx=np.array([[r,0,p[0]-r*ps[0]],[0,r,p[1]-r*ps[1]],[0,0,1]]); MH=(DD@Mx@DI)[:2].astype('f')
    L=cv2.warpAffine(cv2.GaussianBlur(src,(0,0),max(.01,.45*(1/r-1))) if r<.95 else src,MH,(WH,HH),flags=cv2.INTER_CUBIC,borderValue=(-1,-1,-1)); cov=cv2.warpAffine(np.ones((HH,WH),'f'),MH,(WH,HH))
    im=hd(f); lo_=rd(f); ml_,dl_=np.polyval(m[i],np.arange(H)),np.polyval(d[i],np.arange(H)); dl=np.polyval(d[i],Y); ml=np.polyval(m[i],Y)
    hand=(f[0]=='s2' and f[1]>=8); hy=(Y>T[i]+45)&(Y<T[i]+.78*1.6*(Rr[i]-ml[0])) if hand else np.zeros(HH,bool)
    lo=ml[:,None]+1.2; hi=(dl-.2-2.2*hy)[:,None]; A_=np.clip((X-lo)*1.6+.5,0,1)*np.clip((hi-X)*1.6+.5,0,1)
    A_*=np.clip((Y-T[i]-2)/1.4,0,1)[:,None]
    cb=cov[:,int((ml_[200]+dl_[200])/2*kx)]; end=np.where(cb>.99)[0].max()/ky; A_*=np.clip((end-Y)/6,0,1)[:,None]
    v=np.array([lo_[y,int(ml_[y]+1.5):max(int(ml_[y]+2.5),int(dl_[y]-1))].max() for y in range(H)]); mid=int(T[i]+.3*1.6*wd[i]); dk=np.where(v<42)[0]
    up=dk[dk<mid]; dn=dk[dk>int(T[i]+1.9*wd[i])]; b=(up.max()+1 if len(up) else 0, dn.min()-1 if len(dn) else H-1)
    A_*=(np.clip((Y-b[0]+.5)*2,0,1)*np.clip((b[1]+.5-Y)*2,0,1))[:,None]
    out=im*(1-A_[...,None])+np.maximum(L,0)*A_[...,None]; cv2.imwrite(f'fh/h{f[0][1]}_{f[1]:03d}.png',np.clip(out,0,255).astype('u1'))
    print(f[:2],round(r,2),'open',b,end=' | ')
