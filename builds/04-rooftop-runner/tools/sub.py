# import helper for exact edits: sub(file, [(old, new), ...]) stops before it writes if a text is absent
def sub(f,L):
    s=open(f,encoding='utf8').read()
    for a,b in L:
        assert a in s,(f,a[:90]); s=s.replace(a,b)
    open(f,'w',encoding='utf8').write(s)
