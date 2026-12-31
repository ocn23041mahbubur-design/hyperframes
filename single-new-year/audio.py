import numpy as np, soundfile as sf, json
from scipy import signal
SR = 44100
SPEED = 1.2   # cues are in raw voiceover seconds, played 1.2x
GAGS = [(15.68, 1.45), (27.88, 2.1), (47.2, 1.95)]   # (raw time where the voice pauses, real seconds) - keep in step with GAG() in web/shots.js
DUR = 47.2 / SPEED + sum(g for _, g in GAGS); N = int(DUR * SR)
def toNew(x): return x / SPEED + sum(g for a, g in GAGS if x >= a - 1e-6)
def gag_at(k, l): return GAGS[k][0] / SPEED + sum(g for _, g in GAGS[:k]) + l
def put(buf, x, sec, g=1.0): i = int(sec * SR); j = min(len(buf), i + len(x)); buf[i:j] += x[:j - i] * g
rng = np.random.default_rng(3)
def T(n): return np.arange(n) / SR
def env(n, a=.005, d=.2, curve=4):
    t = T(n); e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) * curve / max(d, 1e-4)); return e
def place(buf, x, at, g=1.0):
    i = int(toNew(at) * SR); j = min(len(buf), i + len(x))
    if i < 0 or i >= len(buf): return
    buf[i:j] += x[:j - i] * g
def bp(x, lo, hi, order=2):
    b, a = signal.butter(order, [lo / (SR / 2), min(hi / (SR / 2), .99)], 'band'); return signal.lfilter(b, a, x)
def lp(x, f, order=2):
    b, a = signal.butter(order, f / (SR / 2), 'low'); return signal.lfilter(b, a, x)
def hp(x, f, order=2):
    b, a = signal.butter(order, f / (SR / 2), 'high'); return signal.lfilter(b, a, x)

# ---------------- SFX ----------------
def whoosh(dur=.35, up=True):
    n = int(dur * SR); x = rng.standard_normal(n); t = T(n)
    lo, hi = bp(x, 250, 1200), bp(x, 1500, 6000); k = np.linspace(0, 1, n) if up else np.linspace(1, 0, n)
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    return (lo * (1 - k) + hi * k) * e * 1.6
def thud(f0=70, dur=.35, g=1):
    n = int(dur * SR); t = T(n); f = f0 * (1 + 1.5 * np.exp(-t * 30))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)
    x += lp(rng.standard_normal(n), 900) * np.exp(-t * 40) * .6
    return x * g
def clang(f0=520, dur=1.0):
    n = int(dur * SR); t = T(n); x = np.zeros(n)
    for k, (r, a, d) in enumerate([(1, 1, 5), (2.76, .6, 7), (5.4, .4, 10), (8.9, .25, 14), (1.5, .5, 6)]):
        x += a * np.sin(2 * np.pi * f0 * r * t + k) * np.exp(-t * d)
    x += hp(rng.standard_normal(n), 2000) * np.exp(-t * 60) * .8
    return x * .5 + thud(90, dur, .7)[:n]
def pluck(f, dur=.5, bright=.5):
    n = int(dur * SR); p = int(SR / f); buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = bright * buf[i % p] + (1 - bright) * .5 * (buf[i % p] + buf[(i + 1) % p]) * .996 if False else .5 * (buf[i % p] + buf[(i + 1) % p]) * .995
    return out
def chime(f=1760, dur=.8):
    n = int(dur * SR); t = T(n)
    return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.01 * t) + .3 * np.sin(2 * np.pi * f * 3 * t)) * np.exp(-t * 6) * np.minimum(1, t / .003) * .5
def sparkle_sfx():
    out = np.zeros(int(.7 * SR))
    for i, f in enumerate([2093, 2637, 3136, 4186]): place(out, chime(f, .5) * .5, i * .05)
    return out
def tick(): n = int(.04 * SR); t = T(n); return hp(rng.standard_normal(n), 3000) * np.exp(-t * 200) * .8 + np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 150) * .4
def pop(f=600):
    n = int(.12 * SR); t = T(n); fr = f * (1 + 2 * t * 10); return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 40)
def boing(f=220, dur=.5):
    n = int(dur * SR); t = T(n); fr = f * (1 + .35 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 3)) * (1 + t)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 5) * .6

def riser(dur):
    n = int(dur * SR); t = T(n); f = 200 * (2 ** (t / dur * 2.5))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * .3 + bp(rng.standard_normal(n), 800, 5000) * .3 * (t / dur)
    return x * (t / dur) ** 2
def trombone():
    out = np.zeros(int(2.6 * SR))
    for i, (m, d) in enumerate([(58, .36), (57, .36), (56, .36), (55, 1.3)]):
        n = int(d * SR); t = T(n); f = 440 * 2 ** ((m - 69) / 12) * (1 + (.018 * np.sin(2 * np.pi * 5.5 * t) if i == 3 else 0 * t))
        x = lp(2 * ((np.cumsum(f) / SR) % 1) - 1, 1300) * np.minimum(1, t / .04) * np.minimum(1, (d - t) / .08)
        k = int(i * .4 * SR); out[k:k + n] += x * .7
    return out
def cheer(d=1.6):
    n = int(d * SR); t = T(n); x = sum(bp(rng.standard_normal(n), f, f * 1.25) for f in (500, 900, 1500, 2300))
    return x * np.sin(np.pi * t / d) ** .7 * (1 + .3 * np.sin(2 * np.pi * 7 * t))
def boom(): n = int(.9 * SR); t = T(n); return lp(rng.standard_normal(n), 500) * np.exp(-t * 7) * 2 + hp(rng.standard_normal(n), 3500) * np.exp(-t * 9) * (rng.random(n) > .97) * 1.5
def cricket():
    n = int(.35 * SR); t = T(n); return np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 28 * t) > 0) * np.sin(np.pi * t / .35) * .4
def buzz(d=.4): n = int(d * SR); t = T(n); return lp(np.sign(np.sin(2 * np.pi * 155 * t)), 900) * np.minimum(1, (d - t) / .03) * .4
def shutter(): x = np.zeros(int(.2 * SR)); a = tick(); x[:len(a)] += a; x[3500:3500 + len(a)] += a; return x
def ding(): x = np.zeros(int(1.2 * SR)); a = chime(1568, .8); b = chime(2093, .9); x[:len(a)] += a; x[5000:5000 + len(b)] += b; return x
def scratch(): n = int(.35 * SR); t = T(n); f = 900 * np.abs(np.sin(2 * np.pi * 4 * t)) + 200; return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .5 + bp(rng.standard_normal(n), 700, 4000) * .8) * np.exp(-t * 5)

sfx = np.zeros(N); P = lambda x, a, g: place(sfx, x, a, g)
for w in [1.72, 4.18, 9.3, 15.68, 19.3, 27.88, 31.9, 33.47, 36.9, 39.42]: P(whoosh(.34), w - .18, .35)
P(cheer(), 0, .3); [P(boom(), a, .35) for a in (.1, .6, 1.2)]
P(scratch(), 1.72, .45); [P(cricket(), a, .22) for a in (2.3, 2.75, 3.75)]; P(thud(60, .4), 3.38, .9)
P(pop(500), 6.12, .4); P(pop(600), 7.5, .5); P(thud(70), 7.55, .4); P(ding(), 8.05, .25)
for a in (9.32, 15.7, 21.72, 27.95, 33.5): P(boing(260, .4), a, .4); P(pop(700), a + .8, .25)
[P(tick(), 10.45 + i * .07, .25) for i in range(18)]
P(boing(330, .4), 12.0, .3); P(sparkle_sfx(), 12.25, .35); P(pop(700), 13.4, .5); P(buzz(.25), 14.52, .5)
P(whoosh(.5), 16.7, .3); P(clang(420, .5), 17.15, .3); P(shutter(), 18.8, 1.0)
P(ding(), 19.9, .2); [P(tick(), 20.4 + i * .06, .3) for i in range(13)]; [P(pop(260 + i % 2 * 60), 19.5 + i * .28, .3) for i in range(8)]
[P(tick(), 22.0 + i * .5, .4) for i in range(5)]; P(buzz(.4), 24.55, .7)
P(riser(1.35), 25.4, .6); P(pop(900), 26.84, .8); P(ding(), 26.86, .4); P(thud(45, .7), 27.08, 1.2); P(clang(230, .8), 27.08, .4)
[P(thud(190, .07), 29.35 + i * .14, .35) for i in range(5)]; P(pop(420), 30.62, .6); P(thud(50, .5), 30.62, .8)
[P(thud(170 + i % 2 * 30, .07), 31.95 + i * .1, .6) for i in range(15)]; P(pop(600), 32.3, .5)
[P(chime(2300 + i % 2 * 300, .4), 34.68 + i / 2.2, .35) for i in range(5)]; P(pop(600), 35.62, .5); P(buzz(.3), 36.2, .6)
P(pop(500), 37.25, .4); P(sparkle_sfx(), 38.0, .4); P(cheer(.9), 38.5, .25); [P(chime(2200 + (i * 7 % 5) * 160, .3), 38.0 + i * .09, .15) for i in range(12)]
P(buzz(.3), 41.12, .6); P(thud(50, .5), 42.05, 1); P(sparkle_sfx(), 42.1, .6); P(clang(784, 1.2), 42.08, .2)
P(buzz(.3), 44.03, .7); P(buzz(.3), 44.42, .7); P(ding(), 44.05, .4); P(scratch(), 45.17, .4); P(trombone(), 45.3, .3)
P(pop(500), 47.05, .5); P(cheer(1.5), 47.0, .3); P(boom(), 47.1, .3)

def whine(d=.8, f0=620): n = int(d * SR); t = T(n); return np.sign(np.sin(2 * np.pi * np.cumsum(f0 + 40 * np.sin(2 * np.pi * 9 * t)) / SR)) * np.sin(np.pi * t / d) * .25
def dundun():   # aunty's sting: dun dun DUN
    x = np.zeros(int(1.3 * SR))
    for a, m, d in ((0, 50, .16), (.17, 50, .16), (.34, 44, .9)):
        n = int(d * SR); t = T(n); y = sum(2 * ((440 * 2 ** ((q - 69) / 12) * t) % 1) - 1 for q in (m, m + 6, m + 12)); y = lp(y, 1600) * np.exp(-t * 3.5) * np.minimum(1, (d - t) / .03); k = int(a * SR); x[k:k + n] += y * .35
    return x
def rocket(d=.8): n = int(d * SR); t = T(n); return lp(rng.standard_normal(n), 1100) * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .1) * 1.8 + np.sin(2 * np.pi * np.cumsum(250 + 900 * t) / SR) * .25
P(whine(.9), 2.0, .4); P(whine(.5, 700), 17.2, .5); P(whoosh(.2, False), 17.62, .4); P(thud(45, .6), 17.78, 1.3); P(clang(300, .6), 17.78, .5)
P(boing(420, .35), 18.4, .4); P(boing(420, .35), 20.85, .5); P(boing(420, .35), 26.3, .4); P(pop(500), 42.5, .6)
G = lambda x, k, l, g: put(sfx, x, gag_at(k, l), g)
G(whoosh(.34), 0, -.15, .35); G(scratch(), 0, 0, .3); G(pop(500), 0, .12, .5); G(trombone()[:int(1.3 * SR)], 0, .15, .28); [G(thud(150, .08), 0, .1 + i * .28, .5) for i in range(5)]
G(rocket(), 1, 0, .6); G(ding(), 1, .8, .25); G(dundun(), 1, 1.03, .75); G(pop(420), 1, 1.18, .5)
G(dundun(), 2, .05, .75); G(pop(420), 2, .3, .5); G(cheer(1.1), 2, .75, .35); G(boom(), 2, .8, .4)
# music: bouncy pizzicato + glockenspiel, original
music = np.zeros(N); M = lambda x, a, g: place(music, x, a, g)
midi = lambda m: 440 * 2 ** ((m - 69) / 12); cache = {}
def pz(m):
    if m not in cache:
        x = pluck(midi(m), .5); t = T(len(x)); x = bp(x, 120, 3800) * np.exp(-t * 6); cache[m] = x / np.abs(x).max()
    return cache[m]
def gl(m): t = T(int(.9 * SR)); f = midi(m); return (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 5) * .4
def shaker(): t = T(int(.06 * SR)); return hp(rng.standard_normal(len(t)), 5000) * np.exp(-t * 60) * .25
MAJ = [(43, (59, 62, 67)), (40, (59, 64, 67)), (48, (60, 64, 67)), (50, (60, 62, 66))]
MIN = [(40, (59, 64, 67)), (39, (59, 63, 66)), (40, (59, 64, 67)), (47, (59, 63, 66))]
TUNE = [79, None, 83, 86, None, 84, 83, None, 79, None, 76, 79, None, 81, 78, None]
def groove(t0, t1, prog=MAJ, bpm=126, g=1, tune=True, key=0):
    b = 60 / bpm * SPEED; t = t0; i = 0
    while t < t1 - .08:
        root, ch = prog[(i // 8) % 4]
        if i % 4 == 0: M(pz(root + key + (7 if i % 8 == 4 else 0)), t, g); M(thud(75, .14), t, g * .5)
        if i % 4 == 2:
            for m in ch: M(pz(m + key), t, g * .32)
        M(shaker(), t, g * (.7 if i % 2 else .35))
        if tune and (i // 16) % 2 == 0 and TUNE[i % 16]: M(gl(TUNE[i % 16] + key), t, g * .45)
        t += b / 2; i += 1
groove(0, 1.7); groove(4.18, 15.6); groove(15.7, 17.6); groove(18.15, 21.6)
groove(21.7, 25.3, MIN, 84, .9, False)
groove(27.9, 30.55, key=2); groove(31.9, 33.45, MAJ, 190, 1, True, 2)
groove(33.47, 45.1, key=2, bpm=130)
for i, m in enumerate((69, 73, 76, 81, 76, 81)): put(music, pz(m - 12), gag_at(2, .75 + i * .13), .9); put(music, gl(m + 12), gag_at(2, .75 + i * .13), .5)
music = lp(music, 7000)

vo, vsr = sf.read('audio/vo.wav'); vo = hp(signal.resample_poly(vo, SR, vsr), 85)
e = lp(np.abs(vo), 20); vo = vo * np.where(e > .15, (.15 / np.maximum(e, 1e-6)) ** .4, 1); vo = vo / np.abs(vo).max() * .9
VO = np.zeros(N); cuts = [0] + [a for a, _ in GAGS]   # open the voice up around each gag
for k in range(len(GAGS)):
    seg = vo[int(cuts[k] / SPEED * SR):int(cuts[k + 1] / SPEED * SR)]; put(VO, seg, cuts[k] / SPEED + sum(g for _, g in GAGS[:k]))
duck = 1 - .5 * np.clip(lp(np.abs(VO), 5) / .05, 0, 1)
print('rms vo/music/sfx', *[round(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9), 1) for x in (VO, music * .3 * duck, sfx * .42)])
mix = VO + music * .3 * duck + sfx * .42
fl = int(.35 * SR); mix[-fl:] *= np.linspace(1, 0, fl)
mix = np.tanh(mix / np.abs(mix).max() * 1.1); sf.write('audio/mix.wav', np.stack([mix, mix], 1) * .85, SR)
