# Música propia de suspenso, hecha por código y cortada con la historia. Uso: python musica_zh.py salida.wav   (lee out/tiempos.json)
import sys, json, wave, numpy as np
T = json.load(open("out/tiempos.json")); I = T["inicios"]; G_ = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else {}; MU_ = G_.get("musica", {})
# guion["musica"]["mapa"]: qué toma hace de cada uno de los 20 momentos de la primera historia (8 empieza la tensión, 10 golpe grande, 11-13 persecución, 14 bajo el agua, 16 alivio, 19 final)
I = [I[k] for k in MU_["mapa"]] if "mapa" in MU_ else I; D = T["total"] + .3; SR = 44100; n = int(D * SR); t = np.arange(n) / SR; m = np.zeros(n); R = np.random.default_rng(1)
def env(p): return np.interp(t, [a for a, _ in p], [b for _, b in p])
def fft(x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F *= 1 / (1 + (f / hi) ** 6) * (1 - 1 / (1 + (f / max(lo, 1)) ** 4)); return np.fft.irfft(F, len(x))
def cuerda(f, v=5.2): w = 1 + .004 * np.sin(2 * np.pi * v * t + f); ph = 2 * np.pi * np.cumsum(f * w) / SR; return sum(np.sin(k * ph) / k for k in range(1, 9))
q, alba, fin = I[10], I[16], I[19]
# acordes en re menor, uno cada 4 s; al amanecer sube a fa mayor
men = [(73.4, 146.8, 174.6, 220), (58.3, 146.8, 174.6, 233.1), (65.4, 130.8, 164.8, 196), (55, 138.6, 164.8, 220)]; may = [(87.3, 174.6, 220, 261.6), (65.4, 164.8, 196, 261.6), (73.4, 146.8, 220, 293.7), (58.3, 174.6, 233.1, 293.7)]
notas = sorted({x for a in men + may for x in a}); acc = {f: np.zeros(n) for f in notas}; s = 0
while s < D:
    a = (may if alba <= s < fin - 2 else men)[int(s / 4) % 4]; e = np.clip(np.minimum((t - s) / .8, (s + 4.6 - t) / .8), 0, 1)
    for f in a: acc[f] = np.maximum(acc[f], e)
    s += 4
for f in notas: m += cuerda(f) * acc[f] * (.16 if f < 100 else .06)
m = fft(m, 30, 1500) * env([(0, .5), (I[4], .7), (I[8], 1), (q, 1.35), (q + .1, .5), (I[13], .95), (I[14], .55), (alba, .9), (fin, .8), (D, 1.1)])
# pulso: tictac + bombo; acelera hasta que se parte, se apaga en el agua
bpm = np.interp(t, [0, I[8], q, q + .01, I[13], I[14], D], [96, 108, 132, 132, 140, 60, 96]); fa = np.cumsum(bpm / 60 / SR) * 2; ks = np.arange(int(fa[-1])); ps = np.searchsorted(fa, ks)
for k, i in zip(ks, ps):
    s = i / SR; L = min(int(.3 * SR), n - i); tt = np.arange(L) / SR; agua = I[14] <= s < alba
    if k % 2 == 0: m[i:i + L] += (.75 if not agua else .95) * np.sin(2 * np.pi * (46 + 55 * np.exp(-28 * tt)) * tt) * np.exp(-10 * tt) * (.55 if k % 4 else 1)
    if not agua: m[i:i + L] += (.085 if k % 2 else .055) * np.sin(2 * np.pi * (2600 if k % 2 else 2100) * tt) * np.exp(-90 * tt)
    if I[8] <= s < q or I[11] <= s < I[13]: m[i:i + L] += .22 * fft(R.normal(size=L), 80, 420) * np.exp(-16 * tt)
# golpes graves en los giros + subidas antes
for j, v in ((0, 1.), (5, .8), (7, .9), (10, 1.3), (13, .8), (15, .8), (17, 1.), (19, .9)):
    i = int((I[j] + (MU_.get("golpe", .36 * (I[11] - I[10])) if j == 10 else 0)) * SR); L = min(int(2.2 * SR), n - i); tt = np.arange(L) / SR; m[i:i + L] += v * (.9 * np.sin(2 * np.pi * (34 + 60 * np.exp(-9 * tt)) * tt) + .25 * fft(R.normal(size=L), 40, 300)) * np.exp(-2.3 * tt)
    a = max(0, i - int(1.2 * SR))
    if i > a: r = np.linspace(0, 1, i - a); m[a:i] += .16 * v * fft(R.normal(size=i - a), 700, 5000) * r ** 3
# melodía de cajita (frágil) al inicio, en el agua y al final
for a, b, esc in ((0, I[2], men), (I[14], I[17], men), (I[18], D, may)):
    s = a + .4; k = 0
    while s < b - .5:
        c = esc[int(s / 4) % 4]; f = c[1 + k % 3] * 4; i = int(s * SR); L = min(int(1.6 * SR), n - i); tt = np.arange(L) / SR; m[i:i + L] += .06 * (np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-9 * tt)) * np.exp(-3.4 * tt); s += .5; k += 1
m = np.tanh(m * .8); m /= np.abs(m).max() / .85; w = wave.open(sys.argv[1], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.stack([m, np.roll(m, 500)], 1) * 32767).astype(np.int16).tobytes()); w.close(); print("música", round(D, 1))
