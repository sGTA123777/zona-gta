# Voz del Short animado: una toma por frase (Gemini TTS, voz Orus) -> out/voz.wav + out/tiempos.json (inicio de cada plano).
import os, json, base64, subprocess, requests, time
os.makedirs("out", exist_ok=True)
G = json.load(open(os.environ.get("GUION", "motor/animar/guion.json"), encoding="utf-8"))
key = os.environ["GEMINI_KEY"].strip()
ESTILO = G.get("estilo", "Fun Mexican Spanish explainer narrator for a viral animated YouTube Short. Energetic, playful, fast but clear, "
         "big curiosity on questions, a little dramatic pause before the reveal. Not an announcer.")
def buscar(o):
    if isinstance(o, dict):
        d = o.get("data")
        if isinstance(d, str) and len(d) > 1000: return d
        o = list(o.values())
    if isinstance(o, list):
        for x in o:
            v = buscar(x)
            if v: return v
def tts(txt, path):
    body = {"model": "gemini-3.8-flash-tts", "input": [{"type": "user_input", "content": [{"type": "text", "text": txt,
            "annotations": [{"type": "speech_metadata", "style": ESTILO}]}]}],
            "response_format": {"type": "audio"}, "generation_config": {"temperature": 1.1, "speech_config": [{"voice": G.get("voz", "Orus")}]}}
    for _ in range(4):
        r = requests.post("https://generativelanguage.googleapis.com/v1beta/interactions", headers={"x-goog-api-key": key, "Content-Type": "application/json"},
                          data=json.dumps(body), timeout=300)
        d = buscar(r.json()) if r.status_code == 200 else None
        print("tts", r.status_code, "" if d else r.text[:200], flush=True)
        if d: break
        time.sleep(25)
    open("/tmp/v.bin", "wb").write(base64.b64decode(d))
    # recorta silencios de inicio/fin para que los planos queden pegados a la voz
    f = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
    subprocess.run(f"ffmpeg -v error -y -i /tmp/v.bin -af '{f}' -ar 48000 -ac 1 {path} || ffmpeg -v error -y -f s16le -ar 24000 -ac 1 -i /tmp/v.bin -af '{f}' -ar 48000 {path}", shell=True, check=True)
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
inicios, t, partes = [], 0.0, []
for i, l in enumerate(G["lineas"]):
    p = f"/tmp/l{i}.wav"; tts(l["voz"], p); d = dur(p)
    inicios.append(round(t, 3)); partes.append((p, d)); t += d + G.get("pausa", 0.3)
total = round(t + 0.6, 3)
lista = open("/tmp/lista.txt", "w")
subprocess.run("ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=mono -t %s /tmp/pausa.wav" % G.get("pausa", 0.3), shell=True, check=True)
for p, d in partes: lista.write(f"file '{p}'\nfile '/tmp/pausa.wav'\n")
lista.close()
subprocess.run("ffmpeg -v error -y -f concat -safe 0 -i /tmp/lista.txt -ar 48000 -ac 1 out/voz.wav", shell=True, check=True)
json.dump({"inicios": inicios, "total": total, "duraciones": [d for _, d in partes]}, open("out/tiempos.json", "w"))
print("tiempos", inicios, total)
