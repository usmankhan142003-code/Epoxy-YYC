# Puts the real staircase (from a later frame) behind the front door while it opens.
import cv2,numpy as np,json,math,os
C=json.load(open('cam60.json')); W,H=854,480; foc=W/2/math.tan(math.radians(36))
A=[('s1',k,(k-1)/24*60) for k in range(80,98)]+[('s2',k,240+(k-1)/24*60) for k in range(2,14)]
SRC=('s2',14,240+13/24*60)
rd=lambda f:cv2.imread(f'{f[0]}/{f[1]:03d}.png')
def cam(t):
    i=int(t);a=np.array(C[i]);b=np.array(C[min(i+1,len(C)-1)]);return a+(b-a)*(t-i)
def pj(t,P):
    x,y,z,yw,pt=cam(t); d=np.array(P)-[x,y,z]; F=np.array([math.cos(yw)*math.cos(pt),math.sin(yw)*math.cos(pt),math.sin(pt)]); R=np.cross(F,[0,0,1]);R/=np.linalg.norm(R);U=np.cross(R,F)
    k=d@F; return np.array([W/2+foc*(d@R)/k,H/2-foc*(d@U)/k])

def scan(v,ok,a,b):
    for i in range(a,b,1 if b>a else -1):
        if ok(v[i]): return i
    return None
def measure(f):
    im=rd(f).max(2).astype(int); k=f[1]
    x0=int(372+ (k-80)*2.3) if f[0]=='s1' else int(405+(k-2)*2)     # a column inside the door
    y0=int(300-(k-80)*1.5) if f[0]=='s1' else 260
    R=np.median([scan(im[y],lambda v:v>90,x0,W-1) for y in range(y0-8,y0+9,2)])
    T=np.median([scan(im[:,x],lambda v:v>90,y0,0) for x in range(int(R)-22,int(R)-8,2)])
    h=1.7*(R-x0)*0+ (f[0]=='s1')*(180+(k-80)*5.2)+(f[0]=='s2')*(272+(k-2)*13)
    D=[];M=[]
    for a,b in((.10,.21),(.80,.90)):
        for y in range(int(T+a*h),min(H-1,int(T+b*h))):
            e=scan(im[y],lambda v:v>48,x0,150)
            if e is None: continue
            m=scan(im[y],lambda v:v<46,e-2,120)
            if m is None: continue
            D.append((y,e)); M.append((y,m))
    return R,T,D,M,h
def fit(p):
    p=np.array(p,float); c=np.polyfit(p[:,0],p[:,1],1)
    for _ in range(4):
        r=np.abs(np.polyval(c,p[:,0])-p[:,1]); q=p[r<=max(1.2,np.median(r)*1.5)]; c=np.polyfit(q[:,0],q[:,1],1)
    return c,np.median(np.abs(np.polyval(c,p[:,0])-p[:,1]))
if __name__=='__main__':
    for f in A+[SRC]:
        R,T,D,M,h=measure(f)
        if len(D)<8: print(f[:2],R,T,'closed',len(D)); continue
        d,e1=fit(D);m,e2=fit(M); y=T+.5*h; print(f[:2],'R',R,'T',T,'door',np.polyval(d,y).round(1),d[0].round(3),round(e1,1),'mull',np.polyval(m,y).round(1),m[0].round(3),round(e2,1))
