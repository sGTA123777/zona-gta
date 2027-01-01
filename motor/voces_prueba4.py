# Muestras de TONO de voz para Shorts de terror/misterio (misma frase, distintos estilos y voces de Gemini)
import os, json, base64, subprocess, requests
TXT = "Rockstar acaba de matar el glitch de dinero de GTA 6… y no avisó. Tirabas la bolsa del botín, la mirabas, la levantabas… y valía más. Duró diecinueve días. Con la actualización de hoy, se acabó. Y la gente ya anda buscando otro. Suscríbete antes de que se te olvide que…"
# Opcional: jobs/voz_texto.txt (línea 1 = texto; línea 2 = estilo extra) para no editar este archivo en cada Short
if os.path.exists("jobs/voz_texto.txt"):
    _l = open("jobs/voz_texto.txt", encoding="utf-8").read().strip().splitlines()
    TXT = _l[0].strip(); EXTRA = " ".join(_l[1:]).strip()
else:
    EXTRA = ""
TXT = TXT.replace("GTA", "ge te a").replace("NPC", "ene pe ce")
key = os.environ["GEMINI_KEY"].strip(); os.makedirs("out", exist_ok=True); os.makedirs("raw", exist_ok=True)
EST = {
 "crimen": "A true-crime documentary narrator, man in his thirties, speaking neutral Latin American Spanish with no regional accent and no slang. Low, close to the microphone, calm and serious, quietly intense, as if revealing something the listener will not believe. Brisk natural pace, never shouting, never selling. A short breath before each reveal, and the very last sentence slower, with weight.",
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
pares = [("crimen","Orus"),("crimen","Iapetus"),("crimen","Charon")]
for e, v in pares:
    body = {"model": "gemini-3.8-flash-tts", "input": [{"type": "user_input", "content": [{"type": "text", "text": TXT, "annotations": [{"type": "speech_metadata", "style": (EST[e] + " " + EXTRA).strip()}]}]}],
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
