# Muestras de TONO de voz para Shorts de terror/misterio (misma frase, distintos estilos y voces de Gemini)
import os, json, base64, subprocess, requests
TXT = "En GTA 6, si matas a alguien que iba paseando a su perro… el perro no se va, eh. Se acerca despacito, le baja la cabeza… y ahí se queda. Luego se acuesta a su lado, como esperando a que se levante. Neta, Rockstar logró que un perro te haga sentir culpable."
TXT = TXT.replace("GTA", "ge te a")
key = os.environ["GEMINI_KEY"].strip(); os.makedirs("out", exist_ok=True)
EST = {
 "1_amigo": "A real 22-year-old guy from northern Mexico telling his friend, face to face, something that just happened to him in a game. Casual, imperfect, natural rhythm with real micro-pauses and breaths, slightly lower voice on the sad part. Not a narrator, not an announcer, not reading: just talking.",
 "2_impactado": "A young Mexican gamer still a bit shocked by what he saw, talking quietly to a friend. Natural, sincere, a little emotional, uneven pacing like real speech, small breath before the last line. Zero radio voice.",
 "3_tiktok": "Native Mexican Spanish content creator recording a quick voice note for TikTok, relaxed and conversational, warm, real intonation ups and downs, tiny hesitations. Sounds like a person, never like a text-to-speech.",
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
pares = [("1_amigo","Puck"),("1_amigo","Achird"),("2_impactado","Umbriel"),("2_impactado","Iapetus"),("3_tiktok","Puck"),("3_tiktok","Achird")]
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
