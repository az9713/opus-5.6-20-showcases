"""Sound: synthesis only, from the event times of timeline.py and a_rain.py. Writes cache/sound.wav (48 kHz, 55 s)."""
import numpy as np, wave, re, timeline as T
SR=48000; D=55; N=D*SR; rs=np.random.RandomState(3); dry=np.zeros((N+6*SR,2)); wet=np.zeros_like(dry); EV=[]; tt=np.arange(N)/SR
HITS=eval(re.search(r'HITS=(\[.*\])',open('a_rain.py').read()).group(1))
def add(x,t,g=1.,pan=0.,send=.2):
    i=int(max(t,0)*SR); x=x*g; l,r=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4); s=np.stack([x*l,x*r],1); e=min(i+len(s),len(dry)); dry[i:e]+=s[:e-i]; wet[i:e]+=s[:e-i]*send
def noise(d,lo,hi):
    n=int(d*SR); F=np.fft.rfft(rs.randn(n)); f=np.fft.rfftfreq(n,1/SR); x=np.fft.irfft(F*np.exp(-(np.log(np.maximum(f,1)/np.sqrt(lo*hi))/np.log(hi/lo)*1.6)**2),n); return x/x.std()*.25
env=lambda x,ks: np.interp(np.arange(len(x))/SR,*zip(*ks))
def tap(t,g,f=2600,pan=0.,send=.15): d=.035; u=np.arange(int(d*SR))/SR; add((np.sin(T.TAU*f*u)*.5+rs.randn(len(u))*.5)*np.exp(-u*170),t,g,pan,send)
def steps(t0,t1,rate,g,f=2400,send=.15):
    t=t0
    while t<t1-.03: 
        for k in range(3): tap(t+rs.uniform(0,.022),g*rs.uniform(.4,1),f*rs.uniform(.7,1.4),rs.uniform(-.5,.5),send)
        t+=.5/rate*rs.uniform(.92,1.08)
    EV.append(('steps',t0,t1,rate))
def tone(f,d,a=.01,q=3.,h=((1,1),(2,.3),(3,.12))): u=np.arange(int(d*SR))/SR; return sum(g*np.sin(T.TAU*f*k*u) for k,g in h)*np.minimum(u/a,1)*np.exp(-u*q)*np.minimum((d-u)/.05,1)
def pad(t0,t1,fs,g,a=1.2):
    u=np.arange(int((t1-t0+1.5)*SR))/SR; e=np.minimum(u/a,1)*np.minimum((t1-t0+1.5-u)/1.5,1); e=e*e*(3-2*e)
    for j,f in enumerate(fs): add(sum(np.sin(T.TAU*f*(1+q)*k*u+rs.rand()*6)*w for q in(-.002,.0017) for k,w in((1,1),(2,.3),(3,.12)))*e*(1+.15*np.sin(T.TAU*.17*u+j)),t0,g,(-1)**j*.45,.5)
# score: a low, slow bed
for a,b,f,g in((0,5,(73.4,110,146.8,220),.020),(5,9,(73.4,98,146.8),.020),(9,18,(98,146.8,196,293.7,440),.017),(18,27,(110,164.8,220,277.2),.017),(27,29.2,(82.4,123.5,164.8),.018),(29.6,36,(61.7,92.5,185),.018),(36,40,(55,82.4,87.3),.022),(40,46,(55,82.4,164.8,196),.017),(46,51,(73.4,110,174.6,220),.020),(51,54.2,(73.4,110,146.8,185,220,293.7),.021)): pad(a,b,f,g)
for t,f in((9.05,587),(10.6,440),(12.1,659),(14.05,587),(15.4,740),(16.6,880),(18.05,554),(20.,659),(22.1,440),(24.6,554),(46.6,349),(48.4,440),(50.2,523),(51.6,587),(52.6,740),(53.4,880)): add(tone(f,2.6,.02,1.9),t,.035,rs.uniform(-.5,.5),.9)
# 1 the nest: fibres creak, mandibles click
x=noise(5,120,900); add(x*env(x,[(0,.2),(2,.5),(5,.4)]),0,.10); 
for t in np.r_[rs.uniform(.3,4.8,26)]: y=noise(.09,900,5200); add(y*np.hanning(len(y)),t,rs.uniform(.03,.10),rs.uniform(-.8,.8),.3)
for t,g in((1.,.10),(1.35,.08),(2.85,.22),(3.18,.26),(3.7,.14),(3.86,.12)): tap(t,g*2.2,1500,rs.uniform(-.2,.2),.4); tap(t+.006,g*1.5,3100)
# 2 the run: fast steps in a tunnel, air
steps(5,9,8.5,.20,1500,.55); x=noise(4.4,90,700); add(x*env(x,[(0,.2),(1,.7),(3.4,1.2),(4.4,0)]),5,.55,0,.4); x=noise(1.6,300,4200); add(x*env(x,[(0,0),(1.15,1),(1.6,0)]),7.8,.35,0,.5)
# 3 grass: wind, insects far away
x=noise(18.6,260,1900); add(x*(.45+.35*np.sin(T.TAU*.13*np.arange(len(x))/SR)+.2*np.sin(T.TAU*.31*np.arange(len(x))/SR+1))*env(x,[(0,.6),(.6,1),(9,1),(10,.5),(18,.5),(18.6,0)]),8.6,.17,-.2); x=noise(18.6,700,3800); add(x*(.4+.4*np.sin(T.TAU*.09*np.arange(len(x))/SR+2))*env(x,[(0,.3),(1,1),(9,1),(10,.4),(18,.3),(18.6,0)]),8.6,.07,.4)
u=np.arange(int(8.8*SR))/SR; add(np.sin(T.TAU*4350*u)*(np.sin(T.TAU*21*u)>.1)*(np.sin(T.TAU*.55*u)>.2)*env(u,[(0,0),(.5,1),(8,1),(8.8,0)]),9.1,.010,.7,.6)
steps(9,14,2.1,.075); steps(14,18,2.4,.06,1900); steps(18,27,1.6,.05,2600)
# 4 cutting: wet cuts, the piece falls
for t in np.sort(rs.uniform(18.5,26.9,46)): y=noise(.07,300,1900); add(y*np.hanning(len(y))**.6,t,.16 if t>23 else .07,rs.uniform(-.4,.6),.15); tap(t+.05,.05,1300)
for t,g in((24.85,.5),(25.05,.22)): add(tone(170,.22,.002,24),t,g*.5,-.1,.2); EV.append(('piece falls',t))
# 5 the human: far step, the shoe, the phone
def thud(t,g,f=44.):
    u=np.arange(int(2.6*SR))/SR; add(np.sin(T.TAU*(f*u+f*.9*(1-np.exp(-u*16))/16*2))*np.exp(-u*3.6)*np.minimum(u/.003,1),t,g,0,.35); y=noise(.6,50,420); add(y*np.exp(-np.arange(len(y))/SR*9),t,g*1.6,0,.5); y=noise(.3,700,5200); add(y*np.exp(-np.arange(len(y))/SR*24),t,g*.55,0,.4); EV.append(('thud',round(t,3)))
thud(826/30,.22); x=noise(2.0,60,500); add(x*env(x,[(0,0),(1.2,.4),(1.78,1.5),(1.86,.1),(2,0)]),T.IMPACT/30-1.82,.8,-.35,.2); thud(T.IMPACT/30,1.25)
for t in T.IMPACT/30+rs.gamma(2.,.17,90): tap(t,rs.uniform(.05,.22),rs.uniform(900,3600),rs.uniform(-.9,.9),.3)
x=noise(2.6,200,2600); add(x*env(x,[(0,0),(.08,1),(.6,.5),(2.6,0)]),T.IMPACT/30,.26,-.3,.4)
t=T.IMPACT2/30; thud(t,.42,70.); [add(tone(f,.9,.001,q,((1,1),(2.7,.4))),t,g,.1,.3) for f,q,g in((910,14,.13),(1730,22,.08),(240,11,.22))]; [tap(t+d,.2*g,1500,.1) for d,g in((.18,1),(.31,.6),(.40,.35))]; [add(tone(f,.7,.004,7),t+.62+i*.13,.05,.1,.5) for i,f in enumerate((988,1318))]
steps(32.2,36,2.,.05)
# 6 dust wind, then rain
x=noise(6.6,150,1500); k=np.arange(len(x))/SR; add(x*(.7+.3*np.sin(T.TAU*.43*k)+.2*np.sin(T.TAU*1.1*k))*env(x,[(0,0),(1.2,1),(3.6,1.05),(5.2,.25),(6.6,0)]),35.6,.62,-.2,.25); x=noise(5,1800,8000); add(x*env(x,[(0,0),(1.2,1),(3.4,.9),(5,0)]),35.8,.13,.4)
for f0,w in((310,.03),(465,.02)): u=np.arange(int(4.4*SR))/SR; add(np.sin(T.TAU*np.cumsum(f0*(1+.10*np.sin(T.TAU*.37*u)+.05*np.sin(T.TAU*.9*u)))/SR)*env(u,[(0,0),(1.4,1),(3.2,.8),(4.4,0)]),35.8,w,.2,.6)
x=noise(6.9,900,9000); add(x*env(x,[(0,0),(.9,.5),(3,1),(6.2,1),(6.9,0)]),39.5,.17,.1); x=noise(6.9,200,1200); add(x*env(x,[(0,0),(.9,.5),(3,1),(6.2,1),(6.9,0)]),39.5,.15,-.1)
for t in 39.9+rs.beta(2,1.3,620)*6.1: f=rs.uniform(700,2600); d=.05; u=np.arange(int(d*SR))/SR; add(np.sin(T.TAU*(f*u+f*4*u*u))*np.exp(-u*80)*np.minimum(u/.001,1),t,rs.uniform(.006,.03),rs.uniform(-1,1),.3)
for x_,y_,fr,s in HITS:                                      # a large drop at each crown
    t=fr/30; g=.55*(20/max(y_-2-(fr-1200)/30*2.4,8)); pan=float(np.clip(x_/16,-.9,.9)); u=np.arange(int(.9*SR))/SR; add(np.sin(T.TAU*(78*u+30*(1-np.exp(-u*20))/20*3))*np.exp(-u*8),t,g*.75,pan,.3); y=noise(.5,350,4200); add(y*np.exp(-np.arange(len(y))/SR*11),t,g*.75,pan,.4); f=rs.uniform(380,620); u=np.arange(int(.12*SR))/SR; add(np.sin(T.TAU*(f*u+f*5*u*u))*np.sin(np.pi*u/.12),t+.26,g*.22,pan,.4); EV.append(('drop',round(t,3)))
# 7 home: heart, close steps, larvae, the eye
x=noise(9,50,300); add(x*env(x,[(0,.3),(1,1),(7.6,.8),(9,0)]),46,.20,0,.4); steps(46,50.6,2.4,.07,1300,.6)
for t in np.arange(46.4,54.2,1.02): 
    for d,g in((0,.42),(.26,.27)): add(tone(52,.5,.006,11),t+d,g,0,.2)
for t in np.sort(rs.uniform(49,53.4,30)): y=noise(.11,250,1500); add(y*np.hanning(len(y)),t,rs.uniform(.03,.10),rs.uniform(-.7,.7),.5)
x=noise(3.8,80,900); add(x*env(x,[(0,0),(2.9,1.),(3.5,.3),(3.8,0)]),51,.24,0,.6)
n=int(2.2*SR); t=np.arange(n)/SR; ir=rs.randn(n,2)*(np.exp(-t*3.)*np.minimum(t/.01,1))[:,None]; F=np.fft.rfftfreq(n,1/SR); ir=np.fft.irfft(np.fft.rfft(ir,axis=0)*(1/(1+(F/4500)**2))[:,None],n,axis=0); ir/=np.sqrt((ir**2).sum(0)); m=len(dry)+n; W=np.fft.irfft(np.fft.rfft(wet,m,axis=0)*np.fft.rfft(ir,m,axis=0),m,axis=0)[:N]
x=dry[:N]+.8*W; x-=x.mean(0); x/=np.percentile(np.abs(x),99.7); x=np.tanh(x*.9)*.86; x*=np.minimum(np.minimum(tt/.15,1),np.clip((D-tt)/.7,0,1))[:,None]
w=wave.open('cache/sound.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close(); print('events',len(EV),'peak',np.abs(x).max().round(3),'rms per 3 s',[round(float(np.sqrt((x[i*3*SR:(i+1)*3*SR]**2).mean())),3) for i in range(18)])
