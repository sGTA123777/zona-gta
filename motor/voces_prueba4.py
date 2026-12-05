# Muestras de TONO de voz para Shorts de terror/misterio (misma frase, distintos estilos y voces de Gemini)
import os, json, base64, subprocess, requests
TXT = "No mucha gente lo sabe, pero dentro de GTA 6 hay otro juego escondido… y es de terror. Si encuentras las once notas… se abre una puerta en el muelle… que no lleva a ningún lado. La cruzas… y apareces en la cabaña del creador."
TXT = TXT.replace("GTA", "ge te a")
key = os.environ["GEMINI_KEY"].strip(); os.makedirs("out", exist_ok=True)
EST = {
 "1_susurro": "Native Mexican Spanish speaker. Half-whispering close to the microphone, like telling a scary secret at night so nobody else hears. Low, breathy, intimate, slow, tense pauses before each reveal. Not theatrical.",
 "2_amigo_miedo": "Native Mexican Spanish speaker, a 20-something guy telling his friend a creepy thing he found in a game, speaking quietly because it gives him chills. Natural, conversational, a bit nervous, genuine, not an announcer.",
 "3_creepypasta": "Native Mexican Spanish storyteller of horror stories (creepypasta narrator). Deep, calm, low voice, slow and steady, dark and serious, short dramatic pauses. No shouting.",
 "4_intriga_rapida": "Native Mexican Spanish speaker, quiet but energetic, like a gamer revealing a hidden secret fast to keep you hooked: low volume, quick rhythm, tension rises, slight awe at the end.",
}
VOCES = ["Sadaltager", "Charon", "Enceladus", "Algenib"]
def buscar(o):
    if isinstance(o, dict):
        d = o.get("data")
        if isinstance(d, str) and len(d) > 1000: return d
        o = list(o.values())
    if isinstance(o, list):
        for x in o:
            v = buscar(x)
            if v: return v
pares = [(e, v) for e in EST for v in VOCES[:2]] + [("1_susurro", "Enceladus"), ("3_creepypasta", "Algenib"), ("2_amigo_miedo", "Enceladus")]
for e, v in pares:
    body = {"model": "gemini-3.8-flash-tts", "input": [{"type": "user_input", "content": [{"type": "text", "text": TXT, "annotations": [{"type": "speech_metadata", "style": EST[e]}]}]}],
            "response_format": {"type": "audio"}, "generation_config": {"temperature": 1.5, "speech_config": [{"voice": v}]}}
    for intento in range(3):
        rr = requests.post("https://generativelanguage.googleapis.com/v1beta/interactions", headers={"x-goog-api-key": key, "Content-Type": "application/json"}, data=json.dumps(body), timeout=300)
        d = buscar(rr.json()) if rr.status_code == 200 else None
        if d: break
    print(e, v, rr.status_code, flush=True)
    if d:
        open("/tmp/v.bin", "wb").write(base64.b64decode(d))
        subprocess.run(f"ffmpeg -v error -y -i /tmp/v.bin -ac 1 -ar 24000 out/{e}_{v}.mp3 || ffmpeg -v error -y -f s16le -ar 24000 -ac 1 -i /tmp/v.bin out/{e}_{v}.mp3", shell=True)
