# True timestamps from measured movement: every AI step is 1, 2 or 3 units of the guide video.
import numpy as np
d=np.load('/tmp/claude-0/s/923475749370/scratchpad/cp/mot.npy').copy(); n=len(d)
SEG=[(0,97,240.),(97,361,660.),(361,368,None),(368,656,720.),(656,871,None)]
K=np.ones(n)
def units(a,b):
    x=d[a:b].copy(); m=len(x); pat=np.array([np.nanmedian(np.log(np.maximum(x[p::4],.05))) for p in range(4)]); ph=int(np.argmax(pat))
    k=np.where(np.arange(m)%4==ph,2.,1.); ok=np.isfinite(x)&(x>1.2)
    y=np.log(np.where(ok,x,1)); 
    for _ in range(4):
        u=np.where(ok,y-np.log(k),np.nan); base=np.array([np.nanmedian(u[max(0,i-4):i+5]) if np.isfinite(u[max(0,i-4):i+5]).any() else np.nan for i in range(m)])
        r=np.exp(y-base); k=np.where(ok&np.isfinite(base),np.clip(np.round(r),1,3),k)
    return k,ph
for a,b,_ in SEG:
    if (a,b)==(361,368):continue
    K[a:b],ph=units(a,b); k=K[a:b]; print(a,b,'units',k.sum(),'doubles',int((k==2).sum()),'triples',int((k==3).sum()),'off-pattern',int(((k>1)!=(np.arange(b-a)%4==ph)).sum()))
b0=np.median(d[352:361]/K[352:361]); b1=np.median(d[368:372]/K[368:372]); K[361:368]=d[361:368]/np.linspace(b0,b1,9)[1:-1]
T0=np.r_[0,np.cumsum(K)]
# clip 1 reaches the door at half clip 2's pace: ease the speed over the join, without changing any time after frame 118
ia,ib=70,118; LR=np.log(1.8); um=(T0[ia:ib]+T0[ia+1:ib+1])/2; K0=K[ia:ib].copy(); c1=np.arange(ia,ib)<96
def ramp(c,h=26):
    z=np.clip((um-c)/(2*h)+.5,0,1); s_=LR*z*z*(3-2*z); return K0*np.where(c1,np.exp(-s_),np.exp(LR-s_))
lo_,hi_=um[0]-20,um[-1]+20
for _ in range(60):
    c=(lo_+hi_)/2
    if ramp(c).sum()>K0.sum(): hi_=c
    else: lo_=c
K[ia:ib]=ramp(c)*K0.sum()/ramp(c).sum()
K[96]=.3; q_=np.arange(ia,ib)!=96; K[ia:ib][q_]*=(K0.sum()-.3)/K[ia:ib][q_].sum()
T=np.r_[0,np.cumsum(K)]
if __name__=='__main__':
    print('total units',T[-1],'-> seconds at 30/s',round(T[-1]/30,2)); print('k 0-130',K[:130].round(1).astype(int).tolist())
    v=d/K; r=np.abs(np.diff(np.log(np.maximum(v,1)))); print('leftover speed jumps >1.35x:',[(i,round(float(np.exp(r[i])),2)) for i in np.where(r>.3)[0]])
