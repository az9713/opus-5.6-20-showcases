"""Sound of the film: synthesis only (shaped noise, sine partials). Event times come from timeline.py and canyon.py. Writes cache/sound.wav (48 kHz, 30 s)."""
import numpy as np, wave, timeline as T, canyon as K, zipl as Z
SR=48000; N=30*SR; rs=np.random.RandomState(3); mix=np.zeros((N+4*SR,2))
def noise(d,lo,hi,slow=0.):
    n=int(d*SR); F=np.fft.rfft(rs.randn(n)); f=np.maximum(np.fft.rfftfreq(n,1/SR),1); x=np.fft.irfft(F*np.exp(-(np.log(f/np.sqrt(lo*hi))/np.log(hi/lo)*1.6)**2),n); x/=x.std()+1e-9
    if slow: k=np.interp(np.arange(n)/SR,np.arange(0,d+1,1/slow),rs.rand(len(np.arange(0,d+1,1/slow)))); x*=.45+.9*k
    return x
def env(d,ks): return np.interp(np.arange(int(d*SR))/SR,*zip(*ks))
def add(x,t,g=1.,pan=0.):
    i=int(t*SR); e=min(i+len(x),len(mix)); x=x[:e-i]*g; mix[i:e]+=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)
def bed(n,lo,hi,g,ks=((0,1),(5,1)),slow=0.,wide=True):
    """noise for the whole shot n with soft ends; two different channels"""
    t=(n-1)*5-.12*(n>1); d=5.24; w=env(d,[(0,0 if n>1 else 1),(.24,1),(5.,1),(5.24,0)])*env(d,ks)
    for p in((-.8,.8) if wide else (0,)): add(noise(d,lo,hi,slow)*w,t,g,p)
def ping(f,d,ps,g,t,pan=0.): u=np.arange(int(d*SR))/SR; add(sum(a*np.sin(T.TAU*f*r*u+i)*np.exp(-u*q) for i,(r,a,q) in enumerate(ps))*np.minimum(u/.001,1),t,g,pan)
def hit(lo,hi,d,g,t,pan=0.,q=6.): u=np.arange(int(d*SR))/SR; add(noise(d,lo,hi)*np.exp(-u*q/d)*np.minimum(u/.004,1),t,g,pan)
def chirp(t,g,pan): 
    for k in range(rs.randint(2,5)): d=.09; u=np.arange(int(d*SR))/SR; f=rs.uniform(2600,3900)+900*np.sin(u/d*np.pi*rs.uniform(.7,1.6)); add(np.sin(T.TAU*np.cumsum(f)/SR)*np.sin(np.pi*u/d)**2,t+k*rs.uniform(.11,.17),g,pan)
# 1 sea, wind, steam
bed(1,45,240,.085,slow=.9); bed(1,350,2400,.040,slow=1.3); bed(1,3500,11000,.030,((0,.8),(2,1),(5,.9)),slow=4.); add(noise(5.2,55,95)*env(5.2,[(0,1),(5,1),(5.2,0)]),0,.05)
# 2 heavy cloth, falling snow, wood under load, birds of the summer valley
bed(2,70,420,.090,((0,.5),(1.2,1),(3.2,.8),(5,.7)),slow=1.6); bed(2,1200,6000,.018,((0,.3),(1.5,1),(5,.6)),slow=3.)
for t in(5.7,7.1,8.6): u=np.arange(int(.5*SR))/SR; add(sum(np.sin(T.TAU*(170+40*u)*h*u+8*np.sin(T.TAU*19*u))/h for h in(1,2,3,5))*np.sin(np.pi*u/.5)**2,t,.022,.1)
for t in(7.4,8.1,8.7,9.2,9.5): chirp(t,.016,rs.uniform(-.7,.3))
# 3 sewing machine: one stitch each second. The needle goes in at 0.74 of the stitch, the feed runs from 0.08 to 0.62
f=np.arange(300,450,.05); h=K.needle(f); low=np.where((h[1:]<=h.min()+.01)&(h[:-1]>h.min()+.01))[0]; hits=f[low+1]/30.
for t in hits: hit(35,110,.7,.55,t,.05); ping(410,.5,[(1,1,14),(2.7,.5,20),(5.3,.35,30)],.10,t,.1); hit(200,1800,.5,.10,t+.03,-.2)
for n in range(5):
    add(noise(.60,90,700,8.)*env(.60,[(0,0),(.15,1),(.45,1),(.6,0)]),10+n+.07,.10,-.1)
    for k in range(26): hit(500,3500,.05,rs.uniform(.01,.05),10+n+rs.uniform(.15,.95),rs.uniform(-.6,.3))
bed(3,120,500,.018,slow=.8)
# 4 vacuum cleaner: motor and air
u=np.arange(int(5.24*SR))/SR; ph=T.TAU*np.cumsum(118*(1+.012*np.sin(u*1.7)))/SR; m=sum(np.sin(ph*k+k*k)/k**.8 for k in(1,2,3,4,6,8,12)); add(m*env(5.24,[(0,0),(.24,1),(5,1),(5.24,0)]),14.88,.030,.2); bed(4,350,3800,.055,((0,.9),(3,1),(5,.7)),slow=.7); bed(4,60,200,.04)
for t in(15.4,16.0,16.5,17.3,18.2): chirp(t,.013,-.6)
# 5 zipper: a tooth each 17 m of slider way, and a finer ratchet; ice breaks
g=np.arange(600,750,.1); way=Z.slider(600)-Z.slider(g)
for k in range(1,200):
    i=np.searchsorted(way,k*17/6)
    if i>=len(g): break
    big=k%6==0; ping(620 if big else 1500+60*(k%3),.35,[(1,1,18),(2.4,.6,28),(4.1,.4,40)],.13 if big else .045,g[i]/30,.05)
    if big: hit(40,130,.5,.32,g[i]/30)
for t in np.sort(rs.uniform(20.1,24.8,34)): hit(rs.uniform(150,500),rs.uniform(1800,6000),rs.uniform(.06,.4),rs.uniform(.03,.17),t,rs.uniform(-.7,.7),8.)
bed(5,50,220,.06,slow=2.); bed(5,250,1500,.014,slow=1.)
# 6 match, gas, morning
bed(6,60,300,.018)
for t in rs.uniform(25,28.4,46): hit(900,6000,.03,rs.uniform(.01,.05),t,.3)
add(noise(3.5,150,900,9.)*env(3.5,[(0,.6),(1.2,1),(3.5,0)]),25,.018,.3)
l=25+T.LIT; add(noise(1.6,45,260)*env(1.6,[(0,0),(.05,1),(.5,.8),(1.05,.9),(1.6,0)]),l,.24); add(noise(1.3,300,2500)*env(1.3,[(0,0),(.06,1),(1,.7),(1.3,0)]),l,.05); add(noise(5-T.LIT+.6,900,5200,12.)*env(5-T.LIT+.6,[(0,0),(1.,1),(3.75,.8),(4.35,0)]),l,.022)
def pad(t0,t1,F,g):
    d=t1-t0; u=np.arange(int(d*SR))/SR; e=np.sin(np.pi*np.clip(u/d,0,1))**.8
    for j,f0 in enumerate(F): add(sum(np.sin(T.TAU*f0*(1+c)*h*u+rs.rand()*6)/h**1.6 for c in(-.002,.0017) for h in(1,2,3,4))*e,t0,g,(-1)**j*.5)
D=73.42; pad(0,6,[D,D*1.5,D*2.378],.012); pad(4.5,11,[D*1.189,D*1.782,D*2.997],.012); pad(9.5,16,[D,D*1.5,D*2],.010); pad(14.5,21,[D*.891*1.0,D*1.335,D*2.245],.010); pad(19.5,26.5,[D,D*1.5,D*2.378],.012); pad(26.6,31.5,[D,D*1.5,D*2,D*2.52,D*3.775],.026)
x=mix[:N]; x[-int(.35*SR):]*=np.linspace(1,0,int(.35*SR))[:,None]**1.5; x[:480]*=np.linspace(0,1,480)[:,None]; x=np.tanh(x/np.abs(x).max()*1.7)/np.tanh(1.7)*.84
w=wave.open('cache/sound.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
R=[20*np.log10(x[i*5*SR:(i+1)*5*SR].std()) for i in range(6)]; print('needle hits',hits.round(2),'peak',np.abs(x).max().round(3),'RMS dB of each shot',np.round(R,1)); assert len(hits)==5 and max(R)-min(R)<14
