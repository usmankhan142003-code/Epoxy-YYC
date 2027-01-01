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
import stair3 as Z
V=np.load('stair_fit.npy'); ix=[Z.FR.index(('h'+f[0][1],f[1])) for f in F]; tt=np.array([Z.t[q] for q in ix])
Rr=np.array([float(m[0]) for m in M_]); T=np.array([(Z.B[q,2]-Z.B[Z.k0,2])/ky+0 for q in ix]); T=T+np.median([m[1] for m in M_]-T)
def smt(c):  # line fits (slope, offset) smoothed over true time, separately for each clip
    c=np.array(c); o=c.copy(); one=np.array([f[0]=='s1' for f in F])
    for g in(one,~one):
        for k in(0,1):
            u=tt[g]-tt[g].mean(); mid_=np.polyval([1,0],0); q=np.polyfit(u,c[g,k],2 if k==0 else 3); o[g,k]=np.polyval(q,u) if k==0 else c[g,k]
        # keep each line through its own measured mid point, only the tilt is smoothed
        ym=T[g]+90; o[g,1]=(c[g,0]*ym+c[g,1])-o[g,0]*ym
        xm=c[g,0]*ym+c[g,1]; q=np.polyfit(u,xm,4); r=xm-np.polyval(q,u); print('edge noise px',(np.abs(r)*kx).round(1).tolist()); xs=np.polyval(q,u)+np.where(np.abs(r)>1.2,r,0); o[g,1]=xs-o[g,0]*ym
    return o
d=[fit(m[2])[0] for m in M_]; m=[fit(m[3])[0] for m in M_]; d=smt(d); m=smt(m)

def dooredge(f,gl):  # real door edge (rows clear of the handle) and handle's left side, in HD px
    g=cv2.imread(f'h{f[0][1]}/{f[1]:03d}.png').max(2).astype('f'); g=cv2.blur(g,(1,5)); top=int((T[i_]+10)*ky); x0=int(gl*kx)
    W_=Z.A[ix[i_]][1]-Z.A[ix[i_]][0]; t_=Z.A[ix[i_]][2]; y0,y1=t_+.425*W_,t_+1.025*W_; hx={}
    for y in range(int(y0)+12,int(y1)-12,3):
        r=g[y,x0-45:x0+45]; q=int(np.argmax(r[20:75]))+20
        if r[q]>r[max(0,q-9)]+25 and r[q]>r[q+7:q+11].min()+70 and r[q+8]<40: hx[y]=q+x0-45
    ys=np.array(sorted(hx)); 
    if len(ys)<30: p=None
    else:
     p=np.polyfit(ys,[hx[y] for y in ys],1); res=np.array([hx[y] for y in ys])-np.polyval(p,ys); ok=np.abs(res)<2.5; p=np.polyfit(ys[ok],np.array([hx[y] for y in ys])[ok],1)
    P=[]
    for y in list(range(top+25,int(y0)-8,3))+list(range(int(y1)+10,int(y1)+130,3)):
        r=g[min(y,1079),x0-60:x0+60]; dk=np.where((r[:-6]>=45)&(r[6:]<30)&(r[1:-5]<=r[:-6]))[0]
        if len(dk): P.append((y,dk[-1]+3+x0-60))
    P=np.array(P); mm=np.median(P[:,1]); P=P[np.abs(P[:,1]-mm)<14]; e=np.polyfit(P[:,0],P[:,1],1); 
    for _ in range(4):
        z=np.abs(P[:,1]-np.polyval(e,P[:,0])); k=z<max(1.5,np.median(z)*2); e=np.polyfit(P[k,0],P[k,1],1)
    return e,p,y0,y1,float(np.median(z[k]))
wd=sm([Rr[i]-np.polyval(m[i],T[i]+60) for i in range(len(F))]); S=[]
os.makedirs('fh',exist_ok=True)
for i,f in enumerate(F[:-1]):
    MH=Z.M(ix[i],V[:3],V[3]).astype('f'); r=float(MH[0,0])
    L=cv2.warpAffine(cv2.GaussianBlur(src,(0,0),max(.01,.45*(1/r-1))) if r<.95 else src,MH,(WH,HH),flags=cv2.INTER_CUBIC,borderValue=(-1,-1,-1)); cov=cv2.warpAffine(np.ones((HH,WH),'f'),MH,(WH,HH))
    im=hd(f); lo_=rd(f); ml_,dl_=np.polyval(m[i],np.arange(H)),np.polyval(d[i],np.arange(H)); dl=np.polyval(d[i],Y); ml=np.polyval(m[i],Y)
    hand=(f[0]=='s2' and f[1]>=8); hy=(Y>T[i]+45)&(Y<T[i]+.78*1.6*(Rr[i]-ml[0])) if hand else np.zeros(HH,bool)
    lo=ml[:,None]+1.2; hi=(dl-.2-2.2*hy)[:,None]; A_=np.clip((X-lo)*1.6+.5,0,1)*np.clip((hi-X)*1.6+.5,0,1)
    if f[0]=='s2':
        i_=i; de=dooredge(f,float(np.polyval(d[i],T[i]+150)))
        if de:
            e,p,y0,y1,rz=de; yy=np.arange(HH); h2=np.polyval(e,yy)-1; hl=np.polyval(p,yy)-4.5 if p is not None else h2; h2=np.where((yy>y0-6)&(yy<y1+6),np.minimum(h2,hl),h2)
            A_=np.clip((X-lo)*1.6+.5,0,1)*np.clip((h2[:,None]-X*kx)*.8+.5,0,1); print('EDGE',f,'slope',round(e[0],4),'handle',int(y0),int(y1),None if p is None else round(p[0],4),'noise',round(rz,1))
        else: print('EDGE none',f)
    A_*=np.clip((Y-T[i]-2)/1.4,0,1)[:,None]
    cb=cov[:,int((ml_[200]+dl_[200])/2*kx)]; end=np.where(cb>.99)[0].max()/ky; A_*=np.clip((end-Y)/6,0,1)[:,None]
    v=np.array([lo_[y,int(ml_[y]+1.5):max(int(ml_[y]+2.5),int(dl_[y]-1))].max() for y in range(H)]); mid=int(T[i]+.3*1.6*wd[i]); dk=np.where(v<42)[0]
    up=dk[dk<mid]; dn=dk[dk>int(T[i]+1.9*wd[i])]; b=(up.max()+1 if len(up) else 0, dn.min()-1 if len(dn) else H-1)
    A_*=(np.clip((Y-b[0]+.5)*2,0,1)*np.clip((b[1]+.5-Y)*2,0,1))[:,None]
    out=im*(1-A_[...,None])+np.maximum(L,0)*A_[...,None]; cv2.imwrite(f'fh/h{f[0][1]}_{f[1]:03d}.png',np.clip(out,0,255).astype('u1'))
    print(f[:2],round(r,2),'open',b,end=' | ')
