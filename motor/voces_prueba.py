# Genera muestras de varias voces con el mismo guion para comparar
import os, json, base64, time, requests, subprocess
TXT = "GTA 6 escondió a las Tortugas Ninja, y casi nadie lo ha visto. Mira. Si vas de noche al canal del lago, el agua empieza a brillar verde… y de repente, salen cuatro tortuguitas caminando en fila. ¿Cuál era tu favorita?"
STYLE = "Native Mexican Spanish speaker, a real 20-something gamer telling a friend something wild he just saw in GTA 6. Natural storytelling, not an announcer: relaxed but excited, small pauses before the twist, casual Mexican intonation, imperfect and human."
os.makedirs("out", exist_ok=True)
key = os.environ["GEMINI_KEY"].strip()
def buscar(o):
    if isinstance(o, dict):
        d = o.get("data")
        if isinstance(d, str) and len(d) > 1000: return d
        o = list(o.values())
    if isinstance(o, list):
        for x in o:
            v = buscar(x)
            if v: return v
for v in ["Sadaltager", "Puck", "Fenrir", "Orus", "Charon", "Algenib", "Iapetus", "Umbriel", "Achird", "Zubenelgenubi"]:
    body = {"model": "gemini-3.8-flash-tts", "input": [{"type": "user_input", "content": [{"type": "text", "text": TXT, "annotations": [{"type": "speech_metadata", "style": STYLE}]}]}],
            "response_format": {"type": "audio"}, "generation_config": {"speech_config": [{"voice": v}]}}
    for i in range(3):
        r = requests.post("https://generativelanguage.googleapis.com/v1beta/interactions", headers={"x-goog-api-key": key, "Content-Type": "application/json"}, data=json.dumps(body), timeout=300)
        d = buscar(r.json()) if r.status_code == 200 else None
        if d: break
        print(v, r.status_code, r.text[:200]); time.sleep(15)
    if not d: continue
    open("/tmp/v.bin", "wb").write(base64.b64decode(d))
    subprocess.run(f"ffmpeg -v error -y -i /tmp/v.bin -ac 1 -ar 24000 out/gemini_{v}.mp3 || ffmpeg -v error -y -f s16le -ar 24000 -ac 1 -i /tmp/v.bin out/gemini_{v}.mp3", shell=True)
    print("ok", v, flush=True)
# Chatterbox (código abierto, gratis) con su voz por defecto en español
try:
    import torch, torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    t = time.time()
    for ex in (0.5, 0.8):
        w = m.generate(TXT, language_id="es", exaggeration=ex, cfg_weight=0.4)
        ta.save(f"out/chatterbox_ex{ex}.wav", w, m.sr)
        subprocess.run(f"ffmpeg -v error -y -i out/chatterbox_ex{ex}.wav out/chatterbox_ex{ex}.mp3 && rm out/chatterbox_ex{ex}.wav", shell=True)
    print("chatterbox ok, segundos:", round(time.time() - t), flush=True)
except Exception as e:
    print("chatterbox fallo:", repr(e)[:500])
