import sys; from doorfix import *
src=rd(SRC).astype('f'); Q=(34,6,4); HT=(42.4,8.05,8); HL=(42.4,4.6,8)
def sm(a,r=1.6):
    k=np.exp(-.5*(np.arange(-5,6)/r)**2);k/=k.sum();a=np.array(a,float);n=5
    p=np.concatenate([2*a[0]-a[n:0:-1],a,2*a[-1]-a[-2:-n-2:-1]]);return np.convolve(p,k,'valid')
F=[f for f in A if f[0]=='s2' or f[1]>=86]+[SRC]; M_=[measure(f) for f in F]
Rr=sm([m[0] for m in M_]);T=sm([m[1] for m in M_]); d=[fit(m[2])[0] for m in M_]; m=[fit(m[3])[0] for m in M_]
wd=sm([Rr[i]-np.polyval(m[i],T[i]+60) for i in range(len(F))])
S=[]
for i,f in enumerate(F):
    t=f[2]; ph,pl,pq=pj(t,HT),pj(t,HL),pj(t,Q); a=wd[i]/abs(ph[0]-pl[0]); x,y,z,yw,pt=cam(t); dep=(np.array(Q)-[x,y,z])@[math.cos(yw)*math.cos(pt),math.sin(yw)*math.cos(pt),math.sin(pt)]
    S.append((np.array([Rr[i],T[i]])+(pq-ph)*a,a*foc/dep))
ps,ss=S[-1]
os.makedirs('fx',exist_ok=True)
for i,f in enumerate(F[:-1]):
    p,s=S[i]; r=s/ss; Mx=np.float32([[r,0,p[0]-r*ps[0]],[0,r,p[1]-r*ps[1]]]); sc=4
    L=cv2.warpAffine(src,Mx,(W,H),flags=cv2.INTER_AREA if r<1 else cv2.INTER_CUBIC,borderValue=(-1,-1,-1)); cov=cv2.warpAffine(np.ones((H,W),'f'),Mx,(W,H))
    im=rd(f).astype('f'); yy=np.arange(H); dl=np.polyval(d[i],yy); ml=np.polyval(m[i],yy); xx=np.arange(W)[None]
    hand=(f[0]=='s2' and f[1]>=8); hy=(yy>T[i]+45)&(yy<T[i]+.78*1.6*(Rr[i]-ml[0])) if hand else np.zeros(H,bool)
    lo=ml[:,None]+1.2; hi=(dl-.2-2.2*hy)[:,None]
    A_=np.clip(xx-lo+.5,0,1)*np.clip(hi-xx+.5,0,1)
    A_*=np.clip((yy-T[i]-2)/2,0,1)[:,None]                      # below the header
    cb=cov[:, int((ml[200]+dl[200])/2)]; end=np.where(cb>.99)[0].max(); A_*=np.clip((end-yy)/6,0,1)[:,None]
    c0,c1=int(ml[230]+1.5),max(int(ml[230]+2.5),int(dl[230]-1)); v=np.array([im[y,int(ml[y]+1.5):max(int(ml[y]+2.5),int(dl[y]-1))].max() for y in range(H)]); mid=int(T[i]+.3*1.6*wd[i]); dk=np.where(v<42)[0]
    up=dk[dk<mid]; dn=dk[dk>int(T[i]+1.9*wd[i])]; b=np.array([up.max()+1 if len(up) else 0, dn.min()-1 if len(dn) else H-1]); print(f[:2],'T',round(T[i]),'opening',b)
    A_*=((yy>=b.min())&(yy<=b.max()))[:,None]
    out=im*(1-A_[...,None])+np.maximum(L,0)*A_[...,None]; cv2.imwrite(f'fx/{f[0]}_{f[1]:03d}.png',np.clip(out,0,255).astype('u1'))
    print(f[:2],'scale',round(r,3),'cover end',end,end=' | ')
