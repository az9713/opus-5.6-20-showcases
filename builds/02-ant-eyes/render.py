"""Render step. blender -b --factory-startup -P render.py -- key=value ...
 shots=1,3a frames=0,60 (global) | n=3 (n frames spread over each shot) | every=N | res=50 samples=48|auto engine=cycles|wb size=480x270 out=out/x limit=seconds asset=name"""
import sys,os,re,time,importlib
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); os.chdir(HERE)
A=dict(a.split('=',1) for a in sys.argv[sys.argv.index('--')+1:]); t00=time.time()
import kit; from kit import *
out=A.get('out','out/test'); os.makedirs(out,exist_ok=True); res=int(A.get('res',100)); limit=float(A.get('limit',1e9)); eng='BLENDER_WORKBENCH' if A.get('engine')=='wb' else 'CYCLES'
SAMP={'1':20,'2':16,'3a':16,'3b':16,'4a':16,'4b':16,'5a':12,'5b':16,'6a':12,'6b':20,'7a':16,'7b':18}
peak=[0]; done=[0]
def stats(s,*a):
    m=re.search(r'Mem: *([\d.]+)([MG])',str(s))
    q=re.search(r'Sample (\d+)/',str(s)); done[0]=max(done[0],int(q[1])) if q else done[0]
    if m: peak[0]=max(peak[0],float(m[1])*(1024 if m[2]=='G' else 1))      # peak of the Cycles device memory, MiB
def black(p):
    i=bpy.data.images.load(os.path.abspath(p)); x=np.empty(len(i.pixels),np.float32); i.pixels.foreach_get(x); bpy.data.images.remove(i); return float((x.reshape(-1,4)[:,:3].max(1)<4/255).mean())
def lost(p,prev,bad,lim=.010):
    """a long Blender run can lose a texture (seen in the draft: the pavement black from frame 1145 on). True = sudden black area: do the frame again in a new process."""
    b=black(p)
    if not os.path.exists(prev) or b-black(prev)<lim: return False
    if os.path.exists(bad) and abs(black(bad)-b)<.004: return False      # a new process gives the same picture: the black area is real
    os.replace(p,bad); return True
def shot(n,want):
    todo=[f for f in want if not os.path.exists(f'{out}/{f:04d}.png')]
    if not todo: return True
    t=time.time(); s=kit.reset(res,SAMP.get(n,48) if A.get('samples','auto')=='auto' else int(A['samples']),eng); bpy.app.handlers.render_stats.append(stats); importlib.import_module(f's{n}').build()
    if 'size' in A: s.render.resolution_x,s.render.resolution_y=map(int,A['size'].split('x')); s.render.resolution_percentage=100
    print(f'BUILD shot {n} {time.time()-t:.1f}s objects {len(s.objects)}',flush=True)
    if A.get('blur')=='0': s.render.use_motion_blur=False
    for f in todo:
        if time.time()-t00>limit: print('LIMIT',flush=True); return False
        t=time.time(); s.frame_set(f)
        for h in HOOKS:h(f)
        s.frame_set(f); s.render.filepath=os.path.join(HERE,out,f'{f:04d}.tmp.png'); done[0]=0; bpy.ops.render.render(write_still=True)
        if eng=='CYCLES' and done[0]<1: print(f'ERROR no samples in frame {f}',flush=True); return False      # a failed render must not become a frame
        if eng=='CYCLES' and f>T.SHOTS[n][0] and lost(f'{out}/{f:04d}.tmp.png',f'{out}/{f-1:04d}.png',f'{os.path.dirname(out) or "."}/bad_{f:04d}.png',.010 if n[0]=='7' else .003): print(f'REDO {f}',flush=True); return False
        os.replace(f'{out}/{f:04d}.tmp.png',f'{out}/{f:04d}.png'); print(f'FRAME {n} {f} {time.time()-t:.2f}s peak {peak[0]:.0f} MiB, last sample report {done[0]}',flush=True)
    return True
ok=True
if 'asset' in A:
    import turntable
    for a in A['asset'].split(','): turntable.run(a,out)
else:
    for n in A['shots'].split(',') if 'shots' in A else T.SHOTS:
        a,b=T.SHOTS[n]
        w=[int(x) for x in A['frames'].split(',') if a<=int(x)<b] if 'frames' in A else([round(a+(b-1-a)*(i+.5)/int(A['n'])) for i in range(int(A['n']))] if 'n' in A else list(range(a,b,int(A.get('every',1)))))
        if w and not shot(n,w): ok=False; break
print('ALLDONE' if ok else 'STOPPED',round(time.time()-t00,1),flush=True)
