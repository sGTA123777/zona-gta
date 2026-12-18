# Alinea la voz con el guion palabra por palabra (Whisper + difflib) y busca el punto más silencioso entre
# cada frase para cortar ahí. Así ningún corte cae dentro de una palabra y los subtítulos siguen la voz real.
# Uso: GUION=... python alinear.py out_en   -> out_en/alineado.json
import json, os, re, sys, subprocess, unicodedata, difflib
import numpy as np
D = sys.argv[1]; G = json.load(open(os.environ["GUION"]))
def norm(w): return "".join(c for c in unicodedata.normalize("NFD", w.lower()) if unicodedata.category(c) != "Mn")
subprocess.run(f"ffmpeg -v error -y -i {D}/voz.wav -ar 16000 -ac 1 -f s16le /tmp/al16.raw", shell=True, check=True)
audio = np.frombuffer(open("/tmp/al16.raw", "rb").read(), dtype=np.int16).astype(np.float32) / 32768.0
dur = len(audio) / 16000
from faster_whisper import WhisperModel
w = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = w.transcribe(audio, language=G.get("idioma", "es"), word_timestamps=True,
                       initial_prompt=" ".join(l["voz"] for l in G["lineas"]))
oido = []   # (palabra normalizada, inicio, fin)
for s in segs:
    for x in s.words:
        toks = re.findall(r"\w+", norm(x.word))
        for k, t in enumerate(toks):
            a = x.start + (x.end - x.start) * k / len(toks); b = x.start + (x.end - x.start) * (k + 1) / len(toks)
            oido.append((t, a, b))
guion = [(norm(t), i) for i, l in enumerate(G["lineas"]) for t in re.findall(r"\w+", l["voz"])]
sm = difflib.SequenceMatcher(None, [g for g, _ in guion], [o for o, _, _ in oido], autojunk=False)
tiempo = [None] * len(guion)
for blk in sm.get_matching_blocks():
    for k in range(blk.size): tiempo[blk.a + k] = oido[blk.b + k][1:]
ok = sum(t is not None for t in tiempo); print(f"{D}: {ok}/{len(guion)} palabras del guion encontradas en el audio")
# las que no se encontraron se reparten entre sus vecinas
idx = [k for k, t in enumerate(tiempo) if t]
for k in range(len(tiempo)):
    if tiempo[k] is None:
        p = max([j for j in idx if j < k], default=None); n = min([j for j in idx if j > k], default=None)
        t0 = tiempo[p][1] if p is not None else 0.0; t1 = tiempo[n][0] if n is not None else dur
        pa = p if p is not None else -1; na = n if n is not None else len(tiempo)
        f0 = t0 + (t1 - t0) * (k - pa - 0.5) / (na - pa); tiempo[k] = (f0, f0 + 0.05)
# energía cada 10 ms para encontrar el silencio
hop = 160; rms = np.sqrt(np.convolve(audio ** 2, np.ones(480) / 480, mode="same"))[::hop]
n = len(G["lineas"]); lineas = [[tiempo[k] for k, (_, i) in enumerate(guion) if i == j] for j in range(n)]
cortes = [0.0]
for j in range(n - 1):
    g0 = lineas[j][-1][1]; g1 = lineas[j + 1][0][0]
    a, b = min(g0, g1) - 0.06, max(g0, g1) + 0.06
    ia, ib = max(0, int(a * 100)), min(len(rms) - 1, int(b * 100) + 1)
    k = ia + int(np.argmin(rms[ia:ib + 1])); cortes.append(round(k / 100, 3))
    print(f"corte {j}->{j + 1}: hueco {g0:.2f}-{g1:.2f}, corte en {k / 100:.2f}, nivel {rms[k]:.4f}")
cortes.append(round(dur, 3))
json.dump({"cortes": cortes, "palabras": [[[round(a, 3), round(b, 3)] for a, b in l] for l in lineas]}, open(f"{D}/alineado.json", "w"))
