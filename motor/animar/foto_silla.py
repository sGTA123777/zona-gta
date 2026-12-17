# Baja la foto de la silla monobloc de Wikipedia para comparar el modelo.
import requests, os
os.makedirs("out", exist_ok=True)
H = {"User-Agent": "ZonaGtaRenderBot/1.0 (https://github.com/sGTA123777/zona-gta) python-requests"}
j = requests.get("https://en.wikipedia.org/api/rest_v1/page/summary/Monobloc_(chair)", headers=H, timeout=30).json()
u = "https://upload.wikimedia.org/wikipedia/commons/thumb/2/2e/White_Monobloc_chair.jpg/800px-White_Monobloc_chair.jpg"; print("foto", u)
open("out/foto_silla.jpg", "wb").write(requests.get(u, headers=H, timeout=60).content)
