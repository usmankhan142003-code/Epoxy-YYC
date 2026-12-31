# Re-times the approved route: first 15 s untouched, halls/stairs/turns quicker, short holds on each room.
import json,sys,numpy as np
from scipy.ndimage import gaussian_filter1d as G
V=np.array(json.load(open(sys.argv[1])));dt=1/24
d=np.diff(V,axis=0);ds=np.linalg.norm(d[:,:3],axis=1);dw=np.degrees(np.hypot(d[:,3],d[:,4]));T=np.arange(len(d))/24
SHOW=[(27.6,33,.55),(37.6,39.6,.5),(41.6,45,.53),(45.6,50,.62)]   # rooms: keep this share of the old time
k=np.full(len(T),.3)
for a,b,f in SHOW:k[(T>=a)&(T<b)]=f
step=np.maximum.reduce([ds/7.6,dw/np.where((T>21.5)&(T<27.4),60,96),k*dt])
first=14.7;step=np.where(T<first,dt,step);s2=G(step,7,mode='nearest');step=np.where(T<first-.4,dt,s2)
c=np.r_[0,np.cumsum(step)];n=int(c[-1]*24)+1;t=np.arange(n)/24
N=np.array([np.interp(t,c,V[:,i]) for i in range(5)]).T;m=int((first-.6)*24);w=np.clip((np.arange(n)-m)/24,0,1)[:,None];w=w*w*(3-2*w);N=N*(1-w)+G(N,4,axis=0,mode='nearest')*w
json.dump(N.tolist(),open(sys.argv[2],'w'))
q=np.diff(N,axis=0)*24;print(n,'frames',round(n/24,1),'s; max turn',np.degrees(np.abs(q[:,3])).max().round(),'max ft/s inside',np.linalg.norm(q[160:,:3],axis=1).max().round(1))
print('old->new',[(o,round(float(np.interp(o,T,c[:-1])),1)) for o in(15,20,24.8,27.6,33,37,39.6,43,45,49.6)]);print('same as before until',np.argmax(np.abs(N-V[:n]).max(1)>1e-6),'biggest jump',np.abs(np.diff(N,2,axis=0)).max().round(3),np.abs(np.diff(V,2,axis=0)).max().round(3))
