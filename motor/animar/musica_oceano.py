# Música propia para videos bajo el agua (sin licencias ni créditos): dron grave que se oscurece, pulso de suspenso
# que acelera poco a poco y "ping" de sonar. Uso: python musica_oceano.py salida.wav [segundos]
import sys, wave, numpy as np
SR = 44100; DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 60
n = int(SR * DUR); t = np.arange(n) / SR; mix = np.zeros(n)
def lp(x, a):   # filtro pasa-bajos de un polo (a = 0..1, más chico = más oscuro)
    y = np.zeros_like(x); acc = 0.0
    for i in range(0, len(x), 256):
        seg = x[i:i + 256]; out = np.empty_like(seg)
        for j, v in enumerate(seg): acc += a * (v - acc); out[j] = acc
        y[i:i + 256] = out
    return y
# dron: dos sierras desafinadas (la y mi) + subgrave
saw = lambda f: 2 * ((t * f) % 1) - 1
dron = 0.25 * (saw(55) + saw(55.4) + 0.6 * saw(82.4) + 0.6 * saw(82.9)) + 0.35 * np.sin(2 * np.pi * 41.2 * t)
oscuro = np.linspace(0.06, 0.012, n)                        # se oscurece mientras baja
dron = lp(dron * 0.5, 0.03) * (1 + 0.15 * np.sin(2 * np.pi * 0.11 * t)); mix += dron
# pulso (latido) que acelera de 70 a 100 por minuto
bpm = np.linspace(70, 100, n); fase = np.cumsum(bpm / 60 / SR)
for golpe in np.unique(np.floor(fase)):
    i0 = int(np.searchsorted(fase, golpe)); L = int(0.35 * SR)
    if i0 + L >= n: break
    tt = np.arange(L) / SR; k = 0.8 * np.sin(2 * np.pi * (48 + 40 * np.exp(-30 * tt)) * tt) * np.exp(-9 * tt)
    mix[i0:i0 + L] += k * 0.7
    i1 = i0 + int(0.22 * SR)
    if i1 + L < n: mix[i1:i1 + L] += k * 0.4
# ping de sonar cada 4 s con eco
for s0 in np.arange(1.5, DUR - 2, 4.0):
    for eco, g in ((0, 0.25), (0.45, 0.1), (0.9, 0.04)):
        i0 = int((s0 + eco) * SR); L = int(1.2 * SR)
        if i0 + L >= n: break
        tt = np.arange(L) / SR; mix[i0:i0 + L] += g * np.sin(2 * np.pi * 1480 * tt) * np.exp(-4 * tt)
mix *= np.minimum(1, t / 1.5)                                 # entrada suave
mix = mix / (np.abs(mix).max() + 1e-9) * 0.8
st = np.stack([mix, np.roll(mix, int(0.012 * SR))], 1)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
print("música lista", DUR, "s")
