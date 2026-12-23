# Concurso de voces: el mismo guion con varias voces, y un juez que las oye revueltas y sin nombre (dos rondas).
# jobs/voces.txt: "<etiqueta> <guion.json> Voz1,Voz2,... vN"  ->  release voces-<etiqueta> (mp3 de cada voz + jurado.json)
import os, json, base64, subprocess, requests, random, sys, time, re
E, GU, VS = open("jobs/voces.txt").read().split()[:3]; G = json.load(open(f"motor/animar/{GU}")); K = os.environ["GEMINI_KEY"].strip(); B = "https://generativelanguage.googleapis.com/v1beta"; HD = {"x-goog-api-key": K, "Content-Type": "application/json"}; os.makedirs("out", exist_ok=True)
TXT = "\n".join(l["voz"] for l in G["lineas"]); ESTILO = G["estilo"] + " " + G.get("ritmo", "")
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
def pro(voz, modelo="gemini-2.5-pro-preview-tts"):
    b = {"contents": [{"parts": [{"text": ESTILO + "\n\nLee exactamente este texto:\n" + TXT}]}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voz}}}}}
    return requests.post(f"{B}/models/{modelo}:generateContent", headers=HD, json=b, timeout=300)
hechas = []
R_ = "https://github.com/" + os.environ["GITHUB_REPOSITORY"] + f"/releases/download/voces-{E}/"
for v in VS.split(","):
    if v.startswith("ya:"):   # voz que ya se hizo en el concurso anterior
        n = v[3:]; a = requests.get(R_ + n + ".flac", timeout=120); open(f"out/{n}.flac", "wb").write(a.content); subprocess.run(f"ffmpeg -v error -y -i out/{n}.flac -af loudnorm=I=-16 -ar 44100 -b:a 128k out/{n}.mp3; ffmpeg -v error -y -i out/{n}.mp3 -ac 1 -b:a 64k /tmp/{n}.mp3", shell=True, check=True); hechas.append(n); continue
    p_, _, voz = v.rpartition(":"); voz = voz.split("#")[0]; MO = {"pro": "gemini-2.5-pro-preview-tts", "31": "gemini-3.1-flash-tts-preview", "lite": "gemini-3.8-flash-lite-tts", "25": "gemini-2.5-flash-preview-tts"}
    fn = (lambda x: pro(x, MO[p_])) if p_ else nuevo
    try: r = fn(voz)
    except Exception as e: print(v, e); continue
    d = buscar(r.json()) if r.status_code == 200 else None; print(v, r.status_code, "" if d else r.text[:200], flush=True)
    if not d: continue
    n = v.replace(":", "_").replace("#", "_"); open("/tmp/v.bin", "wb").write(base64.b64decode(d)); f = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
    subprocess.run(f"ffmpeg -v error -y -i /tmp/v.bin -af '{f}' -ar 48000 -ac 1 out/{n}.wav || ffmpeg -v error -y -f s16le -ar 24000 -ac 1 -i /tmp/v.bin -af '{f}' -ar 48000 out/{n}.wav", shell=True, check=True)
    subprocess.run(f"ffmpeg -v error -y -i out/{n}.wav -af loudnorm=I=-16 -ar 44100 -b:a 128k out/{n}.mp3; ffmpeg -v error -y -i out/{n}.mp3 -ac 1 -b:a 64k /tmp/{n}.mp3; ffmpeg -v error -y -i out/{n}.wav -c:a flac out/{n}.flac", shell=True); hechas.append(n); time.sleep(8)
import itertools
J = []; pts = {n: 0 for n in hechas}
for a, b in itertools.permutations(hechas, 2):   # duelo en los dos órdenes: así no gana la que se oye primero
    au = lambda n: {"inline_data": {"mime_type": "audio/mp3", "data": base64.b64encode(open(f"/tmp/{n}.mp3", "rb").read()).decode()}}
    P = [{"text": "Dos grabaciones de la misma historia en español. ¿Cuál suena MÁS a una persona real platicando (respiración, entonación que cambia, pausas naturales) y menos a locutor o a computadora? A:"}, au(a), {"text": "B:"}, au(b), {"text": "Responde solo JSON {\"gana\":\"A\" o \"B\",\"por\":\"\",\"mal_dichas\":\"\"}"}]
    for intento in range(3):
        r = requests.post(f"{B}/models/gemini-3.5-flash-lite:generateContent", headers=HD, json={"contents": [{"parts": P}], "generationConfig": {"temperature": 0}}, timeout=600)
        if r.status_code == 200:
            try: x = json.loads(re.search(r"\{.*\}", r.json()["candidates"][0]["content"]["parts"][0]["text"], re.S).group(0)); g = a if x["gana"].strip().upper().startswith("A") else b; pts[g] += 1; J.append(dict(A=a, B=b, gana=g, por=x.get("por"), mal=x.get("mal_dichas"))); break
            except Exception as e: print("juez", e)
        else: print(r.status_code, r.text[:100]); time.sleep(25)
    time.sleep(4)
json.dump(dict(puntos=pts, duelos=J), open("out/jurado.json", "w"), ensure_ascii=False, indent=1); print("PUNTOS", pts)
