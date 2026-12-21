# 20-dic: Gemini VE y ESCUCHA los Shorts 3D más virales (desde el link de YouTube) y compara con nuestro elevador.
import os, requests, time, json
from PIL import Image
KEY = os.environ["GEMINI_KEY"]; os.makedirs("out", exist_ok=True)
H = {"Authorization": "Bearer " + requests.post("https://oauth2.googleapis.com/token", data={"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
     "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=30).json()["access_token"]}
V = ["0BZ1C83I2R4", "N1VSv7-h5Xc", "ob4_mDwWkM0", "W3NlT3SKkmQ", "Xq3042ZVzlY", "nr_T6HCr4oM", "7xS87iActkU", "YL7qMlHJgoc",
     "yBd26x_UPJ8", "njqfdJh7R5A", "zuZcxmBD610", "w_Wb83HZXkc", "MBghiGJ6Gso"]
# Stupy Doo: sus 3 Shorts más vistos
r = requests.get("https://www.googleapis.com/youtube/v3/search", headers=H, params={"part": "snippet", "q": "Stupy Doo", "type": "channel", "maxResults": 1}, timeout=30).json()
log = []
if r.get("items"):
    cid = r["items"][0]["id"]["channelId"]; log.append(f"Stupy Doo canal: {r['items'][0]['snippet']['title']} {cid}")
    s = requests.get("https://www.googleapis.com/youtube/v3/search", headers=H, params={"part": "snippet", "channelId": cid, "type": "video", "order": "viewCount", "maxResults": 4}, timeout=30).json()
    V = [i["id"]["videoId"] for i in s.get("items", [])] + V
NUESTRO = "U7sDWcHj1Pk"
st = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=H, params={"part": "snippet,statistics,contentDetails", "id": ",".join(V + [NUESTRO])}, timeout=30).json()
meta = {i["id"]: f'{i["snippet"]["channelTitle"]} | {i["snippet"]["title"]} | {int(i["statistics"].get("viewCount", 0)):,} vistas | {i["contentDetails"]["duration"]}' for i in st.get("items", [])}
P = """Eres un analista experto en YouTube Shorts virales. Mira y ESCUCHA este Short completo. Responde en español, conciso y concreto (máx. 300 palabras):
1. GANCHO: qué se ve y qué se oye exactamente en los primeros 3 segundos (texto en pantalla y primeras palabras textuales).
2. ESTRUCTURA: cada momento con segundo (0:00, 0:03...) y qué pasa. Duración total.
3. ESTILO VISUAL: tipo de 3D (realista, caricatura, low poly), personajes (¿humanos?, ¿cómo son?), cámara, colores, ritmo de cortes.
4. AUDIO: tipo de voz (IA o humana, tono, velocidad), música, efectos de sonido.
5. TEMA Y ÁNGULO: de qué trata y qué curiosidad o emoción explota. Fórmula del título.
6. POR QUÉ SE VOLVIÓ VIRAL: las 3 razones principales.
7. QUÉ COPIARÍA un canal nuevo de animación 3D hecha por computadora (Blender por código) para lograr lo mismo."""
def gem(parts, tries=2):
    for m in ["gemini-3.8-flash", "gemini-flash-latest", "gemini-3.5-flash-lite"]:
        for k in range(tries):
            try:
                x = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": KEY},
                                  json={"contents": [{"parts": parts}]}, timeout=600).json()
                if "candidates" in x: return x["candidates"][0]["content"]["parts"][0]["text"]
                log.append(f"{m}: {str(x)[:200]}")
                if x.get("error", {}).get("code") == 429: time.sleep(20)
                else: break
            except Exception as e: log.append(str(e)[:200]); time.sleep(10)
    return "(sin respuesta)"
an = []
for v in V + [NUESTRO]:
    extra = "" if v != NUESTRO else "\nESTE ES NUESTRO VIDEO (canal nuevo, 9 vistas). Sé duro: di exactamente por qué NO funcionó comparado con los Shorts virales de animación 3D."
    t = gem([{"file_data": {"file_uri": f"https://www.youtube.com/watch?v={v}"}}, {"text": P + extra}])
    an.append(f"## {meta.get(v, v)}\nhttps://youtube.com/shorts/{v}\n\n{t}\n"); print("listo", v, flush=True)
    open("out/estudio.md", "w").write("# Análisis parcial\n\n" + "\n".join(an)); time.sleep(4)
todo = "\n".join(an)
S = """Abajo están los análisis de Shorts de animación 3D con decenas de millones de vistas, y al final el de NUESTRO canal (Professor Bolts: tornillo de acero con lentes que explica cómo funcionan las cosas, Blender por código, voz IA, 49 s; 9 vistas).
Actúa como el mejor estratega de YouTube Shorts del mundo cuyo único objetivo es llegar a millones de vistas y monetizar lo más rápido posible. Responde en español, directo, sin relleno:
A. LOS 10 PATRONES que comparten los virales (gancho, duración, ritmo, voz, estilo, temas, títulos). Con ejemplos de los análisis.
B. DIAGNÓSTICO de nuestro canal: ¿el concepto (personaje tornillo + 'cómo funciona') sirve o hay que cambiarlo? ¿El estilo 3D sirve? Sé honesto.
C. RECOMENDACIÓN: el formato exacto que deberíamos hacer (concepto del canal, personaje o no, estilo visual, voz, duración, estructura segundo a segundo de un Short tipo). Debe ser producible en automático con Blender por código + voz IA + Gemini. Si conviene cambiar de idea de canal, propón la mejor alternativa parecida a lo que ya tenemos.
D. 30 IDEAS de Shorts concretas (título con emoji + gancho del segundo 1), ordenadas de más a menos potencial, basadas en lo que demostró millones de vistas.
E. REGLAS DE PRODUCCIÓN (checklist corto) para que cada video tenga chance de viralizarse."""
sint = gem([{"text": S + "\n\n" + todo}])
open("out/estudio.md", "w").write("# Estudio de Shorts 3D virales (Gemini vio y escuchó cada uno)\n\n" + sint + "\n\n---\n# Análisis por video\n\n" + todo + "\n\n<!-- log\n" + "\n".join(log) + "\n-->")
Image.new("RGB", (10, 10)).save("out/miniaturas.jpg")
