# Concurso de voces: el mismo guion con varias voces, y un juez que las oye revueltas y sin nombre (dos rondas).
# jobs/voces.txt: "<etiqueta> <guion.json> Voz1,Voz2,... vN"  ->  release voces-<etiqueta> (mp3 de cada voz + jurado.json)
import os, json, base64, subprocess, requests, random, sys, time, re
E, GU, VS = open("jobs/voces.txt").read().split()[:3]; G = json.load(open(f"motor/animar/{GU}")); K = os.environ["GEMINI_KEY"].strip(); B = "https://generativelanguage.googleapis.com/v1beta"; HD = {"x-goog-api-key": K, "Content-Type": "application/json"}; os.makedirs("out", exist_ok=True)
TXT = "\n".join(l["voz"] for l in G["lineas"]); ESTILO = G["estilo"]
try: print("modelos tts:", [m["name"] for m in requests.get(f"{B}/models?pageSize=300", headers=HD, timeout=60).json()["models"] if "tts" in m["name"]], flush=True)
except Exception as e: print(e)
def buscar(o):
    if isinstance(o, dict):
        d = o.get("data")
        if isinstance(d, str) and len(d) > 1000: return d
        o = list(o.values())
    if isinstance(o, list):
        for x in o:
            v = buscar(x)
            if v: return v
def nuevo(voz):
    b = {"model": "gemini-3.8-flash-tts", "input": [{"type": "user_input", "content": [{"type": "text", "text": TXT, "annotations": [{"type": "speech_metadata", "style": ESTILO}]}]}], "response_format": {"type": "audio"}, "generation_config": {"temperature": 1.0, "speech_config": [{"voice": voz}]}}
    return requests.post(f"{B}/interactions", headers=HD, json=b, timeout=300)
def pro(voz):
    b = {"contents": [{"parts": [{"text": ESTILO + "\n\nLee exactamente este texto:\n" + TXT}]}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voz}}}}}
    return requests.post(f"{B}/models/gemini-2.5-pro-preview-tts:generateContent", headers=HD, json=b, timeout=300)
hechas = []
for v in VS.split(","):
    fn, voz = (pro, v[4:]) if v.startswith("pro:") else (nuevo, v)
    try: r = fn(voz)
    except Exception as e: print(v, e); continue
    d = buscar(r.json()) if r.status_code == 200 else None; print(v, r.status_code, "" if d else r.text[:200], flush=True)
    if not d: continue
    n = v.replace(":", "_"); open("/tmp/v.bin", "wb").write(base64.b64decode(d)); f = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
    subprocess.run(f"ffmpeg -v error -y -i /tmp/v.bin -af '{f}' -ar 48000 -ac 1 out/{n}.wav || ffmpeg -v error -y -f s16le -ar 24000 -ac 1 -i /tmp/v.bin -af '{f}' -ar 48000 out/{n}.wav", shell=True, check=True)
    subprocess.run(f"ffmpeg -v error -y -i out/{n}.wav -af loudnorm=I=-16 -ar 44100 -b:a 128k out/{n}.mp3; ffmpeg -v error -y -i out/{n}.mp3 -ac 1 -b:a 64k /tmp/{n}.mp3; ffmpeg -v error -y -i out/{n}.wav -c:a flac out/{n}.flac", shell=True); hechas.append(n); time.sleep(8)
J = []
for ronda in range(3):
    o = hechas[:]; random.Random(ronda + 5).shuffle(o); P = [{"text": "Vas a oír varias grabaciones de la MISMA historia. Algunas pueden ser de una persona y otras de computadora. Eres director de doblaje mexicano, muy exigente. Para cada una da: humano (0-100: respiración, entonación que cambia, pausas con sentido, nada de sonsonete), gancho (0-100: dan ganas de seguir oyendo), acento (mexicano/neutro/español/extranjero), errores (palabras mal dichas o cortes raros). Usa toda la escala y no repitas calificaciones. Responde SOLO un JSON: lista de {\"n\":número,\"humano\":,\"gancho\":,\"acento\":\"\",\"errores\":\"\",\"nota\":\"\"}."}]
    for i, n in enumerate(o): P += [{"text": f"Grabación {i + 1}:"}, {"inline_data": {"mime_type": "audio/mp3", "data": base64.b64encode(open(f"/tmp/{n}.mp3", "rb").read()).decode()}}]
    for m in ("gemini-3.8-flash", "gemini-flash-latest", "gemini-3.5-flash-lite"):
        try: r = requests.post(f"{B}/models/{m}:generateContent", headers=HD, json={"contents": [{"parts": P}]}, timeout=600)
        except Exception as e: print(e); continue
        if r.status_code != 200: print(m, r.status_code, r.text[:120]); continue
        t = "".join(x.get("text", "") for x in r.json()["candidates"][0]["content"]["parts"])
        try: L = json.loads(re.search(r"\[.*\]", t, re.S).group(0)); J.append(dict(modelo=m, notas={o[int(x["n"]) - 1]: x for x in L})); break
        except Exception as e: print("juez", e, t[:200])
json.dump(J, open("out/jurado.json", "w"), ensure_ascii=False, indent=1); print(json.dumps(J, ensure_ascii=False)[:6000])
