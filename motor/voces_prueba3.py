import os, json, base64, time, requests, subprocess, glob
TXT = "GTA 6 escondió a las Tortugas Ninja, y casi nadie lo ha visto. Mira. Si vas de noche al canal del lago, el agua empieza a brillar verde… y de repente, salen cuatro tortuguitas caminando en fila. ¿Cuál era tu favorita?"
os.makedirs("out", exist_ok=True)
key = os.environ["GEMINI_KEY"].strip()
# 1) modelos TTS de Gemini disponibles
r = requests.get("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200", headers={"x-goog-api-key": key}).json()
tts = [m["name"].split("/")[-1] for m in r.get("models", []) if "tts" in m["name"]]
print("TTS models:", tts, flush=True)
def buscar(o):
    if isinstance(o, dict):
        d = o.get("data")
        if isinstance(d, str) and len(d) > 1000: return d
        o = list(o.values())
    if isinstance(o, list):
        for x in o:
            v = buscar(x)
            if v: return v
STY = "Speak like a real Latin American guy casually telling a friend a crazy thing he found in a game: relaxed, natural rhythm, genuine curiosity, small breaths and pauses, not an announcer."
for m in tts:
    if "flash" in m and "3.8" in m: continue
    for v in ["Puck", "Charon"]:
        body = {"model": m, "input": [{"type": "user_input", "content": [{"type": "text", "text": TXT, "annotations": [{"type": "speech_metadata", "style": STY}]}]}], "response_format": {"type": "audio"}, "generation_config": {"speech_config": [{"voice": v}]}}
        rr = requests.post("https://generativelanguage.googleapis.com/v1beta/interactions", headers={"x-goog-api-key": key, "Content-Type": "application/json"}, data=json.dumps(body), timeout=300)
        d = buscar(rr.json()) if rr.status_code == 200 else None
        print(m, v, rr.status_code, "" if d else rr.text[:150], flush=True)
        if d:
            open("/tmp/v.bin", "wb").write(base64.b64decode(d))
            subprocess.run(f"ffmpeg -v error -y -i /tmp/v.bin -ac 1 -ar 24000 out/{m}_{v}.mp3 || ffmpeg -v error -y -f s16le -ar 24000 -ac 1 -i /tmp/v.bin out/{m}_{v}.mp3", shell=True)
# 2) Edge neural voices (gratis)
for v in ["es-MX-JorgeNeural", "es-US-AlonsoNeural", "es-CO-GonzaloNeural"]:
    subprocess.run(["edge-tts", "--voice", v, "--rate=+8%", "--text", TXT, "--write-media", f"out/edge_{v}.mp3"]); print("edge", v, flush=True)
# 3) Chatterbox fine-tune latino
try:
    import torchaudio as ta
    from huggingface_hub import snapshot_download
    p = snapshot_download("ResembleAI/Chatterbox-Multilingual-es-mx-latam")
    print("files:", [os.path.relpath(f, p) for f in glob.glob(p + "/**", recursive=True)][:40], flush=True)
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    try: m = ChatterboxMultilingualTTS.from_local(p, device="cpu")
    except Exception as e:
        print("from_local fallo", repr(e)[:300]); m = ChatterboxMultilingualTTS.from_pretrained(device="cpu", t3_model="v3")
    for ex in (0.5, 0.7):
        w = m.generate(TXT, language_id="es", exaggeration=ex, cfg_weight=0.5)
        ta.save("/tmp/c.wav", w, m.sr); subprocess.run(f"ffmpeg -v error -y -i /tmp/c.wav out/chatterbox_latam_{ex}.mp3", shell=True); print("cb ok", ex, flush=True)
except Exception as e: print("chatterbox fallo", repr(e)[:500])
