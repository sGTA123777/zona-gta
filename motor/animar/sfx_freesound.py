# Cambia los efectos sintéticos por sonidos reales de Freesound, SOLO licencia CC0 (no piden crédito).
# Uso: FREESOUND_API_KEY=... python sfx_freesound.py   -> sobrescribe /tmp/tac.wav, /tmp/golpe.wav, /tmp/whoosh.wav
# Si algo falla, se quedan los sintéticos (el video sale igual).
import json, os, subprocess, urllib.parse, urllib.request
KEY = os.environ.get("FREESOUND_API_KEY", "")
# nombre: (búsqueda, duración máx. del recorte en s, duración máx. del sonido original)
QUIERO = {"tac": ("heavy metal clank", 0.35, 2), "golpe": ("metal impact thud", 0.9, 4), "whoosh": ("whoosh swoosh", 0.6, 2),
          "splash": ("big water splash", 1.3, 4), "burbujas": ("underwater bubbles", 1.6, 6), "crujido": ("plastic crunch crush", 0.6, 3)}
usados = {}
def api(path, **q):
    q["token"] = KEY
    with urllib.request.urlopen(f"https://freesound.org/apiv2/{path}?{urllib.parse.urlencode(q)}", timeout=30) as r: return json.load(r)
if KEY:
    for nombre, (busca, corte, dmax) in QUIERO.items():
        try:
            r = api("search/text/", query=busca, filter=f'license:"Creative Commons 0" duration:[0.05 TO {dmax}]',
                    sort="rating_desc", fields="id,name,license,previews,duration", page_size=15)
            malas = ("coin", "key", "glass", "robot", "voice")   # que suene a lo que se ve: bloques de hierro, no monedas
            s = next(x for x in r["results"] if ("publicdomain/zero" in x["license"] or "Creative Commons 0" in x["license"]) and not any(m in x["name"].lower() for m in malas))
            mp3 = f"/tmp/fs_{nombre}.mp3"; urllib.request.urlretrieve(s["previews"]["preview-hq-mp3"], mp3)
            subprocess.run(f"ffmpeg -v error -y -i {mp3} -af 'silenceremove=start_periods=1:start_threshold=-45dB,atrim=0:{corte},afade=t=out:st={corte * 0.6}:d={corte * 0.4},loudnorm=I=-16' -ar 48000 -ac 1 /tmp/{nombre}.wav", shell=True, check=True)
            usados[nombre] = {"id": s["id"], "nombre": s["name"], "licencia": s["license"]}
        except Exception as e:
            print("freesound", nombre, "falló, queda el sintético:", e)
print("sonidos Freesound (CC0):", json.dumps(usados, ensure_ascii=False))
json.dump(usados, open("/tmp/sfx_freesound.json", "w"), ensure_ascii=False)
