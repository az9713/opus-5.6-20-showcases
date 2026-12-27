# helper: from sub import sub ; sub(file, (old, new), ...) - prints each text that is not found
import os; R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','godot')
def sub(f,*p):
    q=os.path.join(R,f); s=open(q,encoding='utf8').read()
    for a,b in p:
        if a not in s: print('MISSING',f,a[:80])
        s=s.replace(a,b)
    open(q,'w',encoding='utf8',newline='\n').write(s)
