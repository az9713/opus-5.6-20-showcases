"""Sound: every impact of timeline.py plays a note of one scale (D major pentatonic). Synthesis only. Writes cache/sound.wav (48 kHz, 42 s, circular tail)."""
import numpy as np, json, wave, timeline as T
SR=48000; N=42*SR; rs=np.random.RandomState(3); dry=np.zeros((2*N,2)); wet=np.zeros((2*N,2)); EV=[]
SC=[0,2,4,7,9]; midi=lambda d,base=50:base+12*(d//5)+SC[d%5]; hz=lambda m:440*2**((m-69)/12)      # degree 0 = D3
def add(x,t,g=1.,pan=0.,send=.35):
    i=int(max(t,0)*SR); x=x*g; l,r=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4); s=np.stack([x*l,x*r],1); e=min(i+len(s),2*N); dry[i:e]+=s[:e-i]; wet[i:e]+=s[:e-i]*send
_c={}
def tone(f,kind='glass',d=2.2):
    k=(round(f,1),kind,d)
    if k in _c: return _c[k]
    t=np.arange(int(d*SR))/SR
    P={'glass':[(1,1,1.),(2.76,.42,2.2),(5.40,.20,4.),(8.93,.08,7.)],'mar':[(1,1,2.6),(3.93,.30,8.),(9.2,.10,18.)],'bell':[(1,1,.7),(2.0,.5,1.1),(3.01,.30,1.7),(4.2,.14,2.6),(6.8,.05,5)],'tick':[(1,1,30.),(2.7,.5,55.)]}[kind]
    x=sum(a*np.sin(T.TAU*f*r*t+i)*np.exp(-t*q*(3.2 if kind=='glass' else 2.)) for i,(r,a,q) in enumerate(P) if f*r<18000); x*=np.minimum(t/.0015,1)*np.minimum((d-t)/.05,1); _c[k]=x; return x
def note(t,deg,g=.2,kind='glass',pan=0.,send=.4,name=''): add(tone(hz(midi(deg)),kind,2.6 if kind!='bell' else 4.),t,g,pan,send); EV.append((round(float(t),3),name,int(midi(deg))))
def noise(d,lo,hi):
    n=int(d*SR); F=np.fft.rfft(rs.randn(n)); f=np.fft.rfftfreq(n,1/SR); return np.fft.irfft(F*np.exp(-(np.log(np.maximum(f,1)/np.sqrt(lo*hi))/np.log(hi/lo)*1.6)**2),n)*6
def pad(t0,t1,degs,g=.03,cut=1.):
    t=np.arange(int((t1-t0+1.6)*SR))/SR; env=np.minimum(t/1.1,1)*np.minimum((t1-t0+1.6-t)/1.6,1); env=env*env*(3-2*env)
    for j,d in enumerate(degs):
        f=hz(midi(d,38)); x=sum(np.sin(T.TAU*f*(1+dt)*h*t+rs.rand()*6)*a*cut**(h-1) for dt in(-.0018,.0016) for h,a in((1,1),(2,.35),(3,.16),(4,.08))); add(x*env*(1+.12*np.sin(T.TAU*.21*t+j)),t0,g,(-1)**j*.5,.5)
ts=np.linspace(0,42,42*600)
# 1 letters
P=T.s1_path(ts[:2401]*30); L=json.load(open('cache/letters.json')); lit=[0,2,4,5,7,6,5,7,9,10]
late=ts[:2401]>1.4
for i,(a,b) in enumerate(L[:10]):
    j=np.where(late&(P[:,0]>(a+b)/2)&(P[:,1]<1.2))[0]
    if len(j): note(ts[j[0]],lit[i],.30,'glass',np.clip((a+b)/14,-.8,.8),.45,'letter')
note(.05,5,.16,'bell'); v=np.r_[np.linalg.norm(np.diff(P,axis=0),axis=1)*600,0]; e=np.interp(np.arange(4*SR)/SR,ts[:2401],v)/14; add(noise(4,140,700)*e,0,.035,0,.2)
# 2 rail: each red sleeper ticks, each fourth one is a note; gears tick
s=np.interp(ts[:3001]+T.RAIL_0,T.RAIL_T,T.RAIL_S); k0=None; mel=[0,4,5,7,2,5,7,9,1,5,6,8,4,7,9,10,5,7,9,12]
for n in range(int(s[0]/1.25)+1,int(s[-1]/1.25)):
    t=4+np.interp(n*1.25,s,ts[:3001]); add(tone(1750+90*(n%3),'tick',.25),t,.05,.2*(-1)**n,.2)
    if n%2==0 and t<8.85: note(t,mel[(n//2)%20],.19,'mar',.3*(-1)**(n//2),.35,'rail')
for t in np.arange(4,9,.375): add(tone(520,'tick',.25),t,.05,-.4,.25)
add(noise(5,180,900)*np.minimum(np.arange(5*SR)/SR*4,1)*np.minimum((5-np.arange(5*SR)/SR)*3,1),4,.03)
# 3 dominoes
D=T.dominoes(); add(noise(.12,80,900)*np.exp(-np.arange(int(.12*SR))/SR*40),T.HIT,.8); note(T.HIT,-5,.5,'mar',0,.5,'first domino'); note(T.HIT,5,.35,'glass',0,.5,'first domino'); add(noise(.55,200,1100)*np.minimum(np.arange(int(.55*SR))/SR*3,1),9,.05)
for x,y,_,t,k,r,_ in D:
    f=hz(midi(int(24-(r-T.R_IN)*.55),50)); add(tone(f,'tick',.12)*(.6+.8*rs.rand()),t+.052+rs.rand()*.012,.0125,np.clip(x/36,-1,1)*.8,.22)
for k,r in enumerate(T.RINGS): note(T.HIT+(T.R_OUT-r)/T.WAVE+T.TAU*r/T.WAVE,2+k//2+(k%2)*2,.13+.004*k,'glass',.2*(-1)**k,.4,'ring closes')
for p in range(8): note(T.HIT+(p+.5)*T.TAU/8*T.R_OUT/T.WAVE,[-5,-3,-1,-4,-5,-2,-1,0][p],.24,'mar',0,.4,'petal')
# 4 beam and mirrors
note(T.LAST,3,.3,'glass',0,.5,'prism lever'); b=T.BEAM; add(noise(1.0,60,300)*np.linspace(0,1,SR)**3,b-1.,.17); note(b,-5,.32,'bell',0,.7,'beam'); note(b,0,.25,'bell',0,.7,'beam')
for i in range(0,48): note(T.mirror_time(i),5+[0,2,4,5,7,9,7,5][i%8]+(i//16)*1,.06,"glass",np.sin(i*2.4)*.8,.6,'mirror')
# 5 glass stages
for i,z in enumerate(T.RINGZ):
    t=21+float(np.interp(-z,-T.s5_z(ts[:2401]),ts[:2401])); 
    if t<25: note(t,14-i,.23,'glass',.6*(-1)**i,.5,'blades'); w=noise(.36,350,2400); add(w*np.hanning(len(w)),t-.18,.085,.6*(-1)**i,.4)
wd=noise(4.3,200,1300); add(wd*np.linspace(0,1,len(wd))**1.5*np.minimum(np.linspace(1,0,len(wd))*14,1),21,.06)
# 6 splash and bubbles
q=T.SPLASH; w=noise(.8,300,3800); add(w*np.exp(-np.arange(len(w))/SR*7),q,.24,0,.5); tt=np.arange(int(.5*SR))/SR; add(np.sin(T.TAU*(75*tt+22*np.exp(-tt*9)/-9*3))*np.exp(-tt*8),q,.5); note(q,0,.35,'bell',0,.6,'splash')
for i in range(26):
    t=q+.35+4*rs.rand()**1.1; d=.05+.05*rs.rand(); u=np.arange(int(d*SR))/SR; f=hz(midi(int(rs.randint(6,14)))); 
    if t<29.8: add(np.sin(T.TAU*(f*u+f*3.*u*u))*np.sin(np.pi*u/d),t,.055,rs.rand()*1.6-.8,.6)
for i,t in enumerate(np.arange(26.2,29.9,.46)): note(t,[4,7,5,9,7,10,9,12][i%8],.12,'bell',.4*(-1)**i,.7,'ink')
# 7a each ball sounds when it goes through the lowest point to the front
for i in range(T.NP):
    n=0
    while True:
        t=T.RELEASE+T.P_T[i]*(.25+.5*n); n+=1
        if t>=33.95: break
        if n%2: note(t,2+i,.105,'mar',(i-7)/9,.4,'pendulum')
# 7b net
Z,M,h=T.net_sim(); add(np.sin(T.TAU*(58*tt-14*tt*tt))*np.exp(-tt*6),h[0],.75); note(h[0],-5,.45,'mar',0,.6,'net'); note(h[0],5,.3,'glass',0,.6,'net')
c=T.NX//2; col=Z[:,T.NY//2,:]
for j in range(6,31,3):                 # the wave front reaches bead j
    a=np.where(np.abs(col[:,c+j])>.16)[0]
    if len(a): note(34+a[0]/30,3+(j-6)//3*1+2,.17,'glass',j/31*(-1)**j,.5,'wave')
for t,d in((35.4,9),(35.7,7),(36.0,10),(36.3,9),(36.6,12)): note(t,d,.12,'glass',0,.6,'wave')
# 8 back to the title: the first notes again, slower
for i,(t,d) in enumerate(((37.05,4),(37.5,5),(37.95,7),(38.4,9),(38.85,7),(39.3,10),(39.75,12))): note(t,d,.17,'glass',.4*(-1)**i,.6,'return')
for d in(-5,0,2,5,9): note(40.4,d,.20,'bell',0,.8,'title')
w=noise(3.,150,1200); add(w*np.linspace(0,1,len(w))**2*np.minimum(np.linspace(1,0,len(w))*8,1),37.3,.045)
for a,b_,d,g in((0,4,(0,2,5),.02),(4,9,(-1,2,4),.022),(9,12.6,(-3,2,5),.022),(12.6,16,(-2,1,4),.024),(16,21,(0,3,5,7),.026),(21,25,(-1,2,6),.022),(25,30,(-3,0,4),.026),(30,34,(0,2,5),.022),(34,37,(-2,1,4),.024),(37,42,(0,2,5,7),.022)): pad(a,b_,d,g,.8)
# room
n=int(2.8*SR); t=np.arange(n)/SR; ir=rs.randn(n,2)*(np.exp(-t*2.3)*np.minimum(t/.012,1))[:,None]; F=np.fft.rfftfreq(n,1/SR); ir=np.fft.irfft(np.fft.rfft(ir,axis=0)*(1/(1+(F/4200)**2))[:,None],n,axis=0); ir/=np.sqrt((ir**2).sum(0)); m=2*N+n
W=np.fft.irfft(np.fft.rfft(wet,m,axis=0)*np.fft.rfft(ir,m,axis=0),m,axis=0)[:2*N]
x=dry+.85*W; x=x[:N]+x[N:]                                     # the tail goes round to the start: a loop without a cut
x-=x.mean(0); x/=np.percentile(np.abs(x),99.95); x=np.tanh(x*.95)*.89
w=wave.open('cache/sound.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
json.dump(sorted(EV),open('cache/events.json','w')); print('notes',len(EV),'dominoes',len(D),'peak',np.abs(x).max().round(3),'rms per 3 s',[round(float(np.sqrt((x[i*3*SR:(i+1)*3*SR]**2).mean())),3) for i in range(14)],'jump at the loop',np.abs(x[0]-x[-1]).round(4))
