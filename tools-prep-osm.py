import json, math, hashlib, sys
D='/home/user/osm/'
S,W,N,E=41.9245,12.4290,41.9410,12.4525
LAT0,LON0=41.9346,12.4417  # spawn origin: Via Igea
ky=111320.0; kx=111320.0*math.cos(math.radians(LAT0))
def xy(p): return (round((p['lon']-LON0)*kx,1), round(-(p['lat']-LAT0)*ky,1))  # x east, z south
def inb(p): return S<=p['lat']<=N and W<=p['lon']<=E
def h(i): return int(hashlib.md5(str(i).encode()).hexdigest()[:8],16)
roads=[];names={}
RW={'trunk':14,'trunk_link':8,'primary':12,'secondary':11,'tertiary':9,'unclassified':7,'residential':7,'living_street':6,'service':4.5,'pedestrian':5,'footway':2.2,'path':1.8,'steps':2.2,'cycleway':2.5,'track':3}
for e in json.load(open(D+'roads.json'))['elements']:
    t=e['tags'];hw=t.get('highway')
    if hw not in RW: continue
    if t.get('tunnel') in ('yes','building_passage') or t.get('layer','0').startswith('-'): continue
    g=[p for p in e['geometry']]
    if not any(inb(p) for p in g): continue
    pts=[c for p in g for c in xy(p)]
    w=RW[hw]
    if 'lanes' in t:
        try: w=max(w,int(t['lanes'])*3.3)
        except: pass
    nm=t.get('name','')
    if nm: names.setdefault(nm,len(names))
    kind=0 if hw in('footway','path','steps','cycleway','pedestrian','track') else 1
    roads.append([kind,w,names.get(nm,-1),pts])
blds=[]
for e in json.load(open(D+'bld.json'))['elements']:
    t=e['tags'];g=e.get('geometry')
    if not g or len(g)<4 or not any(inb(p) for p in g): continue
    pts=[c for p in g[:-1] for c in xy(p)]
    hh=None
    if 'height' in t:
        try: hh=float(t['height'].split()[0])
        except: pass
    if hh is None and 'building:levels' in t:
        try: hh=float(t['building:levels'])*3.1+1
        except: pass
    # area
    A=0
    for i in range(0,len(pts),2):
        j=(i+2)%len(pts); A+=pts[i]*pts[j+1]-pts[j]*pts[i+1]
    A=abs(A)/2
    b=t.get('building')
    if hh is None:
        r=h(e['id'])
        if b in('garage','garages','shed','roof','kiosk','hut') or A<40: hh=3+r%2
        elif b in('church',): hh=16
        elif b in('villa','house','detached'): hh=7+r%4
        elif A<150: hh=6+3*(r%3)
        else: hh=12+3.1*(r%5)  # 4-8 floors typical palazzine
    blds.append([round(hh,1),h(e['id'])%8,pts])
land=[]
KIND={'park':1,'grass':1,'recreation_ground':1,'dog_park':1,'garden':1,'meadow':1,'village_green':1,'wood':2,'forest':2,'nature_reserve':2,'scrub':2,'pitch':3,'swimming_pool':4,'parking':5,'residential':6,'military':7,'commercial':6,'greenhouse_horticulture':1}
for e in json.load(open(D+'land.json'))['elements']:
    t=e['tags'];g=e.get('geometry')
    if not g or len(g)<4: continue
    k=None
    for key in('leisure','natural','landuse','amenity'):
        if t.get(key) in KIND: k=KIND[t[key]];break
    if k is None: continue
    land.append([k,[c for p in g[:-1] for c in xy(p)]])
trees=[c for e in json.load(open(D+'trees.json'))['elements'] if inb(e) for c in xy(e)]
pois=[]
for e in json.load(open(D+'poi.json'))['elements']:
    if inb(e): x,z=xy(e); pois.append([e['tags']['name'],e['tags'].get('amenity'),x,z])
x0,z1=xy({'lat':S,'lon':W}); x1,z0=xy({'lat':N,'lon':E})
out={'bounds':[x0,z0,x1,z1],'names':sorted(names,key=names.get),'roads':roads,'blds':blds,'land':land,'trees':trees,'pois':pois}
json.dump(out,open('/home/user/game/data.json','w'),separators=(',',':'))
print(len(roads),len(blds),len(land),len(trees)//2,len(pois),out['bounds'])
