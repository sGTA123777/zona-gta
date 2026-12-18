# Música de fondo propia (sin licencias ni créditos): marimba alegre + bajo + bombo suave, 112 bpm, se repite.
# Uso: python musica_propia.py salida.wav [segundos]
import sys, wave, numpy as np
SR = 44100; BPM = 112; BEAT = 60 / BPM; DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 70
n = int(SR * DUR); mix = np.zeros(n, np.float32)
def nota(midi): return 440.0 * 2 ** ((midi - 69) / 12)
def marimba(f, d=0.45, a=0.3):
    t = np.arange(int(SR * d)) / SR; env = np.exp(-t * 9) * (1 - np.exp(-t * 400))
    return (a * env * (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 30))).astype(np.float32)
def bajo(f, d):
    t = np.arange(int(SR * d)) / SR; env = np.exp(-t * 3) * (1 - np.exp(-t * 200))
    return (0.32 * env * np.tanh(1.5 * np.sin(2 * np.pi * f * t))).astype(np.float32)
def bombo():
    t = np.arange(int(SR * 0.25)) / SR; f = 50 + 70 * np.exp(-t * 30)
    return (0.5 * np.exp(-t * 18) * np.sin(2 * np.pi * np.cumsum(f) / SR)).astype(np.float32)
def hat():
    t = np.arange(int(SR * 0.05)) / SR; r = np.random.default_rng(1).standard_normal(len(t))
    return (0.05 * np.exp(-t * 90) * np.diff(np.concatenate([[0], r]))).astype(np.float32)
def poner(x, t):
    i = int(t * SR); j = min(n, i + len(x))
    if i < n: mix[i:j] += x[:j - i]
# progresión C - G - Am - F, arpegio de marimba en corcheas con un patrón juguetón
ACORDES = [(60, 64, 67, 72), (59, 62, 67, 71), (57, 60, 64, 69), (57, 60, 65, 69)]
RAIZ = [48, 43, 45, 41]
PATRON = [0, 2, 1, 3, 2, 1, 3, 2]
t = 0.0; compas = 0
while t < DUR:
    ac = ACORDES[compas % 4]
    for k in range(8):
        tt = t + k * BEAT / 2
        if k in (3, 7) and compas % 2: continue
        poner(marimba(nota(ac[PATRON[k]] + (12 if k == 5 and compas % 4 == 3 else 0))), tt)
        poner(hat(), tt + BEAT / 4)
    for b in range(4):
        poner(bombo(), t + b * BEAT) if b in (0, 2) else None
        poner(bajo(nota(RAIZ[compas % 4]) * (1 if b < 2 else 1.5 if b == 2 else 1), BEAT * 0.9), t + b * BEAT)
    t += 4 * BEAT; compas += 1
mix /= max(1e-6, np.abs(mix).max()) / 0.8
w = wave.open(sys.argv[1], "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close(); print("música propia", DUR, "s")
