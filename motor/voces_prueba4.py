# Muestras de TONO de voz para Shorts de terror/misterio (misma frase, distintos estilos y voces de Gemini)
import os, json, base64, subprocess, requests
TXT = "Este robo en GTA 6 se hizo viral… porque nadie se dio cuenta. Entras como cliente. Abres la puerta de solo personal con una ganzúa. Apagas las cámaras… y borras la grabación. Sacas el código de la caja fuerte, llenas la bolsa… y sales caminando enfrente de los guardias. Suscríbete para más GTA 6."
TXT = TXT.replace("GTA", "ge te a").replace("NPC", "ene pe ce")
key = os.environ["GEMINI_KEY"].strip(); os.makedirs("out", exist_ok=True); os.makedirs("raw", exist_ok=True)
EST = {
 "gamer": "A 24-year-old Mexican gamer YouTuber with a slightly raspy, mid-low voice, telling his viewers something wild he just found in GTA 6. Energetic but relaxed, fast natural pace, real excitement in the voice, small laugh-like breath on the surprising part, short suspense pause before the reveal. Real person talking into his mic, not an announcer, not a narrator, not reading.",
}
VOCES = ["Puck", "Achird", "Umbriel", "Iapetus"]
def buscar(o):
    if isinstance(o, dict):
        d = o.get("data")
        if isinstance(d, str) and len(d) > 1000: return d
        o = list(o.values())
    if isinstance(o, list):
        for x in o:
            v = buscar(x)
            if v: return v
pares = [("gamer","Orus"),("gamer","Orus")]
for e, v in pares:
    body = {"model": "gemini-3.8-flash-tts", "input": [{"type": "user_input", "content": [{"type": "text", "text": TXT, "annotations": [{"type": "speech_metadata", "style": EST[e]}]}]}],
            "response_format": {"type": "audio"}, "generation_config": {"temperature": 1.5, "speech_config": [{"voice": v}]}}
    for intento in range(3):
        rr = requests.post("https://generativelanguage.googleapis.com/v1beta/interactions", headers={"x-goog-api-key": key, "Content-Type": "application/json"}, data=json.dumps(body), timeout=300)
        d = buscar(rr.json()) if rr.status_code == 200 else None
        if d: break
        __import__("time").sleep(25)
    print(e, v, rr.status_code, rr.text[:400] if rr.status_code!=200 else "", flush=True)
    if d:
        open("/tmp/v.bin", "wb").write(base64.b64decode(d))
        subprocess.run(f"ffmpeg -v error -y -i /tmp/v.bin -ac 1 -ar 24000 raw/{e}_{v}_{len(os.listdir('raw'))}.wav || ffmpeg -v error -y -f s16le -ar 24000 -ac 1 -i /tmp/v.bin raw/{e}_{v}_{len(os.listdir('raw'))}.wav", shell=True)
