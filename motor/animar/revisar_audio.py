# Revisión del audio por código: Whisper vuelve a escuchar la voz ya armada y la compara con el guion.
# Si un corte se comió una palabra, aparece como "falta" con su segundo. Uso: GUION=... python revisar_audio.py voz_fit.wav salida.md
import json, os, re, sys, subprocess, unicodedata, difflib
import numpy as np
G = json.load(open(os.environ["GUION"])); wav, sal = sys.argv[1], sys.argv[2]
def norm(w): return "".join(c for c in unicodedata.normalize("NFD", w.lower()) if unicodedata.category(c) != "Mn")
subprocess.run(f"ffmpeg -v error -y -i {wav} -ar 16000 -ac 1 -f s16le /tmp/ra16.raw", shell=True, check=True)
audio = np.frombuffer(open("/tmp/ra16.raw", "rb").read(), dtype=np.int16).astype(np.float32) / 32768.0
from faster_whisper import WhisperModel
segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(audio, language=G.get("idioma", "es"), word_timestamps=True)
oido = [(t, x.start) for s in segs for x in s.words for t in re.findall(r"\w+", norm(x.word))]
guion = [norm(t) for l in G["lineas"] for t in re.findall(r"\w+", l["voz"])]
sm = difflib.SequenceMatcher(None, guion, [o for o, _ in oido], autojunk=False)
lineas = [f"# Audio {wav}: {sm.ratio() * 100:.0f}% igual al guion", ""]
for op, a1, a2, b1, b2 in sm.get_opcodes():
    if op == "equal": continue
    t = oido[min(b1, len(oido) - 1)][1] if oido else 0
    lineas.append(f"- {t:5.1f} s  {op}: guion «{' '.join(guion[a1:a2])}»  oído «{' '.join(o for o, _ in oido[b1:b2])}»")
open(sal, "w").write("\n".join(lineas) + "\n"); print("\n".join(lineas))
