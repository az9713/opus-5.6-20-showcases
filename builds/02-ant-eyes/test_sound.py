"""Sound test: the loudest onsets must be at the event times of timeline.py; the track must not repeat."""
import wave,numpy as np,timeline as T
w=wave.open('cache/sound.wav'); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype(float)/32768; assert len(x)==55*sr and np.abs(x).max()<1; m=x.mean(1)
e=np.sqrt(np.convolve(m**2,np.ones(480)/480,'same'))[::48]                    # 1 ms steps, 10 ms window
for n,t in(('shoe',T.IMPACT/30),('phone',T.IMPACT2/30)):
    a=int((t-.4)*1000); s=e[a:a+800]; d=s[30:]-s[:-30]; o=(a+30+int(d.argmax()))/1000; print(n,'event %.3f s, steepest onset %.3f s'%(t,o)); assert abs(o-t)<.07
b=e[:len(e)//100*100].reshape(-1,100).mean(1); b=b-b.mean(); r=np.correlate(b,b,'full')[len(b):]/(b@b); k=20+int(r[20:300].argmax()); print('largest self-similarity %.2f at %.1f s'%(r[k],(k+1)/10)); assert r[k]<.8
q=[float(np.sqrt((m[i*sr:(i+1)*sr]**2).mean())) for i in range(55)]; print('quietest second %.4f'%min(q[:54])); assert min(q[:54])>.002
