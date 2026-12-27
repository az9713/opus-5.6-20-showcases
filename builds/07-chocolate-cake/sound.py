"""Quiet synthesized sound: warm chord bed, spatula, drops, piping. The prompt orders no sound; this is an addition. Writes cache/sound.wav (48 kHz stereo, 16 s)."""
import numpy as np, wave, timeline as T
SR=48000; D=16; N=D*SR; rs=np.random.RandomState(5); dry=np.zeros((N+3*SR,2)); wet=dry.copy(); hz=lambda m:440*2**((m-69)/12)
def add(x,t,g=1.,pan=0.,send=.3):
    i=int(t*SR); x=x*g; l,r=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4); s=np.stack([x*l,x*r],1); e=min(i+len(s),len(dry)); dry[i:e]+=s[:e-i]; wet[i:e]+=s[:e-i]*send
def noise(d,lo,hi):
    n=int(d*SR); f=np.fft.rfftfreq(n,1/SR); return np.fft.irfft(np.fft.rfft(rs.randn(n))*np.exp(-(np.log(np.maximum(f,1)/np.sqrt(lo*hi))/np.log(hi/lo)*1.6)**2),n)*6
def ease(n,a,b): t=np.arange(n)/SR; return np.clip(t/a,0,1)**2*np.clip((n/SR-t)/b,0,1)**2
def pad(t0,t1,ms,g):
    n=int((t1-t0+1.4)*SR); t=np.arange(n)/SR; e=ease(n,1.1,1.5)
    for j,m in enumerate(ms): add(sum(np.sin(T.TAU*hz(m)*(1+q)*h*t+rs.rand()*6)*a for q in(-.0015,.0014) for h,a in((1,1),(2,.3),(3,.12)))*e*(1+.1*np.sin(T.TAU*.2*t+j)),t0,g,(-1)**j*.45,.5)
def key(m,t,g=.12,pan=0):                         # soft felt piano
    n=int(3*SR); q=np.arange(n)/SR; x=sum(a*np.sin(T.TAU*hz(m)*h*q*(1+.0004*h*h))*np.exp(-q*(1.3+.8*h)) for h,a in((1,1),(2,.42),(3,.18),(4,.08),(5,.03))); add(x*np.clip(q/.006,0,1),t,g,pan,.6)
def drop(t,f=620,g=.16,pan=0):                    # a bubble tone that rises
    q=np.arange(int(.16*SR))/SR; add(np.sin(T.TAU*(f*q+f*2.2*q*q))*np.exp(-q*38)*np.clip(q/.002,0,1),t,g,pan,.7)
for a,b,m in((0,3,(50,57,62,66)),(3,6,(47,54,62,66)),(6,9,(43,55,59,66)),(9,12,(45,52,61,64)),(12,16,(50,57,62,69))): pad(a,b,m,.022)
for i,(t,m) in enumerate(((.1,74),(.85,69),(1.6,66),(2.35,69),(3.1,71),(3.85,69),(4.6,66),(5.35,62),(6.1,67),(6.85,71),(7.6,74),(8.35,71),(9.1,73),(9.85,69),(10.6,64),(11.35,69),(12.1,74),(12.85,78),(13.6,81),(14.35,78),(15.0,74))): key(m,t,.10,.3*(-1)**i)
add(noise(16.,90,500)*ease(16*SR,.6,.8),0,.010)                                                                      # room
add(noise(3.1,120,420)*ease(int(3.1*SR),.8,.8),0,.035); drop(2.37,420,.20,.1)                                          # flow, separation (frame 71)
n=int(3.*SR); q=np.arange(n)/SR; add(noise(3.,900,4200)*ease(n,.25,.3)*(.6+.4*np.sin(T.TAU*1.1*q)**2),3.,.022,-.2); add(noise(3.,200,900)*ease(n,.25,.3),3.,.03,.1)   # spatula
add(noise(3.,110,380)*ease(n,.6,.6),6,.025)
PT=np.random.RandomState(8); PT.uniform(-.1,.5,11); PT.uniform(1,2,11); PT=PT.uniform(.2,2.7,11)                       # same drop times as s4.py
for i,t in enumerate(PT): drop(9+t,380+60*(i%5),.085,(i-5)/6)
for a,b in((12.,13.55),(15.0,16.)): n=int((b-a)*SR); add(noise(b-a,300,1400)*ease(n,.12,.15)*(1+.4*np.sin(T.TAU*13*np.arange(n)/SR)),a,.03,-.3 if a<14 else 0)                 # piping
drop(14.0,760,.07,-.3)
n=int(1.8*SR); t=np.arange(n)/SR; ir=rs.randn(n,2)*(np.exp(-t*3.4)*np.minimum(t/.01,1))[:,None]; F=np.fft.rfftfreq(n,1/SR); ir=np.fft.irfft(np.fft.rfft(ir,axis=0)*(1/(1+(F/3600)**2))[:,None],n,axis=0); ir/=np.sqrt((ir**2).sum(0)); m=len(dry)+n
x=(dry+.8*np.fft.irfft(np.fft.rfft(wet,m,axis=0)*np.fft.rfft(ir,m,axis=0),m,axis=0)[:len(dry)])[:N]; x-=x.mean(0); x/=np.abs(x).max(); x*=.55; e=np.ones(N); e[-int(.7*SR):]=np.linspace(1,0,int(.7*SR))**1.5; e[:480]=np.linspace(0,1,480); x*=e[:,None]
w=wave.open('cache/sound.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close(); print('rms per s',[round(float(np.sqrt((x[i*SR:(i+1)*SR]**2).mean())),3) for i in range(D)])
