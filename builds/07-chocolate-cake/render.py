"""Render step. blender -b --factory-startup -P render.py -- key=value ...
 shots=1,2 frames=0,60 (global) | every=N | res=50 samples=64(or auto) engine=cycles|wb out=out/x limit=seconds asset=name"""
import sys,os,time,importlib,re
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); os.chdir(HERE)
A=dict(a.split('=',1) for a in sys.argv[sys.argv.index('--')+1:]); t00=time.time()
import kit; from kit import *
out=A.get('out','out/test'); os.makedirs(out,exist_ok=True); res=int(A.get('res',100)); limit=float(A.get('limit',1e9)); eng='BLENDER_WORKBENCH' if A.get('engine')=='wb' else 'CYCLES'
if 'size' in A: kit.RES=tuple(int(x) for x in A['size'].split('x'))
peak=['']
def stats(s,*a):
    m=re.search(r'Mem:?\s*([\d.]+\s*[MG])',str(s)); peak[0]=max(peak[0],m.group(1),key=len) if m else peak[0]
SAMPLES={1:96,2:96,3:96,4:96,5:96}
def shot(n,want):
    todo=[f for f in want if not os.path.exists(f'{out}/{f:04d}.png')]
    if not todo: return True
    t=time.time(); kit.FR0[0]=T.SHOTS[n][0]; s=kit.reset(res,SAMPLES[n] if A.get('samples')=='auto' else int(A.get('samples',64)),eng); bpy.app.handlers.render_stats.append(stats); importlib.import_module(f's{n}').build(); s.render.use_overwrite=False
    if A.get('blur')=='0': s.render.use_motion_blur=False
    print(f'BUILD shot {n} {time.time()-t:.1f}s objects {len(s.objects)}',flush=True)
    for f in todo:
        if time.time()-t00>limit: print('LIMIT',flush=True); return False
        t=time.time()
        for h in HOOKS:h(f)
        th=time.time()-t; s.frame_set(f); s.render.filepath=os.path.join(HERE,out,f'{f:04d}.tmp.png'); s.render.use_overwrite=True; bpy.ops.render.render(write_still=True)
        os.replace(f'{out}/{f:04d}.tmp.png',f'{out}/{f:04d}.png'); print(f'FRAME {n} {f} {time.time()-t:.2f}s mem {peak[0]} hook {th:.2f}s',flush=True)
    return True
ok=True
if 'asset' in A:
    import turntable; turntable.run(A['asset'],out)
else:
    for n in [int(x) for x in A.get('shots','1,2,3,4,5').split(',')]:
        a,b=T.SHOTS[n]
        w=[int(x) for x in A['frames'].split(',') if a<=int(x)<b] if 'frames' in A else list(range(a,b,int(A.get('every',1))))
        if w and not shot(n,w): ok=False; break
print('ALLDONE' if ok else 'STOPPED',round(time.time()-t00,1),flush=True)
