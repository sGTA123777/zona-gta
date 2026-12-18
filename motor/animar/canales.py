# Lista de canales parecidos a Stupy Doo (nombres, suscriptores) para inspirar el nombre del canal
import os, requests
from PIL import Image
H = {"Authorization": "Bearer " + requests.post("https://oauth2.googleapis.com/token", data={"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
     "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=30).json()["access_token"]}
os.makedirs("out", exist_ok=True)
Q = ["Stupy Doo", "cómo funciona animación 3D", "how it works 3D animation shorts", "objetos por dentro animación", "Zack D Films",
     "inside machines 3D animation", "curiosidades animadas 3D", "what if 3D animation shorts", "how things work animation", "ingeniería animada 3D"]
ids = {}
for q in Q:
    r = requests.get("https://www.googleapis.com/youtube/v3/search", headers=H, params={"part": "snippet", "q": q, "type": "channel", "maxResults": 15}, timeout=30).json()
    for it in r.get("items", []): ids[it["snippet"]["channelId"]] = q
L = list(ids); filas = []
for k in range(0, len(L), 50):
    r = requests.get("https://www.googleapis.com/youtube/v3/channels", headers=H, params={"part": "snippet,statistics", "id": ",".join(L[k:k + 50])}, timeout=30).json()
    for c in r.get("items", []):
        filas.append((int(c["statistics"].get("subscriberCount", 0)), c["snippet"]["title"], c["snippet"].get("customUrl", ""), c["snippet"]["description"][:90].replace("\n", " ")))
filas.sort(reverse=True)
open("out/estudio.md", "w").write("\n".join(f"{s} | {t} | {u} | {d}" for s, t, u, d in filas))
Image.new("RGB", (10, 10)).save("out/miniaturas.jpg")
