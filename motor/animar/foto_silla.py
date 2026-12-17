# Baja la foto de la silla monobloc de Wikipedia para comparar el modelo.
import requests, os
os.makedirs("out", exist_ok=True)
H = {"User-Agent": "zona-gta-bot/1.0 (render tests)"}
j = requests.get("https://en.wikipedia.org/api/rest_v1/page/summary/Monobloc_(chair)", headers=H, timeout=30).json()
u = j.get("originalimage", {}).get("source") or j.get("thumbnail", {}).get("source"); print("foto", u)
open("out/foto_silla.jpg", "wb").write(requests.get(u, headers=H, timeout=60).content)
