from trk2 import *
tm=lambda f:(0 if f[0]=='h1' else 240)+math.floor(1.25*(f[1]-1))*2   # true time of each AI frame, in 60ths
A=np.load('frame_trk.npy'); ST={int(r[0]):r[1:].reshape(2,3) for r in np.load('st_trk.npy')}; t=np.array([tm(f) for f in FR],float); k0=FR.index(('h2',14))
if __name__=='__main__':
    # is the frame track smooth in true time?
    for nm,sel in(('clip1',t<=240),('clip2',t>240)):
        for c in range(3):
            q=np.polyfit(t[sel]-t[sel].mean(),A[sel,c],5); print(nm,'LRT'[c],'leftover px',np.abs(A[sel,c]-np.polyval(q,t[sel]-t[sel].mean())).round(1).tolist())
    Q=(34,6,4); 
    for i in ST:
        def mdl(j):
            HT,HL=(42.4,8.05,8),(42.4,3.5,8); ph,pq=pj(t[j],HT),pj(t[j],Q); x,y,z,yw,pt=cam(t[j]); dep=(np.array(Q)-[x,y,z])@[math.cos(yw)*math.cos(pt),math.sin(yw)*math.cos(pt),math.sin(pt)]
            dh=(np.array(HT)-[x,y,z])@[math.cos(yw)*math.cos(pt),math.sin(yw)*math.cos(pt),math.sin(pt)]
            return dep,dh,pq*2.249,ph*2.249
        d,dh,pq,ph=mdl(i); d0,dh0,pq0,ph0=mdl(k0); M=ST[i]; sc=np.hypot(*M[:,0]); fs=(A[i][1]-A[i][0])/(A[k0][1]-A[k0][0])
        print(FR[i],'real stair scale',round(float(sc),3),'model',round(d0/d,3),'| frame scale',round(float(fs),3),'model',round(dh0/dh,3),'| stair pt real',(M@[700,690,1]).round(0).tolist(),'depths',round(d,1),round(dh,1))
