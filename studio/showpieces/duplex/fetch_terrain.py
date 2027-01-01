import urllib.request as u,urllib.parse as p,json,math,concurrent.futures as f
H={'User-Agent':'asset-fetch/1.0'}
def g(url,data=None,t=80): return u.urlopen(u.Request(url,data=data,headers=H),timeout=t).read()
Z=9
def tx(lon):return int((lon+180)/360*2**Z)
def ty(lat):r=math.radians(lat);return int((1-math.asinh(math.tan(r))/math.pi)/2*2**Z)
T=[(x,y) for x in range(tx(-116.6),tx(-114.6)+1) for y in range(ty(51.9),ty(50.1)+1)]
def tile(k):
    x,y=k;open(f'geo/{Z}_{x}_{y}.png','wb').write(g(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png'));return k
def osm():
    q='[out:json][timeout:70];(way["building"]["height"](51.038,-114.098,51.056,-114.045);way["building"]["building:levels"](51.038,-114.098,51.056,-114.045);node["man_made"="tower"](51.038,-114.098,51.056,-114.045);way["man_made"="tower"](51.038,-114.098,51.056,-114.045););out geom tags;'
    for h in('https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter'):
        try:
            d=g(h,p.urlencode({'data':q}).encode());json.loads(d);open('geo/osm.json','wb').write(d);return h
        except Exception as e:print(h,e)
with f.ThreadPoolExecutor(8) as e:
    o=e.submit(osm);n=0
    for r in [e.submit(tile,k) for k in T]:
        try:r.result();n+=1
        except Exception as x:print(x);break
    print('tiles',n,len(T),T[0],T[-1]);print('osm',o.result())
try:
    E=json.load(open('geo/osm.json'))['elements'];print(len(E))
    B=[(x['tags'].get('name'),x['tags'].get('height'),x['tags'].get('building:levels')) for x in E]
    print(sorted([b for b in B if b[0] and b[1]],key=lambda b:-float(b[1].split()[0].rstrip('m')))[:14]); print([b for b in B if b[0] and 'Tower' in b[0]][:20])
except Exception as x:print(x)
