# Revisa si existen canales/cuentas con esos @ (YouTube, TikTok, Instagram) por código HTTP
import requests, os
os.makedirs("out", exist_ok=True); H = {"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US"}
N = [x.strip() for x in open("jobs/nombres.txt").read().split() if x.strip()]
L = []
for n in N:
    fila = [n]
    for base in ("https://www.youtube.com/@", "https://www.tiktok.com/@", "https://www.instagram.com/"):
        try:
            r = requests.get(base + n, headers=H, timeout=30, allow_redirects=True); t = r.text
            if "youtube" in base: e = "EXISTE" if r.status_code == 200 and '"channelId"' in t else ("libre" if r.status_code == 404 else f"? {r.status_code}")
            elif "tiktok" in base: e = "EXISTE" if '"uniqueId":"' + n.lower() in t.lower() or '"uniqueId":"' + n in t else ("libre?" if r.status_code in (200, 404) else f"? {r.status_code}")
            else: e = f"? {r.status_code}"
        except Exception as ex: e = "error"
        fila.append(e)
    L.append(" | ".join(fila)); print(L[-1])
open("out/nombres.txt", "w").write("\n".join(L))
