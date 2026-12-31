from trk import *
import json
from doorfix import pj,cam,foc
import math
def sub(v,i): # subpixel peak of |gradient|
    a,b,c=v[i-1],v[i],v[i+1]; d=a-2*b+c; return i+(0 if abs(d)<1e-6 else .5*(a-c)/d)
def edge1(p,lo,hi,sign):
    g=cv2.GaussianBlur(p.reshape(1,-1).astype('f'),(0,0),1.5).ravel(); d=np.gradient(g)*sign; lo,hi=int(max(2,lo)),int(min(len(p)-3,hi)); i=lo+int(np.argmax(d[lo:hi])); return sub(d,i),d[i]
def frame(im,guess):
    g=im.max(2).astype('f'); xl,xr,yt=guess; h=(xr-xl)
    R=[edge1(g[int(y)-3:int(y)+4].mean(0),xr-25,xr+25,1)[0] for y in np.linspace(yt+.15*h,min(1060,yt+1.0*h),14)]
    L=[edge1(g[int(y)-3:int(y)+4].mean(0),xl-25,xl+25,-1)[0] for y in np.linspace(yt+.15*h,min(1060,yt+1.0*h),14)] if xl>25 else [np.nan]
    T=[edge1(g[:,int(x)-3:int(x)+4].mean(1),yt-25,yt+25,-1)[0] for x in np.linspace(xl+.2*h,xl+.8*h,14)]
    return np.array([np.median(L),np.median(R),np.median(T)])
FR=[('h1',k) for k in range(80,98)]+[('h2',k) for k in range(2,24)]
tm=lambda f:(f[1]-1)*2.5 if f[0]=='h1' else 240+(f[1]-1)*2.5
rd2=lambda f:cv2.imread(f'{f[0]}/{f[1]:03d}.png')
if __name__=='__main__':
    # start from h2/014 and walk both ways
    g0=frame(rd2(('h2',14)),(400,1035,212)); T={}; k0=FR.index(('h2',14)); g=g0; prev=None
    for rng in(range(k0,-1,-1),range(k0+1,len(FR))):
        g=g0.copy(); v=np.zeros(3)
        for i in rng:
            m=frame(rd2(FR[i]),g+v); v=(m-g)*(1 if i!=k0 else 0) if np.all(np.isfinite(m)) else v; g=m; T[i]=m
    A=np.array([T[i] for i in range(len(FR))]); np.save('frame_trk.npy',A)
    a=ft(ref,[(605,350,1000 if 0 else 730,960),(605,700,800,1010)]); ST={}
    for i in range(k0,len(FR)):
        x=T[i]; im=rd2(FR[i]); s=(x[1]-x[0])/(g0[1]-g0[0]); b=ft(im,[(x[0]+(600-g0[0])*s,300,x[0]+(830-g0[0])*s*1.1,1075)]); M,n,r=fit(a,b)
        if M is not None: ST[i]=M; 
        print(FR[i],'frame',x.round(1),'w',round(x[1]-x[0],1),'stairs scale',None if M is None else (round(float(np.hypot(*M[:,0])),4),(M@[700,690,1]).round(1).tolist()),n,round(r,2))
    np.save('st_trk.npy',np.array([[i,*ST[i].ravel()] for i in ST]))
    for i in range(k0): print(FR[i],A[i].round(1),round(A[i][1]-A[i][0],1))
