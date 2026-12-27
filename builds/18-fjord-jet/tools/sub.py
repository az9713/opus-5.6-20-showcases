import sys,re
def sub(f,*prs):
    p='src/'+f;s=open(p,encoding='utf8').read()
    for a,b in prs:
        if a not in s: print('MISSING',f,a[:70]); continue
        s=s.replace(a,b)
    open(p,'w',encoding='utf8').write(s)
