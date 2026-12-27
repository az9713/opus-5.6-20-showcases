# python tools/sound.py -> soundtrack.wav (100 s, 48 kHz, stereo). Everything is calculated here. The times come from src/events.json.
import json, wave, os, numpy as np
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); J=json.load(open(os.path.join(R,'src/events.json'))); E=J['ev']; SH=J['shots']; DUR=J['dur']; BAR=J['bar']; B=BAR/3
SR=48000; N=int(DUR*SR); rs=np.random.RandomState(20); bus={k:np.zeros((2,N+SR*4)) for k in ('music','fx','sea')}; send=np.zeros((2,N+SR*4)); LOG=[]
def put(b,t,x,g=1,pan=0,rev=.2):
    i=int(round(t*SR));
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N+SR*4-i); 
    if n<=0: return
    l=np.sqrt((1-pan)/2)*1.41*g; r=np.sqrt((1+pan)/2)*1.41*g; bus[b][0,i:i+n]+=x[:n]*l; bus[b][1,i:i+n]+=x[:n]*r; send[0,i:i+n]+=x[:n]*l*rev; send[1,i:i+n]+=x[:n]*r*rev
T=lambda d: np.arange(int(d*SR))/SR
hz=lambda m: 440*2**((m-69)/12)
def filt(x,lo=None,hi=None,o=2):  # smooth band filter in the frequency domain
    X=np.fft.rfft(x,len(x)+4096); f=np.fft.rfftfreq(len(x)+4096,1/SR)
    if hi: X=X/np.sqrt(1+(f/hi)**(2*o))
    if lo: X=X*np.sqrt((f/lo)**(2*o)/(1+(f/lo)**(2*o)))
    return np.fft.irfft(X)[:len(x)]
nz=lambda d: rs.randn(int(d*SR))
env=lambda t,d,a,r: np.minimum(1,t/a)*np.clip((d-t)/r,0,1)
# ---- instruments
def accordion(t0,d,m,g=1,pan=-.2,trem=5.6):
    d2=d+.06; t=T(d2); f=hz(m); x=0
    for det,w in ((-.0035,.7),(0,1),(.0040,.7)):
        p=2*np.pi*f*(1+det)*t+rs.rand()*6
        for h in range(1,min(16,int(9000/f))+1): x=x+w*np.sin(h*p+h*.7)*(1/h**1.05)*(1.0 if h%2 else .75)*(1.35 if 3<=h<=6 else 1)
    x*=env(t,d2,.030,.07)*(.80+.20*np.sin(np.pi*np.minimum(1,t/d)))*(1+.05*np.sin(2*np.pi*trem*t)); put('music',t0,x,.030*g,pan,.22)
def clarinet(t0,d,m,g=1,pan=.25,vib=.004):
    d2=d+.05; t=T(d2); f=hz(m); v=np.cumsum(1+vib*np.sin(2*np.pi*5.1*t)*np.clip((t-.18)*4,0,1)-.012*np.exp(-t*40))/SR; p=2*np.pi*f*v; x=0
    for h,a in ((1,1),(2,.05),(3,.42),(4,.06),(5,.22),(7,.13),(9,.07),(11,.035)):
        if h*f<12000: x=x+a*np.sin(h*p)
    x=x*env(t,d2,.035,.06)+filt(nz(d2),1500,5000)*.012*env(t,d2,.02,.06); put('music',t0,x,.085*g,pan,.30)
def pizz(t0,m,g=1,pan=.05,d=.7):
    t=T(d); f=hz(m); x=sum(np.sin(2*np.pi*f*h*t*(1+.0004*h*h))*np.exp(-t*(6+3.4*h))/h**.9 for h in range(1,9)); x+=filt(nz(d),600,2500)*np.exp(-t*160)*.5; put('music',t0,x*np.minimum(1,t*900),.13*g,pan,.20)
def bass(t0,m,g=1): 
    t=T(.9); f=hz(m); x=sum(np.sin(2*np.pi*f*h*t)*np.exp(-t*(3.6+2.2*h))/h**1.2 for h in range(1,7)); put('music',t0,x*np.minimum(1,t*500),.24*g,-.05,.10)
def brush(t0,g=1,k=0):
    d=.16 if k else .11; t=T(d); x=filt(nz(d),2500 if k else 4200,9500)*np.sin(np.pi*np.minimum(1,t/d))**(.7 if k else 1.4)*np.exp(-t*12); put('music',t0-.012,x,(.11 if k else .055)*g,.3,.12)
def kick(t0,g=1): t=T(.22); put('music',t0,np.sin(2*np.pi*(58*t+5*(1-np.exp(-t*45))/ 1.4))*np.exp(-t*17),.26*g,0,.05)
def pad(t0,d,m,g=1,pan=0,hi=1500):
    d2=d+.5; t=T(d2); f=hz(m); x=sum(np.sin(2*np.pi*f*h*(1+q)*t+rs.rand()*6)/h**1.25 for q in (-.004,-.0015,.002,.0045) for h in range(1,min(9,int(hi*2/f)+2))); put('music',t0,x*env(t,d2,.30,.55),.018*g,pan,.55)
def celesta(t0,m,g=1,pan=.3):
    t=T(1.6); f=hz(m); x=np.sin(2*np.pi*f*t)*np.exp(-t*3.2)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*9)+.12*np.sin(2*np.pi*f*8.1*t)*np.exp(-t*22); put('music',t0,x*np.minimum(1,t*800),.075*g,pan,.55)
# ---- score. A melody is a list of bars; each bar has 3 beats: number = note, None = hold the last note, 0 = rest, tuple = two halves
A=[[67,64,67],[72,None,71],[69,65,69],[74,None,72],[71,67,71],[74,None,77],[76,74,71],[72,None,0]]
A2=[[67,(67,69),71],[72,None,(74,76)],[77,76,74],[69,None,(71,72)],[74,72,71],[67,None,(69,71)],[72,76,74],[72,None,0]]
BB=[[76,None,75],[76,72,69],[77,None,76],[74,None,(72,71)],[79,77,74],[71,None,74],[72,76,74],[72,None,0]]
CH={'C':(48,(60,64,67)),'F':(41,(60,65,69)),'G':(43,(59,62,65)),'Am':(45,(60,64,69)),'Dm':(38,(62,65,69)),'E':(40,(59,62,68)),'Em':(40,(59,64,67)),'Bb':(46,(58,62,65)),'Ab':(44,(60,63,68)),'Fm':(41,(60,65,68))}
CA=['C','C','F','F','G','G','G','C']; CB=['Am','Am','Dm','G','G','G','G','C']
def melody(bar,M,ins,tr=0,g=1,st=1.0,**k):
    ev=[]
    for i,b in enumerate(M):
        for j,n in enumerate(b):
            t=(bar+i)*BAR+j*B*st if st==1 else bar*BAR+(i*3+j)*B*st
            if n is None: ev[-1][1]+=B*st
            elif n==0: continue
            elif isinstance(n,tuple): ev+= [[t,B*st/2*.92,n[0]],[t+B*st/2,B*st/2*.92,n[1]]]
            else: ev.append([t,B*st*.94,n])
    for t,d,n in ev: ins(t,d,n+tr,g,**k)
def oom(bar,C,tr=0,g=1,dr=1,acc=1,pz=1,st=1.0,fifth=1):
    for i,c in enumerate(C):
        r,ch=CH[c]; t=bar*BAR+i*BAR*st; bass(t,(r+(7 if fifth and i%2 else 0) if r<46 else r-(5 if i%2 else 0))+tr,g)
        for j in (1,2):
            if pz: [pizz(t+j*B*st+q*.006,n+tr,.42*g,.25-.25*q) for q,n in enumerate(ch)]
            if acc: [accordion(t+j*B*st,B*st*.45,n+tr,.40*g,-.35) for n in ch]
        if dr: kick(t,.55*g*dr); brush(t+B*st,g*dr,1); brush(t+2*B*st,g*dr,1); brush(t+2.5*B*st,.6*g*dr)
# day, bars 0-16
[pizz(k*B,n,.8,0) for k,n in enumerate((55,59,62))]; oom(1,['C','C','F','F'],g=.9); melody(1,A[:4],accordion,0,1.0); melody(1,A[:4],clarinet,12,.35)
oom(5,CA); melody(5,A2,accordion,0,1.05); melody(5,A,clarinet,0,.55)
oom(13,['Am','Am','Dm'],g=.9); melody(13,BB[:3],clarinet,0,.95); melody(13,BB[:3],accordion,-12,.55)
# late day, bars 16-19: slower colour
oom(16,['Fm','C','E'],g=.65,dr=.5,acc=0); melody(16,[[72,None,68],[67,None,64],[68,None,71]],clarinet,0,.9); [pad(b*BAR,BAR,n,.9) for b,c in ((16,'Fm'),(17,'C'),(18,'E')) for n in CH[c][1]]
# bridge, bars 19-22, in A minor; stop at the brake
oom(19,['Am'],g=1,dr=1.1); melody(19,[[69,(72,71),69]],accordion,0,1.0)
t=E['brake']+.55; [accordion(t,.8,n,.7) for n in (57,60,63,66)]; [pizz(t+.95+i*.12,n,.8) for i,n in enumerate((66,65,64,63))]
# wide, bars 22-25
[pad(b*BAR,BAR,n,1.2) for b,c in ((22,'Am'),(23,'Dm'),(24,'E')) for n in CH[c][1]]; melody(22,[[76,None,75],[74,None,69],[71,68,64]],accordion,0,.9); [bass(b*BAR,r,.8) for b,r in ((22,45),(23,38),(24,40))]
# thinks, bars 25-29
[pizz(25*BAR+k*B*1.5,n,.7,.1) for k,n in enumerate((57,64,60,64,56,64,59,64))]; clarinet(25*BAR+.3,.5,69,.8); clarinet(25*BAR+1.4,.5,72,.8); clarinet(26*BAR+1.0,.9,68,.8); clarinet(27*BAR+1.2,.4,65,.8); clarinet(27*BAR+1.65,1.6,64,.8,vib=.008)
# sun, bars 29-31
[pad(29*BAR,2*BAR,n,1.2) for n in (45,57,60,64)]; clarinet(29*BAR+.6,1.6,72,.55)
# goes back, bars 31-34: the theme in minor
melody(31,[[67,63,67],[72,None,70]],accordion,0,.75); [pad(31*BAR,2*BAR,n,.9) for n in (48,60,63,67)]; [bass((31+i)*BAR,n,.7) for i,n in enumerate((48,43))]; pizz(E['turn'],72,1); pizz(E['turn']+.14,79,1)
# the eyes, bars 34-36: low roll
t=T(2.5); put('music',34*BAR,filt(rs.randn(len(t)),40,150)*(t/2.5)**1.6,1.1,0,.2); [accordion(E['determined'],1.55,n,.8*1) for n in (43,50,55)]; [kick(E['determined']+.0,1.6)]; [pizz(42.5+i*B/2,31+12+(i%2)*7,.6+.08*i) for i in range(12)]
# fast ride, bars 36-40 : two times the speed
F1=[[67,64,67],[72,None,71],[69,65,69],[74,None,72],[71,67,71],[74,None,77],[76,77,78],[79,None,79]]
oom(36,['C','C','F','F','G','G','E','G'],st=.5,g=1.05,dr=1.4); melody(36,F1,accordion,0,1.15,st=.5); melody(36,F1,clarinet,12,.6,st=.5)
# ramp, bars 40-42 : a scale that climbs to the edge
for i in range(19):
    q=50+i*(E['leave']-50)/19; n=55+[0,2,4,5,7,9,11][i%7]+12*(i//7); accordion(q,.13,n,.8+.02*i); accordion(q,.13,n+4,.5); brush(q,.8+.05*i,i%2)
kick(E['ramp'],1.2)
# the wings open, then the moon, bars 42-49
[pad(E['fwoomp'],1.9,n,1.8,p) for n,p in ((41,0),(53,-.4),(60,.4),(65,-.6),(69,.6),(72,0))]
MC=[(44,('F',(53,60,65,69))),(45,('C',(52,60,64,67))),(46,('Dm',(50,57,62,65))),(47,('Bb',(46,58,62,65))),(48,('G',(43,55,59,62,65)))]
for b,(c,ns) in MC: [pad(b*BAR,BAR,n,1.5,(i%2*2-1)*.5) for i,n in enumerate(ns)]; bass(b*BAR,ns[0]-(12 if ns[0]>50 else 0),.6); [celesta(b*BAR+k*B/1,ns[1+(k%(len(ns)-1))]+24,.55,.5-(k%2)) for k in range(3)]
melody(44,[[72,69,72],[77,None,76],[74,70,74],[79,None,77],[76,74,71]],clarinet,0,.95,vib=.007); melody(44,[[72,69,72],[77,None,76],[74,70,74],[79,None,77],[76,74,71]],lambda t,d,m,g=1: pad(t,d,m,g*1.6,.2,2500),0,.8)
# oh, bars 49-51
[pizz(49*BAR+k*B,n,.6) for k,n in enumerate((60,64))]; pizz(E['hop'],84,1.0); [clarinet(E['oh']+i*.17,.15,n,.7) for i,n in enumerate((76,75,74,73,72,71,70))]
# the cat, bars 51-54 : small shanty in D minor
for i in range(3):
    if (51+i)*BAR<E['look']-.2: pizz((51+i)*BAR,38+12,.9); [pizz((51+i)*BAR+j*B,n,.45) for j in (1,2) for n in (62,65,69)]
[clarinet(51*BAR+a*B,d*B*.9,n-12,1.0) for a,d,n in ((0,1,74),(1,.5,77),(1.5,.5,76),(2,1,74),(3,1,73))]; t=E['look']; [pizz(t+i*.05,n,.9) for i,n in enumerate((62,68,74,80))]; clarinet(t+.55,.9,80,.45)
# dive, bars 54-57
for i in range(int((E['snap']-67.5)/.075)): q=67.5+i*.075; n=84-i*1.0; accordion(q,.07,n if n>40 else 40,.55+.012*i); 
[pizz(E['snap']+.85+i*.15,n,.9) for i,n in enumerate((60,64,67,72,76,79,84))]
# landing, bars 57-60
oom(57,['F','G'],g=.7,dr=.6,acc=0); melody(57,[[69,72,77],[76,74,71]],clarinet,0,.85); [accordion(E['stop'],.55,n,.6) for n in (60,64,67)]
# gulp, bars 60-64
[pizz(75.2+i*B,n,.5) for i,n in enumerate((67,64))]; [pizz(E['gulp']+.75+i*.42,n,.55) for i,n in enumerate((48,47))]
[celesta(E['glow']+.42+i*.055,n,1.0,-.4+.1*i) for i,n in enumerate((72,76,79,84,88,91,96))]; [pad(E['glow']+.42,1.0,n,1.3) for n in (60,64,67,71)]
# the beam and the wink, bars 64-70
oom(64,['F','F','G','C','Am','G'][:5],g=.85,dr=.8); melody(64,[[69,72,77],[81,None,79],[77,74,71],[72,None,76],[69,72,76]],accordion,0,1.1); melody(64,[[69,72,77],[81,None,79],[77,74,71],[72,None,76],[69,72,76]],clarinet,0,.6); [pad((64+i)*BAR,BAR,n,1.1) for i,c in enumerate(('F','F','G','C','Am')) for n in CH[c][1]]
[pizz(E['iris']+i*.16,n,.7) for i,n in enumerate((79,76,72,67))]; [accordion(87.0,.42,n,.8) for n in (59,62,65,67)]
# credits, bars 70-77
oom(70,['C','C','F','F','G','G','C'],g=1.05,dr=1.2); M=A[:6]+[[76,(74,71),72]]; melody(70,M,accordion,0,1.15); melody(70,M,clarinet,12,.55); melody(70,[[60,None,64],[64,None,67],[65,None,69],[69,None,65],[62,None,67],[65,None,71],[67,None,64]],clarinet,0,.5,pan=-.4)
# last joke, bars 77-80
[pad(77*BAR,h-77*BAR,n,1.0) for h in (E['hic'][0],) for n in (53,57,60,64)]; [celesta(77*BAR+.1+i*B,n,.5) for i,n in enumerate((81,79,76))]; [pad(E['hic'][1],.6,n,1.0) for n in (55,59,62,65)]
[ (accordion(E['end'],.42,n,.9), pizz(E['end'],n,.8)) for n in (48,60,64,67,72)]; bass(E['end'],36,1.1); kick(E['end'],1)
# ---- noises
def ev(name,t): LOG.append((name,t))
def tone(d,f,a=.004,dec=5,ph=0): t=T(d); return np.sin(2*np.pi*f*t+ph)*np.exp(-t*dec)*np.minimum(1,t/a)
def sweep(d,f0,f1,pw=1): t=T(d); f=f0+(f1-f0)*(t/d)**pw; return np.sin(2*np.pi*np.cumsum(f)/SR)
sea=filt(rs.randn(N),120,900,1)*.7+filt(rs.randn(N),900,4500,1)*.25; tt=np.arange(N)/SR
for ch,(p,s) in enumerate(((0,.117),(1.9,.131))): w=.45+.35*np.sin(2*np.pi*s*tt+p)**2+.2*np.sin(2*np.pi*.31*tt+p*2); bus['sea'][ch,:N]+=sea*w*np.interp(tt,[0,.5,45,50,53,55,61,64,74,87.3,87.6,96.2,96.4,99.4,100],[0,1,1,.8,.3,.35,.4,1,1,1,.12,.12,.8,.8,0])*(.085)
def gull(t0,g=1,pan=0,n=3,f=1500):
    for i in range(n):
        d=.20+.08*rs.rand(); t=T(d); q=f*(1+.32*np.sin(np.pi*np.minimum(1,t/d*1.15))-.18*t/d); p=2*np.pi*np.cumsum(q)/SR; put('fx',t0+i*(d+.07),(np.sin(p)+.5*np.sin(2*p)+.35*np.sin(3*p))*np.sin(np.pi*t/d)**.6*(1+.4*np.sin(2*np.pi*38*t)),.035*g,pan,.6)
for t,g,p in ((.5,1,.6),(2.6,.7,-.5),(5.0,.8,.3),(7.4,1.2,.5),(9.0,.8,.7),(21,.8,-.4),(28.0,.8,-.6),(30.3,.6,.4),(36.9,.6,.5),(89.0,.6,.3),(93.6,.7,-.3)): gull(t,g,p,2+int(rs.rand()*3),1300+500*rs.rand())
for i in range(6): gull(E['gullsup']+i*.11,1.3,-.6+.25*i,3,1400+150*i); [put('fx',E['gullsup']+i*.07+k*.11,filt(nz(.09),500,3500)*np.sin(np.pi*T(.09)/.09),.16,-.6+.25*i,.2) for k in range(5)]
ev('gullsup',E['gullsup'])
for i,t in enumerate(E['letters']): x=np.sin(2*np.pi*np.cumsum(np.linspace(420+35*i,820+45*i,int(.07*SR)))/SR)*np.hanning(int(.07*SR)); put('fx',t,x,.16,-.6+.1*i,.2); ev('letter',t)
def chain(a,b,r0,r1,g=1):  # ticks of the chain and soft knocks of the planks
    t=a
    while t<b:
        k=(t-a)/(b-a); r=r0+(r1-r0)*k; put('fx',t,filt(nz(.012),2500,9000)*np.exp(-T(.012)*300),.10*g*(.7+.6*rs.rand()),rs.rand()*.4-.2,.05); t+=1/r*(.95+.1*rs.rand())
def planks(a,b,v0,v1,g=1):
    t=a
    while t<b: k=(t-a)/(b-a); put('fx',t,filt(nz(.05),90,520)*np.exp(-T(.05)*90),.20*g*(.6+.7*rs.rand()),0,.1); t+=.30/(v0+(v1-v0)*k)*(.9+.2*rs.rand())
for a,b,r,v,g in ((0,6.25,9,2.2,.35),(6.25,10,11,3.2,.7),(10,12.5,11,3.3,1.5),(12.5,16.25,10,2.6,.8),(16.25,20,11,3.1,.8),(20,23.75,10,2.9,.5),(23.75,E['brake'],15,5,.8),(38.75,40.7,8,3,.5),(50,E['leave'],26,9,.9)): chain(a,b,r,r,g); planks(a,b,v,v,g)
chain(45,50,16,34,1.3); planks(45,50,6,18,1.0); x=filt(nz(5),300,2600,1)*np.linspace(.15,1,5*SR)**1.5; put('fx',45,x,.11,0,.1)
for i,t in enumerate(E['ding']):
    for q in range(2 if i<2 else 3): 
        for f,a in ((2093,1),(2794,.6),(4310,.35),(5630,.2)): put('fx',t+q*.085,tone(.9,f*(1+.002*q),.001,5+f/1200),.085*a,.2,.35)
    ev('ding',t)
for i,t in enumerate(E['alarm']):
    for f,a in ((620,1),(931,.8),(1240,.5),(1873,.45),(2710,.25)): put('fx',t,tone(.6,f*(1 if i%2 else 1.12),.001,6+f/500),.10*a,.5,.35)
    ev('alarm',t)
t=T(3.6); put('fx',24.0,filt(nz(3.6),60,260)*(1+.6*np.sign(np.sin(2*np.pi*9*t)))*env(t,3.6,.3,.5),.28,.5,.2)
t=T(.85); f=1750-500*(t/.85)+60*np.sin(2*np.pi*31*t); p=2*np.pi*np.cumsum(f)/SR; put('fx',E['brake'],(np.sin(p)+.6*np.sin(2.01*p)+.4*np.sin(3.02*p))*env(t,.85,.02,.25)*(1+.5*np.sin(2*np.pi*47*t)),.085,-.2,.25); put('fx',E['brake'],filt(nz(.7),700,5000)*np.exp(-T(.7)*4),.16,-.2,.2); ev('brake',E['brake'])
for i,t0 in enumerate(E['toot']): t=T(.42); x=sum(np.sign(np.sin(2*np.pi*f*t))*.4+np.sin(2*np.pi*f*t) for f in (311,392,466)); put('fx',t0,filt(x*env(t,.42,.03,.1),100,1500),.05,.3,.6); ev('toot',t0)
for i,t0 in enumerate(E['tick']): f=1250 if i%2==0 else 880; put('fx',t0,tone(.12,f,.001,55)+.5*tone(.12,f*2.42,.001,80),.42,-.4+.8*(i%2),.4); ev('tick',t0)
for k in range(3): put('fx',E['think']+k*.10,sweep(.07,500+150*k,900+200*k)*np.hanning(int(.07*SR)),.10,.3,.3)
ev('think',E['think']); put('fx',E['turn'],filt(nz(.35),500,3500)*np.exp(-T(.35)*9),.15,-.1,.2); ev('turn',E['turn']); put('fx',41.35,tone(.1,190,.002,40),.4,.5,.2)
ev('determined',E['determined']); ev('go',E['go']); put('fx',E['go'],filt(nz(.4),400,4000)*np.exp(-T(.4)*8),.25,-.2,.2)
put('fx',E['ramp'],filt(nz(.25),60,420)*np.exp(-T(.25)*18),.9,0,.2); ev('ramp',E['ramp']); put('fx',E['leave'],filt(nz(.3),80,900)*np.exp(-T(.3)*14),.55,.1,.3); ev('leave',E['leave'])
t=T(.75); put('fx',E['fwoomp'],filt(nz(.75),50,420)*np.exp(-t*5.5)*np.minimum(1,t*60)*1.6+filt(nz(.75),500,2500)*np.exp(-t*8)*.4,.75,-.1,.35); ev('fwoomp',E['fwoomp'])
x=filt(nz(8.6),250,1100,1); t=T(8.6); put('fx',53.4,x*(.6+.4*np.sin(2*np.pi*.4*t))*env(t,8.6,1.2,1),.045,0,.3)
for t0 in E['flaps']: t=T(.62); put('fx',t0,filt(nz(.62),110,900)*np.sin(np.pi*t/.62)**2,.30,0,.35); ev('flap',t0)
put('fx',E['hop'],sweep(.10,320,980)*np.hanning(int(.10*SR)),.40,.2,.3); ev('hop',E['hop']); [put('fx',E['hop'],tone(.5,f,.001,9),.05,.3,.4) for f in (3150,4720)]
put('fx',E['oh'],sweep(.34,430,250)*np.hanning(int(.34*SR)),.20,-.3,.3); ev('oh',E['oh'])
t=T(.5); put('fx',E['sip'],filt(nz(.5),700,3200)*(.5+.5*np.sin(2*np.pi*27*t))*np.sin(np.pi*t/.5),.20,-.3,.15); ev('sip',E['sip'])
put('fx',E['look'],sweep(.16,500,1100)*np.hanning(int(.16*SR)),.24,-.2,.3); ev('look',E['look'])
d=E['snap']-E['fall']; t=T(d); p=2*np.pi*np.cumsum(2300*np.exp(-t/d*1.15)*(1+.012*np.sin(2*np.pi*6*t)))/SR; put('fx',E['fall'],np.sin(p)*env(t,d,.15,.02),.085,.1,.4); ev('fall',E['fall']); x=filt(nz(d),300,1800)*(t/d)**2; put('fx',E['fall'],x,.24,-.2,.2)
put('fx',E['snap'],filt(nz(.03),300,5000)*np.exp(-T(.03)*160),.40,.05,.3); put('fx',E['snap'],tone(.18,310,.001,32)+.7*tone(.18,790,.001,45),.75,.05,.3); ev('snap',E['snap']); put('fx',E['snap']+.12,filt(nz(.6),110,900)*np.sin(np.pi*T(.6)/.6)**2,.32,.3,.3)
[put('fx',71.3+i*.24,filt(nz(.22),130,1000)*np.sin(np.pi*T(.22)/.22)**2,.24,-.3+.1*i,.3) for i in range(5)]
put('fx',E['land'],filt(nz(.2),70,600)*np.exp(-T(.2)*22),.60,-.2,.2); put('fx',E['land'],sweep(.12,250,520)*np.hanning(int(.12*SR)),.25,-.2,.2); ev('land',E['land']); put('fx',E['land']+.48,filt(nz(.15),70,600)*np.exp(-T(.15)*28),.30,-.1,.2); chain(E['land']+.2,E['stop'],14,5,.9); planks(E['land']+.2,E['stop'],3,1,.7); ev('stop',E['stop']); put('fx',E['stop'],sweep(.18,1400,1150)*np.hanning(int(.18*SR)),.05,0,.2)
put('fx',E['bump'],filt(nz(.2),60,450)*np.exp(-T(.2)*20),1.0,0,.2); ev('bump',E['bump'])
t=T(.36); f=np.where(t<.10,240+1500*t,390*np.exp(-(t-.10)*6.5)+55); put('fx',E['gulp'],np.sin(2*np.pi*np.cumsum(f)/SR)*env(t,.36,.012,.08),.48,0,.25); put('fx',E['gulp']+.24,sweep(.07,180,420)*np.hanning(int(.07*SR)),.40,0,.2); ev('gulp',E['gulp'])
for a,b in ((0,.10),(.22,.30),(.42,1.2)): t=T(b-a); put('fx',E['glow']+a,(np.sign(np.sin(2*np.pi*100*t))*.5+np.sin(2*np.pi*200*t))*env(t,b-a,.003,.02)*np.exp(-t*(3 if b>1 else 0)),.10,0,.1)
ev('glow',E['glow']); [put('fx',E['glow']+.42,tone(1.3,f,.001,3.5),.09,.3,.6) for f in (1976,2960,3951)]
t=T(1.6); put('fx',E['beam'],sum(np.sin(2*np.pi*f*t+rs.rand()*6)*(1+.3*np.sin(2*np.pi*(5+i)*t)) for i,f in enumerate((1047,1319,1568,2093,2637)))*env(t,1.6,.05,1.4),.020,.2,.7); put('fx',E['beam'],filt(nz(.5),400,2500)*np.sin(np.pi*T(.5)/.5),.12,.1,.3); ev('beam',E['beam'])
[put('fx',E['wink'],tone(.7,f,.001,7),.09,.1,.6) for f in (2637,3951)]; ev('wink',E['wink']); put('fx',E['iris'],filt(nz(.7),250,1500)*np.sin(np.pi*T(.7)/.7)**2,.14,0,.2); put('fx',E['iris']+1.40,tone(.12,150,.002,30),.5,0,.2); ev('iris',E['iris'])
for t0 in E['pages']:
    for k in (0,.45,.9): 
        if t0==E['pages'][1] and k: continue
        put('fx',t0+k,filt(nz(.24),900,7000)*np.sin(np.pi*T(.24)/.24)**1.5,.17,-.3+.4*k,.1)
    ev('page',t0)
for i,t0 in enumerate(E['hic']): t=T(.17); put('fx',t0,np.sin(2*np.pi*np.cumsum(np.where(t<.09,380+4200*t,760-2500*(t-.09)))/SR)*env(t,.17,.004,.05),.55,0,.25); put('fx',t0+.04,tone(.1,140,.001,38)+.4*tone(.1,2100,.0005,120),.45,.1,.2); ev('hic',t0)
ev('end',E['end'])
# ---- check: does the noise bus start inside 60 ms of each event?
m=bus['fx'].mean(0)[:N]; e=np.sqrt(np.convolve(m**2,np.ones(240)/240,'same')); bad=[]
for n,t in LOG:
    if n in ('determined','end'): continue
    i=int(t*SR); a=e[max(0,i-1400):max(1,i-300)].max() if i>1500 else 0; b=e[i:i+int(.12*SR)].max()
    if b<a*1.02 and b<.02: bad.append((n,t,round(a,4),round(b,4)))
print('events',len(LOG),'without a clear start',bad)
# ---- room and level
L=int(1.5*SR); t=np.arange(L)/SR; ir=np.stack([filt(rs.randn(L),250,5200,1)*np.exp(-t*4.3) for _ in (0,1)]); ir/=np.sqrt((ir**2).sum(1,keepdims=True)); n=send.shape[1]+L
wet=np.stack([np.fft.irfft(np.fft.rfft(send[c],n)*np.fft.rfft(ir[c],n))[:N] for c in (0,1)])
g={'music':1.0,'fx':1.05,'sea':1.0}; y=sum(bus[k][:,:N]*g[k] for k in bus)+wet*.55; y=np.stack([filt(c,28,None) for c in y]); y*=np.interp(tt,[0,.02,99.75,100],[0,1,1,0])
rms=lambda x: 20*np.log10(np.sqrt((x**2).mean())+1e-9); k=10**((-17-rms(y))/20); y=np.tanh(y*k*1.15)*.84; print('peak dB %.1f'%(20*np.log10(abs(y).max())),'bad',int((~np.isfinite(y)).sum()))
print('shot: rms music / fx (dB)',' '.join('%d:%.0f/%.0f'%(i+1,rms(bus['music'][:,int(a*SR):int(b*SR)]),rms(bus['fx'][:,int(a*SR):int(b*SR)])) for i,(a,b) in enumerate(zip(SH,SH[1:]))))
w=wave.open(os.path.join(R,'soundtrack.wav'),'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y.T*32767).astype('<i2').tobytes()); w.close()
