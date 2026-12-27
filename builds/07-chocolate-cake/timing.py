"""render times from the block logs"""
import re,sys,collections
D=collections.defaultdict(list)
for f in sys.argv[1:]:
    for m in re.finditer(r'^FRAME (\d) (\d+) ([\d.]+)s',open(f).read(),re.M): D[int(m[1])].append(float(m[3]))
for k in sorted(D): print(k,len(D[k]),'mean',round(sum(D[k])/len(D[k]),1),'max',max(D[k]))
a=sum(D.values(),[]); print('all',len(a),'sum s',round(sum(a)),'h',round(sum(a)/3600,2))
