# original music (pelog degung mode) and ambience for the 60 s film. everything is synthesised, no samples
import numpy as np, wave, os
SR = 48000; T = 60.0; NS = int(SR*(T+4)); rg = np.random.default_rng(12); pi2 = 2*np.pi
CUT = dict(s1=0, s2=6, s3=15, s4=24, s5=31, s5b=36, s6=39, s7=46, s8=54, end=60)
def hz(m): return 440*2**((m-69)/12)
def tt(d): return np.arange(int(d*SR))/SR
def fir(x, lo, hi, edge=.25):
    n = len(x); f = np.fft.rfftfreq(n, 1/SR); g = np.ones(len(f))
    if hi: g *= 1/(1+(f/hi)**6)
    if lo: g *= (f/lo)**4/(1+(f/lo)**4)
    return np.fft.irfft(np.fft.rfft(x)*g, n)
def noise(d, lo, hi): x = fir(rg.normal(size=int(d*SR)), lo, hi); return x/(np.abs(x).max()+1e-9)
class Bus:
    def __init__(s): s.b = np.zeros((2, NS))
    def add(s, x, t, g=1.0, pan=0.0):
        i = int(t*SR); 
        if i < 0: x = x[..., -i:]; i = 0
        if i >= NS: return
        if x.ndim == 1: a = (pan+1)*np.pi/4; x = np.stack([x*np.cos(a), x*np.sin(a)])*1.2
        n = min(x.shape[1], NS-i); s.b[:, i:i+n] += x[:, :n]*g
def curve(keys): k = np.array(keys, float); return np.interp(np.arange(NS)/SR, k[:, 0], k[:, 1])
def reverb(b, d=2.6, hi=5200, pre=.018, seed=1):
    r = np.random.default_rng(seed); n = int(d*SR); e = np.exp(-6.9*np.arange(n)/n); out = np.zeros_like(b); L = NS+n; 
    for c in range(2):
        ir = fir(r.normal(size=n)*e, 180, hi); ir /= np.sqrt((ir**2).sum()); y = np.fft.irfft(np.fft.rfft(b[c], L)*np.fft.rfft(ir, L), L)[:NS]; p = int(pre*SR); out[c, p:] = y[:-p]
    return out
# ---------- instruments
def kacapi(m, d=2.4, v=1.0, pos=.17):
    t = tt(d); f = hz(m); y = np.zeros_like(t)
    for k in range(1, 15):
        fk = f*k*(1+.00022*k*k)
        if fk > 11000: break
        y += np.sin(pi2*fk*t+k*.7)*np.sin(np.pi*k*pos)/k**.85*np.exp(-t*(1.15+.42*k*(f/300)**.5))
    y += noise(d, 1500, 6000)*np.exp(-t*220)*.35; a = np.minimum(1, t/.0015); return y*a*v*np.minimum(1, (d-t)/.08)*.5
def bonang(m, d=2.6, v=1.0):
    t = tt(d); f = hz(m); y = sum(a*np.sin(pi2*f*q*t)*np.exp(-t*r) for q, a, r in ((1, 1, 1.6), (1.006, .5, 1.5), (2.01, .30, 3.2), (2.76, .34, 4.6), (5.41, .13, 8.5))); return y*np.minimum(1, t/.002)*np.minimum(1, (d-t)/.1)*v*.4
def goong(f=65.4, d=7.0, v=1.0):
    t = tt(d); y = sum(a*np.sin(pi2*f*q*t*(1+.004*np.exp(-t*3)))*np.exp(-t*r) for q, a, r in ((1, 1, .42), (1.012, .55, .40), (2.0, .42, .8), (2.41, .22, 1.2), (3.02, .16, 1.6), (4.17, .08, 2.4))); return y*np.minimum(1, t/.012)*np.minimum(1, (d-t)/.5)*v*.6
def kendang(kind, v=1.0):
    t = tt(.55); f0, f1, r = dict(dung=(150, 78, 7), dang=(330, 240, 14), pak=(620, 520, 38), tung=(240, 180, 12))[kind]; ph = pi2*np.cumsum(f1+(f0-f1)*np.exp(-t*26))/SR; y = np.sin(ph)*np.exp(-t*r)+.25*np.sin(1.59*ph)*np.exp(-t*r*1.8); y += noise(.55, 900, 5200)*np.exp(-t*(90 if kind != 'pak' else 50))*(.8 if kind == 'pak' else .3); return y*np.minimum(1, t/.001)*v*.5
def pad(ms, d, v=1.0, bright=1.0, at=1.4, rl=1.8):
    t = tt(d); out = np.zeros((2, len(t))); e = np.clip(t/at, 0, 1)**1.5*np.clip((d-t)/rl, 0, 1)**1.2
    for m in ms:
        for c in range(2):
            for dt in (-.06, .0, .055):
                f = hz(m+dt*(1 if c else -1)); ph = rg.uniform(0, 6.28)
                for k in range(1, 9):
                    if f*k > 6000: break
                    out[c] += np.sin(pi2*f*k*t+ph*k+.25*np.sin(pi2*(.13+.03*k)*t+ph))*np.exp(-k*.62/bright)/k**.4
    return out*e*v*.10/len(ms)**.5
def suling(notes, v=1.0):
    """notes: [(start, dur, midi)] played as one breath line with slides, vibrato that blooms late and airy tone"""
    t0 = notes[0][0]; d = notes[-1][0]+notes[-1][1]-t0+.35; t = tt(d); p = np.zeros_like(t); a = np.zeros_like(t); vb = np.zeros_like(t)
    for i, (s, l, m) in enumerate(notes):
        u = t-(s-t0); k = u >= 0; p[k] = m; on = (u >= 0) & (u < l); a = np.maximum(a, np.where(on, np.minimum(1, u/.07)*(.80+.20*np.sin(np.pi*np.clip(u/l, 0, 1)))*np.clip((l-u)/.09, 0, 1), 0)); vb = np.where(on, np.clip((u-.28)/.45, 0, 1)*.23, vb)
        g = (u >= 0) & (u < .07); p[g] += (-1.0 if i % 3 else .9)*(1-u[g]/.07)
    w = int(.022*SR); ker = np.hanning(w); ker /= ker.sum(); p = np.convolve(np.pad(p, w, mode='edge'), ker, 'same')[w:-w]; a = np.convolve(a, ker, 'same'); f = hz(p+vb*np.sin(pi2*5.3*t)); ph = pi2*np.cumsum(f)/SR
    y = np.sin(ph)+.20*np.sin(2*ph+.5)+.10*np.sin(3*ph+1.1)+.03*np.sin(4*ph); br = noise(d, 1400, 7000)*(.10+.05*np.sin(ph)); return (y*(1+.10*np.sin(pi2*5.3*t+1)*vb*4)+br)*a*v*.33
# ---------- score. scale degung: E F G B C (52 53 55 59 60)
S = [52, 53, 55, 59, 60]; dg = lambda n: S[n % 5]+12*(n//5)      # scale degree -> midi
mus, wet = Bus(), Bus(); BT = .75; bar = lambda b: b*3.0
def both(x, t, g, pan=0, w=.35): mus.add(x, t, g, pan); wet.add(x, t, g*w, pan)
# pads
for t, d, n, v, br in ((0, 7.4, (4, 7, 9, 12), 1.0, .9), (6, 9.6, (4, 7, 9, 11), .95, 1.0), (15, 9.6, (2, 5, 7, 9), .9, 1.15), (24, 7.6, (4, 7, 9, 12), 1.0, 1.25), (36, 3.8, (7, 9, 12, 14), .8, 1.3), (39, 7.8, (4, 7, 9, 12, 14), 1.05, 1.15), (46, 8.6, (0, 5, 7, 10, 12), 1.05, .85), (54, 8.5, (4, 7, 9, 12, 14), 1.25, 1.2)): both(pad([dg(k) for k in n], d, v, br), t, 1.0, 0, .5)
x = pad([40, 41, 52], 5.6, 1.3, .6, .5, 1.2); both(x, 30.8, 1.0, 0, .5)      # uneasy semitone for the polluted river
for t, v in ((0, 1.0), (6, .8), (15, .75), (24, .8), (31, .7), (39, .85), (46, .95), (54, .8), (57.0, 1.1)): both(goong(65.4 if t != 31 else 58.3, 6.5, v), t, .85, 0, .45)
# kacapi arpeggio, eighth notes
pat = ([4, 9, 7, 12, 9, 14, 12, 9], [2, 7, 9, 12, 7, 14, 9, 12], [0, 7, 10, 12, 9, 12, 7, 10], [4, 7, 12, 14, 11, 9, 12, 7])
def arp(b0, b1, v, seq, rot=0):
    for b in range(int(b0*8), int(b1*8)):
        t = b*BT/2; k = seq[(b//8+rot) % len(seq)]; n = pat[k][b % 8]; hu = rg.normal(0, .006); both(kacapi(dg(n), 2.2, v*(1.0 if b % 4 == 0 else .72)*rg.uniform(.9, 1.05)), t+hu, .62, -.35+.07*(n-9), .30)
        if b % 8 in (0, 4): both(kacapi(dg(n)-12, 2.8, v*.9, .22), t+hu, .55, -.15, .25)
def roll(t, n, d, v, up=True):   # quick ornament
    for i in range(d): both(kacapi(dg(n+(i if up else -i)), 2.0, v*(.6+.4*i/d)), t+i*.062, .5, .3-.08*i, .45)
roll(.35, 4, 9, .9); roll(3.2, 7, 7, .7); arp(1, 2, .55, (0,)); arp(2, 5, .85, (0, 1, 3)); arp(5, 8, 1.0, (1, 0, 3)); arp(8, 10.25, 1.05, (0, 3)); arp(12, 13, .7, (2,)); arp(13, 15.25, .85, (0, 1)); arp(18, 19.3, 1.0, (0,))
for i, t in enumerate(np.arange(46.4, 53.6, .75)): both(bonang(dg((9, 12, 10, 14, 12, 7, 11, 9, 14, 12)[i % 10])+(12 if i % 3 == 2 else 0), 3.0, .55+.2*(i % 2)), t, .42, .5*(-1)**i, .8)
for i, t in enumerate((36.05, 36.4, 36.8, 37.5, 38.2)): both(bonang(dg((14, 17, 19, 16, 21)[i]), 2.2, .5), t, .35, .4*(-1)**i, .9)
# flute
q = BT
for ph in ([(8.6, q*1.4, 14), (9.7, q*.5, 16), (10.1, q*.5, 17), (10.5, q*2.2, 16), (12.3, q*.5, 14), (12.7, q*.5, 12), (13.1, q*2.0, 14)],
           [(17.3, q*.5, 17), (17.7, q*.5, 19), (18.05, q*1.5, 17), (19.3, q*.5, 16), (19.7, q*.5, 14), (20.1, q*1.7, 16), (21.6, q*.5, 14), (22.0, q*.5, 12), (22.4, q*1.7, 11)],
           [(24.7, q, 14), (25.5, q*.5, 16), (25.9, q*.5, 17), (26.3, q*1.8, 19), (27.8, q*.5, 17), (28.2, q*.5, 16), (28.6, q*2.0, 17)],
           [(32.2, 1.6, 10), (33.9, 1.9, 9)],
           [(39.6, q*2.2, 19), (41.3, q*.5, 21), (41.7, q*.5, 22), (42.1, q*2.0, 21), (43.7, q*.5, 19), (44.1, q*.5, 17), (44.5, q*1.7, 19)],
           [(48.2, 2.0, 16), (50.3, .45, 17), (50.8, 2.1, 14)],
           [(54.3, q*.9, 17), (55.0, q*.5, 19), (55.4, q*.5, 21), (55.8, q*1.5, 22), (57.0, q*2.6, 19)]): both(suling([(a, d, dg(n)) for a, d, n in ph], .9), ph[0][0], .62, .12, .75)
# hand drums, light and human
for b in range(20):
    if not (5 <= b < 10 or 18 <= b < 19): continue
    for p, k, v in ((0, 'dung', 1), (.75, 'pak', .35), (1.5, 'tung', .55), (2, 'dang', .5), (2.5, 'dung', .75), (3, 'pak', .45), (3.5, 'tung', .5), (3.75, 'pak', .25)):
        t = bar(b)+p*BT+rg.normal(0, .005)
        if t < 30.6 or t > 53: both(kendang(k, v), t, .55, .1 if k == 'pak' else -.08, .22)
# riser into cuts
for t, d in ((3.0, 3.0), (43.9, 2.1), (56.6, 2.0)): n = noise(d, 500, 5200); u = tt(d)/d; both(n[:len(u)]*u**3*np.clip((1-u)/.05, 0, 1), t, .16, 0, .9)
for i in range(26): t = rg.uniform(1.2, 4.6) if i % 2 else rg.uniform(56.7, 59.2); both(bonang(dg(int(rg.integers(17, 30))), 1.6, .25), t, .20, rg.uniform(-.8, .8), 1.0)
music = mus.b+reverb(wet.b, 2.8)*.85
# ---------- ambience
amb = Bus(); far = Bus()
def bed(x0, x1, lo, hi, g, mod=.3, fade=.5):
    d = x1-x0+2*fade; t = tt(d); e = np.clip(t/fade/2, 0, 1)*np.clip((d-t)/fade/2, 0, 1); m = 1+mod*np.interp(t, np.arange(0, d+1, .5), rg.normal(size=len(np.arange(0, d+1, .5)))); amb.add(np.stack([noise(d, lo, hi)[:len(t)]*m*e, noise(d, lo, hi)[:len(t)]*m*e]), x0-fade, g)
def bird(t, pan, g=.12):
    f0 = rg.uniform(2300, 4300); kind = rg.integers(0, 3)
    for k in range(int(rg.integers(2, 6))):
        d = rg.uniform(.06, .16); u = tt(d); f = f0*(1+(.18*np.sin(np.pi*u/d) if kind == 0 else (-.22*u/d if kind == 1 else .10*np.sin(pi2*28*u)))); far.add(np.sin(pi2*np.cumsum(f)/SR)*np.sin(np.pi*u/d)**1.5, t+k*rg.uniform(.10, .19), g*rg.uniform(.5, 1), pan)
def motor(t, d, f=62, g=.2, p0=-.8, p1=.8, near=.35):
    u = tt(d); x = (u/d-near)*2.2; dop = 1-.055*np.tanh(x*3); w = f*dop*(1+.03*np.sin(pi2*.9*u)); ph = pi2*np.cumsum(w)/SR; y = sum(np.sin(k*ph+k*k)*a for k, a in ((1, .5), (2, 1), (3, .55), (4, .7), (6, .4), (8, .3), (12, .18)))+noise(d, 300, 3500)[:len(u)]*.8*(1+.6*np.sin(ph)); e = np.exp(-(x*2.4)**2)*np.clip(u/.3, 0, 1)*np.clip((d-u)/.3, 0, 1); a = (np.interp(u, [0, d], [p0, p1])+1)*np.pi/4; amb.add(np.stack([y*e*np.cos(a), y*e*np.sin(a)]), t, g*.35)
def ting(t, f=2350, pan=.3, g=.12):
    u = tt(.9); far.add(sum(a*np.sin(pi2*f*q*u)*np.exp(-u*r) for q, a, r in ((1, 1, 7), (2.7, .5, 11), (4.2, .25, 16))), t, g, pan)
bed(0, 6, 60, 700, .05); bed(6, 15, 50, 520, .11); bed(15, 24, 60, 900, .12); bed(24, 31, 80, 1200, .07); bed(31, 36, 160, 1700, .26, .15); bed(31, 36, 40, 260, .14); bed(36, 39, 420, 6500, .26, .12); bed(36, 39, 900, 3000, .10, .5); bed(39, 46, 180, 1100, .11, .5); bed(46, 54, 90, 620, .17, .5); bed(46, 50, 1800, 7500, .035, .4); bed(54, 60, 50, 420, .10)
# people talking far away: vowel-like bands that open and close
for a, b, g in ((6.2, 14.6, .035), (15, 24, .085), (24, 30.8, .055), (47, 53.5, .025)):
    for v in range(7):
        t = a+rg.uniform(0, 1)
        while t < b-.6:
            d = rg.uniform(.5, 1.3); u = tt(d); f0 = rg.uniform(110, 240); ph = pi2*np.cumsum(f0*(1+.10*np.sin(pi2*rg.uniform(1, 2.5)*u)))/SR; s = sum(np.sin(k*ph)*np.exp(-((k*f0-rg.uniform(450, 800))/420)**2) for k in range(1, 9)); sy = np.abs(np.sin(pi2*rg.uniform(1.8, 2.6)*u))**.7*np.sin(np.pi*u/d); far.add(s*sy, t, g*.35, rg.uniform(-.9, .9)); t += d+rg.uniform(.3, 1.6)
for a, b, n in ((.5, 6, 5), (6, 15, 13), (24, 31, 5), (36, 39.5, 7), (39, 46, 12)):
    for _ in range(n): bird(rg.uniform(a, b-.4), rg.uniform(-.9, .9))
for t, d, f, g, p, q in ((7.0, 4.5, 58, .20, -.8, .8), (10.4, 4, 88, .14, .9, -.7), (15.6, 4.2, 74, .26, -.2, .5), (19.2, 4.4, 66, .24, .3, -.4), (21.5, 3, 90, .12, .6, .2), (32.2, 3.6, 70, .10, -.7, .4)): motor(t, d, f, g, p, q)
for t in (16.9, 17.12, 17.34, 21.0, 21.2, 21.42, 9.2, 9.4): ting(t)
u = tt(7.0); cr = np.sin(pi2*4300*u)*(np.sin(pi2*31*u) > 0)*(np.sin(pi2*1.9*u) > -.1); cr2 = np.sin(pi2*3700*u)*(np.sin(pi2*24*u) > .2)*(np.sin(pi2*1.3*u+1) > 0); far.add(fir(cr, 2500, 6000)*np.clip(u/1.2, 0, 1), 53.8, .022, -.5); far.add(fir(cr2, 2300, 5500)*np.clip(u/1.2, 0, 1), 53.8, .020, .6)
for t in np.arange(31.1, 36, .11): d = rg.uniform(.03, .08); u = tt(d); f = rg.uniform(300, 750); amb.add(np.sin(pi2*f*u*(1+2.2*u))*np.sin(np.pi*u/d), t+rg.uniform(0, .1), .05*rg.uniform(.3, 1), rg.uniform(-.8, .3))
for t in np.arange(36, 39, .06): d = rg.uniform(.02, .06); u = tt(d); f = rg.uniform(600, 1700); amb.add(np.sin(pi2*f*u*(1+3*u))*np.sin(np.pi*u/d), t+rg.uniform(0, .06), .06*rg.uniform(.3, 1), rg.uniform(-.8, .8))
ambience = amb.b+far.b+reverb(far.b, 1.8, 4000, seed=4)*.6
def main(out):
    m = music/np.abs(music).max()*.80; a = ambience/np.abs(ambience).max()*.62; duck = curve([(0, .8), (6, 1), (30.6, 1), (31.2, 1.5), (39, 1.4), (40, 1), (54, 1), (60, .7)]); mix = m*.92+a*.50*duck; fade = curve([(0, 0), (.25, 1), (57.6, 1), (60, 0), (99, 0)]); mix = np.tanh(mix*fade*1.05); n = int(SR*T)
    for nm, x in (('mix', mix), ('musik', m*fade), ('suasana', a*fade)):
        x = x/np.abs(x).max()*.89; w = wave.open(os.path.join(out, 'suara_%s.wav' % nm), 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x[:, :n].T*32767).astype('<i2').tobytes()); w.close()
    for k, t in CUT.items():
        if k != 'end': i = int(t*SR); s = slice(i, i+3*SR); print('STAT %s musik %.1f dB suasana %.1f dB' % (k, 20*np.log10(np.sqrt((m[:, s]**2).mean())+1e-9), 20*np.log10(np.sqrt(((a*.5*duck)[:, s]**2).mean())+1e-9)))
