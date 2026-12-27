import json,sys,collections as C
for n in ('harbour','marina'):
    d=json.load(open(f'data/{n}.raw.json',encoding='utf8'))['elements']; print(n,len(d))
    b=[e for e in d if 'building' in e.get('tags',{})]; print(' buildings',len(b),'height',sum('height' in e['tags'] for e in b),'levels',sum('building:levels' in e['tags'] for e in b),'parts',sum('building:part' in e.get('tags',{}) for e in d))
    for e in d:
        t=e.get('tags',{})
        if t.get('highway')=='raceway' or e['type']=='relation' and 'building' not in t: print(' ',e['type'],e['id'],{k:t[k] for k in t if k in('name','highway','type','natural','route','ref','oneway','width','lanes')},len(e.get('geometry',e.get('members',[]))))
    print(C.Counter((k,e['tags'][k]) for e in d for k in ('natural','man_made','leisure','waterway') if k in e.get('tags',{})))
