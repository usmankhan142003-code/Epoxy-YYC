from stair2 import *
from scipy.optimize import least_squares
K=2.249; HT,HL=(42.4,8.05,8),(42.4,4.6,8); w0=A[k0][1]-A[k0][0]
# smooth frame track in true time (tiny measuring noise only)
def fitp(sel,c,deg):
    m=t[sel].mean(); y=A[sel,c]; w=np.ones(sel.sum())
    for _ in range(6):
        q=np.polyfit(t[sel]-m,y,deg,w=w); r=np.abs(y-np.polyval(q,t[sel]-m)); w=1/np.maximum(1,r/max(.3,np.median(r)))
    return np.polyval(q,t[sel]-m)
c1=np.array([f[0]=='h1' for f in FR]); B=A.copy()
for c in(1,2):
    B[~c1,c]=fitp(~c1,c,5); g=fitp(c1,c,4); B[c1,c]=g+.35*(A[c1,c]-g)
W=B[:,1]-A[:,0]; W[~c1]=B[~c1,1]-fitp(~c1&(t<300),0,5)[0] if 0 else W[~c1]
a0=None
def dep(P,j):
    x,y,z,yw,pt=cam(t[j]); return (np.array(P)-[x,y,z])@[math.cos(yw)*math.cos(pt),math.sin(yw)*math.cos(pt),math.sin(pt)]
def S(j,Q,a0):
    ph,pq=pj(t[j],HT),pj(t[j],Q); a=a0*(W[j]*dep(HT,j))/(W[k0]*dep(HT,k0)); return np.array([B[j,1],B[j,2]])+(pq-ph)*K*a/K, a*foc/dep(Q,j)
def M(j,Q,a0):
    p,s=S(j,Q,a0); p0,s0=S(k0,Q,a0); r=s/s0; return np.array([[r,0,p[0]-r*p0[0]],[0,r,p[1]-r*p0[1]]])
pts=np.array([[620,400,1],[720,400,1],[620,900,1],[720,700,1.]]).T
use=[i for i in ST if k0<=i<=k0+6]
def res(v):
    Q=(v[0],v[1],v[2]); return np.concatenate([((M(i,Q,v[3])-ST[i])@pts).ravel() for i in use])
if __name__=='__main__':
    ph,pl=pj(t[k0],HT),pj(t[k0],HL); v0=[34,6,4,(1005-590)/abs(ph[0]-pl[0])]
    r=least_squares(res,v0,loss='soft_l1',f_scale=2,bounds=([20,-5,-3,2.0],[40.5,14,10,9])); print('fit',r.x.round(2),'a0 start',round(v0[3],2)); np.save('stair_fit.npy',r.x)
    for i in use: print(FR[i],'miss px',np.abs((M(i,r.x[:3],r.x[3])-ST[i])@pts).max().round(1),'old',np.abs((M(i,v0[:3],v0[3])-ST[i])@pts).max().round(1))
    prev=None
    for i in range(6,k0+1):
        m=M(i,r.x[:3],r.x[3]); q=m@[620,700,1]; print(FR[i],'scale',m[0,0].round(3),'x from left frame',round(q[0]-A[i][0],1),'rel',round((q[0]-A[i][0])/W[i],3),'y rel',round((q[1]-A[i][2])/W[i],3))
