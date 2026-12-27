# python tools/sound.py -> soundtrack.wav (180 s, 48 kHz, stereo). Every sound is calculated here. The times come from src/events.json (tools/events.mjs).
import json, wave, os, numpy as np
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); J=json.load(open(os.path.join(R,'src/events.json'))); DUR=J['dur']; SR=48000; N=int(DUR*SR); rs=np.random.RandomState(11); tt=np.arange(N)/SR
bus={k:np.zeros((2,N+SR*6)) for k in ('amb','fx','ui')}; send=np.zeros((2,N+SR*6)); LOG=[]
def put(b,t,x,g=1,pan=0,rev=.2,name=None):
    i=int(round(t*SR)); n=min(len(x),N+SR*6-i); l=np.sqrt((1-pan)/2)*1.41*g; r=np.sqrt((1+pan)/2)*1.41*g
    for c,q in ((0,l),(1,r)): bus[b][c,i:i+n]+=x[:n]*q; send[c,i:i+n]+=x[:n]*q*rev
    if name: LOG.append((name,t))
T=lambda d: np.arange(int(d*SR))/SR
def filt(x,lo=None,hi=None,o=2):
    X=np.fft.rfft(x,len(x)+4096); f=np.fft.rfftfreq(len(x)+4096,1/SR)
    if hi: X=X/np.sqrt(1+(f/hi)**(2*o))
    if lo: X=X*np.sqrt((f/lo)**(2*o)/(1+(f/lo)**(2*o)))
    return np.fft.irfft(X)[:len(x)]
nz=lambda d: rs.randn(int(d*SR))
env=lambda t,d,a,r: np.minimum(1,t/a)*np.clip((d-t)/r,0,1)
sweep=lambda d,f0,f1,p=1: np.sin(2*np.pi*np.cumsum(f0+(f1-f0)*(T(d)/d)**p)/SR)
def ring(d,parts,dec): t=T(d); return sum(a*np.sin(2*np.pi*f*t+rs.rand()*6)*np.exp(-t*dec*(1+f/3000)) for f,a in parts)*np.minimum(1,t*2000)
# ---- time: 1 = the fight moves, 0 = time stands still. The world becomes quiet and dull in the stop
keys=[(0,1)];
for a,b in zip(J['stop'],J['go']): keys+=[(a-.02,1),(a+.10,0),(b-.35,0),(b+.05,1)]
o0=168; keys+=[(o0-.02,1),(o0+.1,0),(o0+7.2,0),(o0+7.65,1),(DUR,1)]; play=np.interp(tt,*zip(*keys))
# ---- the swamp: wind, fires, night animals, low drone
for c in (0,1):
    w=filt(rs.randn(N),90,520,1)*(.55+.45*np.sin(2*np.pi*.071*tt+c*1.3)*np.sin(2*np.pi*.023*tt+c)); h=filt(rs.randn(N),1500,6000,1)*.10*(.6+.4*np.sin(2*np.pi*.11*tt+c*2)); bed=(w+h)*.060
    fire=filt(rs.randn(N),60,420,1)*(.5+.5*filt(rs.randn(N),None,7,1)/.017*.3)*.030; cr=np.zeros(N); k=rs.randint(0,N-1,int(DUR*15)); cr[k]=rs.randn(len(k))*rs.rand(len(k))**3; cr=filt(np.convolve(cr,np.exp(-np.arange(500)/70)*rs.randn(500),'full')[:N],900,9000,1)*.30
    x=bed+fire+cr; bus['amb'][c,:N]+=x*play+filt(x,None,260,2)*(1-play)*.75
for i in range(150):  # crickets in groups, two frogs
    t0=rs.rand()*(DUR-2); 
    if play[int(t0*SR)]<.5: continue
    f=3900+900*rs.rand(); d=.35+.4*rs.rand(); t=T(d); put('amb',t0,np.sin(2*np.pi*f*t)*(np.sin(2*np.pi*(26+6*rs.rand())*t)>.2)*np.hanning(len(t)),.006,rs.rand()*1.6-.8,.5)
for i in range(26):
    t0=rs.rand()*(DUR-2)
    if play[int(t0*SR)]<.5: continue
    t=T(.28); f=105+40*rs.rand(); put('amb',t0,filt(np.sign(np.sin(2*np.pi*f*t))*(.5+.5*np.sin(2*np.pi*33*t)),180,900)*np.hanning(len(t)),.045,rs.rand()*1.4-.7,.6)
sw=lambda f,p: .5+.5*np.sin(2*np.pi*f*tt+p)
for f,g,p in ((36.7,1,0),(36.95,.9,1),(55.0,.55,2),(55.3,.5,3),(73.4,.30,4),(77.8,.16,5),(110.2,.10,1),(116.5,.07,2)):
    x=np.sin(2*np.pi*f*tt+p*2+.8*np.sin(2*np.pi*.05*tt+p))*(.35+.65*sw(.017+.009*p,p)); [bus['amb'].__getitem__(c).__setitem__(slice(0,N),bus['amb'][c,:N]+x*g*.052*(1+.15*(c*2-1)*np.sin(p))*(.55+.45*play)) for c in (0,1)]
v=filt(rs.randn(N),215,235,3)*.5+filt(rs.randn(N),322,345,3)*.35; [bus['amb'].__setitem__((c,slice(0,N)),bus['amb'][c,:N]+v*.05*sw(.037,c)*play) for c in (0,1)]
# ---- the fight
def slam(t0,g=1):
    t=T(1.6); put('fx',t0,np.sin(2*np.pi*(34*t+26*(1-np.exp(-t*9))/9*2.2))*np.exp(-t*3.6)*np.minimum(1,t*700),1.0*g,0,.35,'slam'); put('fx',t0,filt(nz(1.2),50,700,1)*np.exp(-T(1.2)*7),.75*g,-.1,.4); put('fx',t0+.004,ring(1.8,((212,.7),(347,.6),(561,.5),(893,.35),(1410,.25),(2230,.12)),2.6),.13*g,-.2,.6); put('fx',t0+.02,filt(nz(1.4),900,6000,1)*np.exp(-T(1.4)*3.4),.07*g,.2,.4)
    for i in range(24): put('fx',t0+.06+1.1*rs.rand()**1.5,filt(nz(.05),300,2600)*np.exp(-T(.05)*80),.10*g*rs.rand(),rs.rand()*1.4-.7,.2)
def cut(t0):
    put('fx',t0-.10,filt(nz(.30),1800,9000)*np.hanning(int(.30*SR))**2,.26,.2,.3); put('fx',t0,filt(nz(.42),500,5200)*np.exp(-T(.42)*9)*(.6+.4*np.sign(np.sin(2*np.pi*61*T(.42)))),.34,.15,.35,'cut'); put('fx',t0,ring(1.3,((1870,.5),(2790,.45),(4420,.3),(6130,.18)),4.2),.070,.2,.6); put('fx',t0,np.sin(2*np.pi*70*T(.3))*np.exp(-T(.3)*14),.5,0,.2)
    d=1.5; t=T(d); f=np.interp(t,[0,.2,.8,1.5],[150,190,128,92])*(1+.02*np.sin(2*np.pi*5.3*t)); s=np.cumsum(f)/SR; x=sum(np.sin(2*np.pi*h*s+h)/h**.8 for h in range(1,14)); x=filt(x+filt(nz(d),300,2400)*1.0,240,1300)*env(t,d,.12,.9); put('fx',t0+.12,x,.085,0,1.0)
for h in J['hits']:
    if h['kind']=='slam': slam(h['t'],.9)
    elif h['kind']=='cut': cut(h['t'])
    elif h['kind']=='drag': d=h['d']+.25; t=T(d); put('fx',h['t'],filt(nz(d),180,2600,1)*(.6+.4*filt(nz(d),None,24,1)/.035*.4)*env(t,d,.04,.22),.17,-.1,.3,'drag'); put('fx',h['t'],filt(ring(d,((330,.6),(517,.5),(871,.4),(1490,.3),(2350,.2)),.4)*(1+.7*np.sin(2*np.pi*47*t)),200,None)*env(t,d,.04,.2),.045,.1,.4)
for t0,v in J['whoosh']: g=min(1,v/28); d=.75-.3*g; t=T(d); x=filt(nz(d),90,300+900*g,1)*np.sin(np.pi*(t/d)**.8)**2; put('fx',max(0,t0-d*.55),x,.55*g+.10,-.2+.4*rs.rand(),.3)
for t0 in J['steps']: put('fx',t0,filt(nz(.16),70,700)*np.exp(-T(.16)*30),.20,-.1,.2,'step'); put('fx',t0+.015,filt(nz(.14),1200,6000)*np.exp(-T(.14)*26),.035,-.1,.2); put('fx',t0+.03,ring(.25,((2350,.4),(3710,.3),(5230,.2)),16),.022,-.1,.3)
for t0 in (1.2,3.2,5.2): put('fx',t0,np.sin(2*np.pi*(38*T(.8)))*np.exp(-T(.8)*6)*np.minimum(1,T(.8)*200),.55,.1,.4); [put('fx',t0+.15*rs.rand()+i*.09,ring(.4,((980+300*rs.rand(),.5),(1930,.3)),12),.018,rs.rand()-.5,.5) for i in range(5)]
# ---- time stops, time goes on
for t0 in J['stop']+[o0]:
    put('ui',t0,np.sin(2*np.pi*(95*T(1.1)*np.exp(-T(1.1)*1.6)+28*T(1.1)))*np.exp(-T(1.1)*3.2)*np.minimum(1,T(1.1)*500),.50,0,.4,'stop'); d=.38; put('ui',max(0,t0-d),filt(nz(d),300,3500,1)*(T(d)/d)**3,.16,0,.2); put('ui',t0,ring(3.2,((880,.3),(1318.5,.25),(1760,.2),(2637,.12)),.9),.020,0,.9)
for t0 in J['go']+[o0+7.6]: d=.45; t=T(d); put('ui',t0-d,filt(nz(d),200,2600,1)*(t/d)**2,.15,0,.3); put('ui',t0,np.sin(2*np.pi*52*T(.4))*np.exp(-T(.4)*9)*np.minimum(1,T(.4)*400),.42,0,.3,'go')
# ---- labels, slider, number, last list
tick=lambda t0,f,g,p=0,n=None: put('ui',t0,(np.sin(2*np.pi*f*T(.12))+.4*np.sin(2*np.pi*f*2.76*T(.12)))*np.exp(-T(.12)*55)*np.minimum(1,T(.12)*3000),g,p,.35,n)
for t0 in J['term']: tick(t0,620,.10,-.4,'term'); tick(t0+.14,930,.13,-.4); tick(t0+.28,740,.08,-.4)
for t0 in J['num']: tick(t0,1240,.11,-.4,'number'); tick(t0+.09,1660,.08,-.4)
for P in J['slide']:
    a=np.array(P); t0=a[0,0]; n=int((a[-1,0]-t0)*SR); q=np.arange(n)/SR+t0; pos=np.interp(q,a[:,0],a[:,1]); sp=np.abs(np.gradient(pos)*SR); sp=np.minimum(1,np.convolve(sp,np.ones(2400)/2400,'same')/.45); x=filt(rs.randn(n),500,2200,1)*sp**1.2*.050+np.sin(2*np.pi*np.cumsum(230+260*pos)/SR)*sp**1.5*.020; i=int(t0*SR)
    for c in (0,1): g=np.sqrt(np.clip(pos if c else 1-pos,.12,1)); bus['ui'][c,i:i+n]+=x*g; send[c,i:i+n]+=x*g*.25
for i,t0 in enumerate(J['build']): f=196*2**([0,2,3,5,7,8,10,12,14,15][i]/12); put('ui',t0,ring(1.6,((f,.6),(f*2,.35),(f*3.01,.18),(f*4.2,.08)),2.6),.12,-.3,.6,'build'); put('ui',t0,np.sin(2*np.pi*60*T(.25))*np.exp(-T(.25)*18),.30,0,.2)
t=T(3.2); put('ui',178.3-7.6+0,filt(nz(3.2),40,160)*(t/3.2)**2*env(t,3.2,.1,.05),.0,0,.0)
put('fx',178.75,sum(np.sin(2*np.pi*f*T(3.5)+i)*np.exp(-T(3.5)*.9) for i,f in enumerate((36.7,55,73.4,110,146.8))),.15,0,.8,'end')
# ---- does each event start with a rise of its bus?
m=(bus['fx']+bus['ui']).mean(0)[:N]; e=np.sqrt(np.convolve(m**2,np.ones(240)/240,'same')); bad=[(n,t) for n,t in LOG if t<DUR-.2 and e[int(t*SR):int((t+.14)*SR)].max()<.004]
print('events',len(LOG),'without a clear start',bad)
L=int(2.4*SR); t=np.arange(L)/SR; ir=np.stack([filt(rs.randn(L),130,3800,1)*np.exp(-t*2.7) for _ in (0,1)]); ir/=np.sqrt((ir**2).sum(1,keepdims=True)); n=send.shape[1]+L; wet=np.stack([np.fft.irfft(np.fft.rfft(send[c],n)*np.fft.rfft(ir[c],n))[:N] for c in (0,1)])
y=bus['amb'][:,:N]*1.0+bus['fx'][:,:N]+bus['ui'][:,:N]*.9+wet*.6; y=np.stack([filt(c,26,None) for c in y]); y*=np.interp(tt,[0,.9,179.2,180],[0,1,1,0])
db=lambda x: 20*np.log10(np.sqrt((x**2).mean())+1e-9); k=10**((-19-db(y))/20); y=np.tanh(y*k*1.1)*.86; print('rms dB %.1f peak dB %.1f'%(db(y),20*np.log10(abs(y).max())),'bad values',int((~np.isfinite(y)).sum()),'clipped',int((abs(y)>.855).sum()))
print('rms of play / stop (dB): %.1f / %.1f'%(db(y[:,play>.9]),db(y[:,play<.1])))
w=wave.open(os.path.join(R,'soundtrack.wav'),'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y.T*32767).astype('<i2').tobytes()); w.close()
