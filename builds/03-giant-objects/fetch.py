"""Step 0b: CC0 files of Poly Haven, each asset in its own folder dl/<asset>/, plus dl/list.json for SOURCES.md. python fetch.py"""
import urllib.request,json,os
from concurrent.futures import ThreadPoolExecutor
HD={'overcast_soil_puresky':'8k','table_mountain_1_puresky':'8k','kloofendal_48d_partly_cloudy_puresky':'8k'}
TX=['aerial_grass_rock','aerial_rocks_02','aerial_ground_rock','dirt_aerial_03','cliff_side','rock_face_03','denim_fabric','snow_02']
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'asset-fetch/1.0'}),timeout=300).read()
def one(a):
    d='dl/'+a; os.makedirs(d,exist_ok=True); F=json.loads(get('https://api.polyhaven.com/files/'+a)); I=json.loads(get('https://api.polyhaven.com/info/'+a)); L=[]
    if a in HD: L=[F['hdri'][HD[a]]['hdr']['url']]
    else:
        for k in F:
            if k.lower() in('diffuse','displacement'): L.append(F[k]['2k']['jpg']['url'])
    for u in L:
        f=d+'/'+u.split('/')[-1]
        if not os.path.exists(f): open(f+'.tmp','wb').write(get(u)); os.replace(f+'.tmp',f)
    print(a,[round(os.path.getsize(d+'/'+u.split('/')[-1])/1e6,1) for u in L],flush=True); return dict(asset=a,authors=list(I['authors']),page='https://polyhaven.com/a/'+a,files=L)
with ThreadPoolExecutor(6) as ex: json.dump(list(ex.map(one,list(HD)+TX)),open('dl/list.json','w'),indent=1)
