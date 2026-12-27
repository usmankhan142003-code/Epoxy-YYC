import urllib.request as u,urllib.parse as p,json,re,math,time
H={'User-Agent':'asset-fetch/1.0'}
def q(w,lim=4000):
    r=u.Request('https://data.calgary.ca/resource/cchr-krqg.json?'+p.urlencode({'$where':w,'$limit':lim,'$select':'polygon,grd_elev_min_z,rooftop_elev_z,rooftop_elev_x,rooftop_elev_y,place_name'}),headers=H);return json.load(u.urlopen(r,timeout=100))
X='rooftop_elev_x::number';Y='rooftop_elev_y::number'
PX,PY=-2330,5657770
def near(x0,x1,y0,y1): return f'{X} between {x0} and {x1} and {Y} between {y0} and {y1}'
t=time.time()
D=q(near(-7600,-3400,5655200,5657900)+' and rooftop_elev_z::number - grd_elev_min_z::number > 42');print('towers',len(D),round(time.time()-t))
N=q(near(PX-1000,PX+160,PY-650,PY+420));print('houses',len(N),round(time.time()-t))
print(sorted([(round(float(b['rooftop_elev_z'])-float(b['grd_elev_min_z'])),b.get('place_name')) for b in D],key=lambda b:-b[0])[:8])
def tris(b):
    E={};V={};L=[]
    for s in re.findall(r'\(([^()]+)\)',b['polygon'] if isinstance(b['polygon'],str) else json.dumps(b['polygon'])):
        pts=[tuple(map(float,a.split())) for a in s.split(',')]
        ids=[V.setdefault((round((x+114)*111320*math.cos(math.radians(51.05)),2),round((y-51.0686)*111240+5659156,2),round(z,2)),len(V)) for x,y,z in pts]
        for a,c in zip(ids,ids[1:]):
            if a!=c:E.setdefault(a,set()).add(c);E.setdefault(c,set()).add(a)
    T=set()
    for a in E:
        for c in E[a]:
            if c>a:
                for d in E[a]&E[c]:
                    if d>c:T.add((a,c,d))
    VL=list(V);Q=[]
    def flat(a,b_,c,d):
        A,B_,C,D_=[VL[i] for i in(a,b_,c,d)];u_=[B_[i]-A[i] for i in range(3)];w=[C[i]-A[i] for i in range(3)];n=(u_[1]*w[2]-u_[2]*w[1],u_[2]*w[0]-u_[0]*w[2],u_[0]*w[1]-u_[1]*w[0]);L_=math.sqrt(sum(k*k for k in n)) or 1
        return abs(sum(n[i]*(D_[i]-A[i]) for i in range(3)))/L_<.12
    for a in E:
        for b_ in E[a]:
            for d in E[a]:
                if b_<d and d not in E[b_]:
                    for c in E[b_]&E[d]:
                        if c>a and c not in E[a] and flat(a,b_,c,d):Q.append((a,b_,c,d))
    top=[(a,c) for a in E for c in E[a] if c>a and math.hypot(VL[a][0]-VL[c][0],VL[a][1]-VL[c][1])>.4]
    return [list(v) for v in VL],sorted(T),Q,top
O={'P':[PX,PY],'towers':[],'houses':[]}
for k,S in(('towers',D),('houses',N)):
    for b in S:
        v,t_,q_,e_=tris(b)
        if t_ or q_:O[k].append({'v':v,'t':t_,'q':q_,'e':e_,'g':float(b['grd_elev_min_z']),'h':float(b['rooftop_elev_z'])-float(b['grd_elev_min_z'])})
json.dump(O,open('geo/city.json','w'));print({k:(len(O[k]),sum(len(b['t']) for b in O[k])) for k in('towers','houses')})
import statistics as st;print('house ground',st.median(b['g'] for b in O['houses']),'tower ground',st.median(b['g'] for b in O['towers']))
