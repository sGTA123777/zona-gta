# Muestras de voz para VIDEOS LARGOS (misma frase): Gemini Orus y Charon con tono de narrador, y Microsoft (edge-tts, gratis)
import os, json, base64, subprocess, requests, asyncio
TXT = ("GTA 6 vendió más de cincuenta y ocho millones de copias en su primera semana. Pero lo más interesante no está en las cifras, "
       "sino en los detalles que Rockstar escondió por todo Leonida. Hoy te voy a enseñar veinticinco que casi nadie vio.")
G = TXT.replace("GTA", "ge te a")
ESTILO = ("A Mexican gaming YouTuber narrating a 10-minute video for his channel. Warm, clear, confident and natural, "
          "like talking to a friend, medium pace, small pauses between ideas, curiosity on the last sentence. Not an announcer, not reading.")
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
for n, voz in [("1_gemini_orus", "Orus"), ("2_gemini_charon", "Charon")]:
    body = {"model": "gemini-3.8-flash-tts", "input": [{"type": "user_input", "content": [{"type": "text", "text": G,
            "annotations": [{"type": "speech_metadata", "style": ESTILO}]}]}],
            "response_format": {"type": "audio"}, "generation_config": {"temperature": 1.2, "speech_config": [{"voice": voz}]}}
    d = None
    for _ in range(3):
        r = requests.post("https://generativelanguage.googleapis.com/v1beta/interactions",
                          headers={"x-goog-api-key": key, "Content-Type": "application/json"}, data=json.dumps(body), timeout=300)
        d = buscar(r.json()) if r.status_code == 200 else None
        if d: break
        __import__("time").sleep(25)
    print(n, r.status_code, "" if d else r.text[:300], flush=True)
    if d:
        open("/tmp/v.bin", "wb").write(base64.b64decode(d))
        subprocess.run(f"ffmpeg -v error -y -i /tmp/v.bin -ar 48000 -ac 1 -b:a 192k out/{n}.mp3 || "
                       f"ffmpeg -v error -y -f s16le -ar 24000 -ac 1 -i /tmp/v.bin -ar 48000 -b:a 192k out/{n}.mp3", shell=True)
import edge_tts
async def ms(n, voz):
    await edge_tts.Communicate(TXT, voz, rate="+5%").save(f"/tmp/{n}.mp3")
    subprocess.run(f"ffmpeg -v error -y -i /tmp/{n}.mp3 -ar 48000 -ac 1 -b:a 192k out/{n}.mp3", shell=True)
    print(n, "ok", flush=True)
for n, v in [("3_microsoft_jorge", "es-MX-JorgeNeural")]:
    try: asyncio.run(ms(n, v))
    except Exception as e: print(n, "falló", e)
