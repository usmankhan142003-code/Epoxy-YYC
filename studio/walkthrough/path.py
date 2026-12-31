import numpy as np,json,sys
from scipy.interpolate import CubicSpline
K=np.array([(0,102,33,8.6,45,27,10.8),(2.2,85,23,6.8,45,18.5,9.4),(4.2,66,11.2,5.6,43,8.4,7),(5.6,53,6.7,5.3,37,7.2,5.7),(6.8,44,6.4,5.3,30,8.6,5.2),(8.2,37,8.8,5.3,24,11.4,4.9),(9.8,31,9.4,5.3,20,13.6,4.7),(11.4,25.8,9.2,5.3,12.5,13,4.6),(13,20.6,8.9,5.3,4,9.8,4.5),(15,16,8.7,5.3,0,8.2,4.5)])
t=K[:,0];d=K[:,4:]-K[:,1:4];yaw=np.unwrap(np.arctan2(d[:,1],d[:,0]));pit=np.arctan2(d[:,2],np.hypot(d[:,0],d[:,1]))
C=CubicSpline(t,np.c_[K[:,1:4],yaw,pit],bc_type='clamped');T=np.arange(361)/24;V=C(T);json.dump(V.tolist(),open(sys.argv[1],'w'))
s=np.linalg.norm(np.diff(V[:,:3],axis=0),axis=1)*24;print('ft/s',s[::24].round(1));print('deg/s',(np.degrees(np.diff(V[:,3]))*24)[::24].round(1))
for i in range(130,361,12):print(i,V[i,:3].round(1),end=' ')
