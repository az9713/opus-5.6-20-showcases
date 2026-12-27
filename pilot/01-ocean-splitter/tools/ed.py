import sys,re
def sub(p,prs):
    s=open(p,encoding='utf8').read()
    for a,b in prs:
        if a not in s: print('MISSING',p,a[:80])
        s=s.replace(a,b)
    open(p,'w',encoding='utf8').write(s)
