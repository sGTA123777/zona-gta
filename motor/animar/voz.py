# Voz del Short animado en UNA sola petición (el plan gratis de Gemini TTS da ~10 al día por modelo y ZONA GTA también los usa).
# Luego Whisper marca dónde empieza cada frase -> out/voz.wav + out/tiempos.json (inicio de cada plano).
import os, json, base64, subprocess, requests, time, re
os.makedirs("out", exist_ok=True)
G = json.load(open(os.environ.get("GUION", "motor/animar/guion.json"), encoding="utf-8"))
key = os.environ["GEMINI_KEY"].strip()
ESTILO = G.get("estilo", "Fun Mexican Spanish explainer narrator for a viral animated YouTube Short. Energetic, playful, natural.")
TXT = "\n".join(l["voz"] for l in G["lineas"])
VOZ = G.get("voz", "Orus")
def buscar(o):
    if isinstance(o, dict):
        d = o.get("data")
        if isinstance(d, str) and len(d) > 1000: return d
        o = list(o.values())
    if isinstance(o, list):
        for x in o:
            v = buscar(x)
            if v: return v
def interactions(model):
    body = {"model": model, "input": [{"type": "user_input", "content": [{"type": "text", "text": TXT,
            "annotations": [{"type": "speech_metadata", "style": ESTILO}]}]}],
            "response_format": {"type": "audio"}, "generation_config": {"temperature": 1.1, "speech_config": [{"voice": VOZ}]}}
    r = requests.post("https://generativelanguage.googleapis.com/v1beta/interactions", headers={"x-goog-api-key": key, "Content-Type": "application/json"},
                      data=json.dumps(body), timeout=300)
    print("tts", model, r.status_code, r.text[:160] if r.status_code != 200 else "", flush=True)
    return buscar(r.json()) if r.status_code == 200 else None
def generate(model):
    body = {"contents": [{"parts": [{"text": "Say in a fun, energetic, playful way, like a friend telling a crazy fact:\n" + TXT}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOZ}}}}}
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", headers={"x-goog-api-key": key}, json=body, timeout=300)
    print("tts", model, r.status_code, r.text[:160] if r.status_code != 200 else "", flush=True)
    return buscar(r.json()) if r.status_code == 200 else None
d = None
for fn, m in [(interactions, "gemini-3.8-flash-tts"), (generate, "gemini-3.8-flash-tts"), (generate, "gemini-2.5-flash-preview-tts"), (generate, "gemini-2.5-pro-preview-tts")]:
    try: d = fn(m)
    except Exception as e: print("falla", m, e)
    if d: break
if not d: raise SystemExit("Sin voz: se acabó la cuota gratis de TTS de hoy")
open("/tmp/v.bin", "wb").write(base64.b64decode(d)); open("out/voz_cruda.bin", "wb").write(base64.b64decode(d))
f = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
subprocess.run(f"ffmpeg -v error -y -i /tmp/v.bin -af '{f}' -ar 48000 -ac 1 out/voz.wav || ffmpeg -v error -y -f s16le -ar 24000 -ac 1 -i /tmp/v.bin -af '{f}' -ar 48000 out/voz.wav", shell=True, check=True)
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "out/voz.wav"]))
# alineación con Whisper: palabras con tiempo -> inicio de cada frase por conteo de palabras
from faster_whisper import WhisperModel
w = WhisperModel("small", device="cpu", compute_type="int8")
subprocess.run("ffmpeg -v error -y -i out/voz.wav -ar 16000 -ac 1 -f s16le /tmp/v16.raw", shell=True, check=True)
import numpy as np
audio = np.frombuffer(open("/tmp/v16.raw", "rb").read(), dtype=np.int16).astype(np.float32) / 32768.0
segs, _ = w.transcribe(audio, language=G.get("idioma", "es"), word_timestamps=True, initial_prompt=TXT)
pal = [x for s in segs for x in s.words]
cuenta = [len(re.findall(r"\w+", l["voz"])) for l in G["lineas"]]; tot = sum(cuenta)
inicios, duraciones, acum = [], [], 0
for i, c in enumerate(cuenta):
    a = round(acum / tot * len(pal)); b = max(a, round((acum + c) / tot * len(pal)) - 1); acum += c
    t0 = 0.0 if i == 0 else max(0.0, pal[a].start - 0.08) if a < len(pal) else dur
    t1 = pal[min(b, len(pal) - 1)].end if pal else dur
    inicios.append(round(t0, 3)); duraciones.append(round(max(0.3, t1 - t0), 3))
if len(pal) < 0.75 * tot:
    # Whisper entendió poco: cortar por los silencios más largos entre frases
    log = subprocess.run(f"ffmpeg -i out/voz.wav -af silencedetect=noise=-38dB:d=0.15 -f null -", shell=True, capture_output=True, text=True).stderr
    ss = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]; se = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    sil = sorted(zip(ss, se), key=lambda p: p[1] - p[0], reverse=True)[:len(cuenta) - 1]
    sil = sorted(sil)
    if len(sil) == len(cuenta) - 1:
        inicios = [0.0] + [round(e - 0.05, 3) for _, e in sil]
        fines = [round(s0 + 0.03, 3) for s0, _ in sil] + [round(dur, 3)]
        duraciones = [round(max(0.3, f - i), 3) for i, f in zip(inicios, fines)]
        print("alineado por silencios", sil)
total = round(dur + 0.7, 3)
json.dump({"inicios": inicios, "total": total, "duraciones": duraciones}, open("out/tiempos.json", "w"))
print("tiempos", inicios, total, "palabras", len(pal), tot)
