# from sub import sub : exact text changes in a source file, with a message if a text is missing
def sub(f,ps):
    s=open(f,encoding='utf8').read()
    for a,b in ps:
        if a not in s: print('MISSING',f,a[:70])
        s=s.replace(a,b)
    open(f,'w',encoding='utf8',newline='\n').write(s)
