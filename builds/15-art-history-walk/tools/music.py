"""python tools/music.py : six pieces of music and the sea from a synthesizer (own notes, own sounds, no samples).
Writes godot/baked/music_<n>.ogg (loops) and tools/.wav/<n>.npy (for the film). music.film(marks, seconds, file) mixes the sound of the film."""
import numpy as np, random, subprocess, os, wave
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); TMP = os.path.join(HERE, '.wav'); OUT = os.path.join(HERE, '..', 'godot', 'baked')
TEMPO = [(66, 6, 12), (54, 4, 12), (50, 4, 16), (138, 4, 32), (126, 6, 16), (112, 3, 48)]  # beats per minute, beats in a bar, bars in the loop
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def bar(k, n):  # notes: beat, instrument, midi note, length in beats, volume
    R = random.Random(k * 1000 + n + 1); o = []; add = lambda *a: o.append(a); pick = R.choice; r = R.random; ri = lambda a: int(r() * a); cl = lambda a, b, x: max(a, min(b, x))
    if k == 0:
        C = [[37, 44, 53, 56, 60, 63], [42, 49, 53, 58, 61, 65], [39, 46, 54, 56, 61, 66], [44, 51, 54, 58, 60, 65]][n % 4]
        for i, c in enumerate([0, 1, 2, 3, 4, 5, 4, 3, 5, 4, 3, 2]): add(i * .5, 'piano', C[c] + (12 if i > 5 and i % 3 == 2 else 0), 2.4, .16 + .05 * r() if i else .30)
        if n % 2:
            P = [65, 68, 70, 73, 75, 77, 80]; q = 2 + ri(3)
            for t, d in [(.5, 1.4), (2, .9), (3, 1.9), (5, .9)]: q = cl(0, 6, q + pick([-2, -1, 1, 1, 2])); add(t, 'flute', P[q], d, .15)
    if k == 1:
        S = [50, 51, 55, 57, 60, 62, 63, 67, 69, 72, 74]; q = 3 + ri(5); add(0, 'koto', S[n * 3 % 4], 3, .40); t = .75 if r() < .5 else .5
        while t < 3.6:
            q = cl(1, 10, q + pick([-2, -1, -1, 1, 1, 2])); add(t, 'koto', S[q], 2.4, .22 + .1 * r())
            if r() < .16:
                for i in range(1, 6): add(t + i * .16 * (1 - i * .07), 'koto', S[q], 1, .18 - i * .02)
            t += pick([.5, .5, .75, 1, 1.25])
        if n % 2 == 0: add(0, 'drum', 38, 1.2, .5)
        if n % 4 == 3:
            for i in range(7): add(2 + i * .42 * .86 ** i, 'wood', 84, .1, .12 + .03 * i)
        if n % 3 == 1: add(.5, 'breath', pick([67, 69, 74]), 2.8, .16)
    if k == 2:
        C = [[38, 50, 57, 62, 65], [43, 50, 55, 58, 62], [45, 49, 52, 57, 64], [38, 50, 53, 57, 62], [34, 46, 53, 58, 62], [43, 46, 50, 58, 67], [45, 50, 52, 57, 62], [45, 49, 52, 57, 61]][n % 8]
        for m in C[:3]: add(0, 'organ', m, 4.1, .085)
        for i, c in enumerate([0, 2, 3, 4, 3, 2, 4, 3]): add(i * .5 + (.01 * r() if i else 0), 'lute', C[c], 2, .20 if i else .32)
        if n % 2: add(1, 'viol', C[4] + 12, 1.4, .10); add(2.5, 'viol', C[3] + 12, 1.3, .10)
    if k == 3:
        b, q = [(41, [57, 60, 62, 65]), (38, [54, 60, 62, 66]), (43, [53, 59, 62, 65]), (36, [52, 58, 60, 64]), (41, [57, 60, 62, 65]), (46, [58, 62, 65, 67]), (43, [53, 59, 62, 65]), (36, [52, 58, 62, 64])][n % 8]; sw = .66
        for i, c in enumerate([0, 4, 7, 9 + n % 2]): add(i, 'bass', b + (pick([9, 10, 11]) if i == 3 else c), .85, .42)
        for i in range(4):
            add(i, 'brush', 60, .16, .17 if i % 2 else .08)
            if i % 2: add(i + sw, 'brush', 60, .08, .08)
        for t in pick([[sw, 2 + sw], [1, 2 + sw], [sw, 1 + sw, 3]]):
            for m in q: add(t, 'brass', m, .22, .065)
        if n % 4 != 3:
            P = [65, 67, 68, 69, 72, 74, 77, 79, 81]; c = 2 + ri(5)
            for t in pick([[0, sw, 1, 1 + sw, 2 + sw], [sw, 1 + sw, 2, 2 + sw, 3], [1, 1 + sw, 2, 3 + sw]]): c = cl(0, 8, c + pick([-2, -1, 1, 1, 2])); add(t, 'clar', P[c], .42, .15)
    if k == 4:
        P = [64, 66, 71, 73, 74, 66, 64, 73, 71, 66, 74, 73]
        for i in range(12): add(i * .5, 'mar', P[i], .5, .20); add(i * .5, 'mar', P[(i + n // 4) % 12] + (12 if n % 16 > 7 else 0), .5, .15)
        for i in range(4): add(i * 1.5, 'pulse', [40, 40, 45, 38][n // 4 % 4], .5, .26)
        if n % 4 == 0: add(0, 'organ', 52, 6, .05)
    if k == 5:
        b = [48, 43, 41, 43][n % 4]; add(0, 'tuba', b - (12 if n % 2 else 0), .55, .42)
        for i in (1, 2):
            for m in (b + 12, b + 16 + (r() < .2), b + 19): add(i, 'toy', m, .25, .10)
        P = [72, 74, 76, 77, 79, 81, 83, 84]; q = ri(8)
        for t in pick([[0, 1, 2], [0, .5, 1, 2], [0, 1.5, 2, 2.5]]): q = cl(0, 7, q + pick([-2, -1, 1, 2, 3])); add(t, 'toy', P[q] + (r() < .14), .5, .20)
        for i in range(12):
            if r() < .28: add(i / 4, 'click', 70 + r() * 20, .03, .16)
        if n % 8 == 7: add(2.75, 'bell', 88, 1.2, .16)
        if n % 8 == 3: add(1, 'cuck', 79, .35, .2); add(1.6, 'cuck', 75, .6, .2)
        if n % 12 == 9: add(0, 'slide', 60, 1.4, .13)
    return o
NR = np.random.default_rng(5); NOISE = NR.uniform(-1, 1, SR * 8)
def filt(x, lo, hi):  # band-pass with soft edges, in the frequency domain
    X = np.fft.rfft(x, len(x) + 2048); f = np.fft.rfftfreq(len(x) + 2048, 1 / SR); g = 1 / np.sqrt(1 + (f / hi) ** 4)
    if lo: g = g * (f / lo) ** 2 / np.sqrt(1 + (f / lo) ** 4)
    return np.fft.irfft(X * g)[:len(x)]
def note(i, m, d, v):
    f = hz(m); n = int((d + .7) * SR); t = np.arange(n) / SR
    def wv(ty, ph): return np.sin(ph) if ty == 'sine' else 2 / np.pi * np.arcsin(np.sin(ph)) if ty == 'tri' else sum(np.sin(ph * h) / h * (1 if ty == 'saw' else h % 2 * 1.6) for h in range(1, int(min(16, SR * .4 / f)))) * .6
    def A(ty, ff, dd, vv, at=.004): return wv(ty, 2 * np.pi * ff * t) * vv * np.minimum(t / at, 1) * np.exp(-np.maximum(t - at, 0) * np.log(max(vv, 2e-4) / 1e-4) / max(dd, .01)) * (t < dd * 1.05)
    def env(at, rel): return np.clip(t / at, 0, 1) * np.clip((d + rel - t) / rel, 0, 1) * (1 - .2 * np.clip(t / max(d, .01), 0, 1))
    def S(ty, ff, vv, at, rel, vib=0, rate=5.3): return wv(ty, 2 * np.pi * ff * t + vib * np.sin(2 * np.pi * rate * t) * np.minimum(t * 3, 1)) * vv * env(at, rel)
    def N(dd, lo, hi, vv): s = NR.integers(0, SR * 2); q = min(n, int(dd * SR) + 1); x = np.zeros(n); x[:q] = NOISE[s:s + q] * np.minimum(t[:q] / min(.008, dd * .3), 1) * np.exp(-t[:q] * 7 / dd); return filt(x, lo, hi) * vv
    if i == 'piano': return A('sine', f, d, v) + A('sine', f * 2, d * .6, v * .35) + A('sine', f * 3.01, d * .35, v * .14) + A('tri', f, d * .25, v * .2)
    if i == 'flute': return S('sine', f, v, .09, .18, .05) + S('sine', f * 2, v * .16, .1, .14) + N(d, f * 1.6, f * 2.6, v * .3)
    if i == 'koto': b = 1 + .016 * np.exp(-t * 30); ph = 2 * np.pi * f * np.cumsum(b) / SR; e = np.minimum(t / .002, 1) * np.exp(-t * 7 / d); return v * e * (wv('tri', ph) + .3 * np.sin(2 * ph) * np.exp(-t * 4) + .16 * np.sin(3 * ph) * np.exp(-t * 7)) + A('saw', f, d * .16, v * .25, .002)
    if i == 'drum': return v * 1.3 * np.sin(2 * np.pi * np.cumsum(46 + 32 * np.exp(-t * 14)) / SR) * np.minimum(t / .004, 1) * np.exp(-t * 6 / d) + N(.12, 0, 300, v * .6)
    if i == 'wood': return A('sine', f, .07, v) + A('sine', f * 2.4, .04, v * .6)
    if i == 'breath': return S('sine', f, v, .35, .5, .16, 4.6) + N(d, f * .8, f * 1.25, v * 1.6)
    if i == 'organ': return sum(S('sine', f * h * (1.0012 if h % 2 else .9988), v * a, .12, .3) for h, a in [(1, 1), (2, .5), (3, .28), (4, .2)])
    if i == 'lute': return A('tri', f, d * .7, v, .003) + A('tri', f * 1.003, d * .6, v * .5, .003) + A('sine', f * 2, d * .3, v * .3, .002)
    if i == 'viol': return filt(S('saw', f, v, .2, .35, .09, 5.5), 0, 1500)
    if i == 'bass': return A('tri', f, d * .6, v * 1.1, .008) + A('sine', f, d * .7, v * .9, .006)
    if i == 'brush': return N(d, 5200, 14000, v * 1.4)
    if i == 'brass': return filt(S('saw', f, v * 2.4, .02, .07), 500, 1900)
    if i == 'clar': return filt(S('sq', f, v * .6, .025, .06, .06, 5.6), 0, 1900) + S('sine', f, v * .5, .02, .05)
    if i == 'mar': return A('sine', f, .42, v) + A('sine', f * 4, .10, v * .35) + A('sine', f * 9.2, .03, v * .12)
    if i == 'pulse': return filt(S('saw', f, v * .7, .01, .1), 0, 320)
    if i == 'tuba': return filt(S('saw', f, v, .03, .08), 0, 420) + S('sine', f, v * .6, .02, .08)
    if i == 'toy': return A('sine', f * 2, .5, v * .7) + A('sine', f * 5.4, .2, v * .3) + A('tri', f, .3, v * .4)
    if i == 'click': return N(.03, 3000, 5000, v * 3)
    if i == 'bell': return A('sine', f * 2, d, v) + A('sine', f * 5.1, d * .7, v * .5)
    if i == 'cuck': return S('sine', f, v, .03, .06) + S('sine', f * 2, v * .1, .03, .05)
    if i == 'slide': return v * wv('tri', 2 * np.pi * np.cumsum(f * 3.2 ** np.minimum(t / d, 1)) / SR) * env(.05, .1)
def loop(x, n): r = np.zeros(n); [r.__iadd__(np.pad(x[a:a + n], (0, max(0, n - len(x[a:a + n]))))) for a in range(0, len(x), n)]; return r
def piece(k):
    bpm, beats, bars = TEMPO[k]; b = 60 / bpm; n = int(round(bars * beats * b * SR)); x = np.zeros(n + SR * 12); P = {'flute': .25, 'clar': .25, 'viol': -.3, 'brass': -.3, 'toy': .2, 'koto': -.12, 'breath': .3, 'brush': .35, 'click': -.4}; ch = [x, x.copy()]
    for q in range(bars):
        for t, i, m, d, v in bar(k, q):
            w = note(i, m, d * (1 if i in ('click', 'brush', 'wood', 'bell', 'cuck') else b), v); s = int((q * beats + t) * b * SR); p = P.get(i, 0) + (.35 * (m % 2 - .5) if i == 'mar' else 0)
            for c in (0, 1): ch[c][s:s + len(w)] += w * (1 + (p if c else -p))
    ir = [NR.uniform(-1, 1, int(SR * 2.2)) * (1 - np.arange(int(SR * 2.2)) / (SR * 2.2)) ** 3.2 for _ in (0, 1)]; wet = [.5, .45, .8, .16, .25, .16][k] * .5; out = []
    for c in (0, 1):
        dry = loop(ch[c], n); I = np.zeros(n); I[:len(ir[c])] = ir[c] / np.sqrt((ir[c] ** 2).sum()); w = np.fft.irfft(np.fft.rfft(dry) * np.fft.rfft(I), n); out.append(dry + wet * w)  # the echo goes round the loop: no click at the join
    o = np.array(out).T; o *= .11 / np.sqrt((o ** 2).mean()); return np.tanh(o * 1.1) / 1.1
def sea():
    n = SR * 24; f = np.fft.rfftfreq(n, 1 / SR); t = np.arange(n) / SR; o = []
    for c in (0, 1): X = np.fft.rfft(NR.uniform(-1, 1, n)) / np.sqrt(1 + (f / 380) ** 4) * (f > 40); w = np.fft.irfft(X, n); o.append(w / np.abs(w).max() * (.55 + .30 * np.sin(2 * np.pi * t / 8 + c * .5) + .15 * np.sin(2 * np.pi * t / 6)))
    return np.array(o).T * .16
def save(x, f):
    with wave.open(f, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
def film(marks, dur, f):  # marks = [[seconds, style], ...]
    n = int(dur * SR); t = np.arange(n) / SR; S = np.load(os.path.join(TMP, 'sea.npy')); o = S[np.arange(n) % len(S)] * .5
    for i, (a, k) in enumerate(marks):
        e = marks[i + 1][0] if i + 1 < len(marks) else dur + 9; x = np.load(os.path.join(TMP, f'{k}.npy')); s = int(a * SR); q = min(n, int((e + 1.2) * SR)); idx = np.arange(s, q); g = np.clip((idx / SR - a) / .5, 0, 1) * np.clip((e + 1.2 - idx / SR) / 1.2, 0, 1); o[s:q] += x[(idx - s) % len(x)] * g[:, None]
    o *= (np.clip(t / .8, 0, 1) * np.clip((dur - t) / 2.4, 0, 1))[:, None]; save(o * .84 / np.abs(o).max(), f)
if __name__ == '__main__':
    os.makedirs(TMP, exist_ok=True)
    for k in [0, 1, 2, 3, 4, 5, 'sea']:
        x = sea() if k == 'sea' else piece(k); assert np.isfinite(x).all(); np.save(os.path.join(TMP, f'{k}.npy'), x.astype('f4')); w = os.path.join(TMP, 'a.wav'); save(x, w)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-c:a', 'libvorbis', '-q:a', '5', os.path.join(OUT, f'music_{k}.ogg')], check=True)
        sec = [np.sqrt((x[i:i + SR] ** 2).mean()) for i in range(0, len(x), SR)]; print(k, f'{len(x) / SR:.1f} s  peak {np.abs(x).max():.2f}  rms {np.sqrt((x ** 2).mean()):.3f}  quietest second {min(sec):.3f}  step at the join {np.abs(x[0] - x[-1]).max():.3f}')
