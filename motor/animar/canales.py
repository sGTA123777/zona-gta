import os, requests, io, time
from PIL import Image
os.makedirs("out", exist_ok=True); H = {"User-Agent": "ZonaHistoriaRef/1.0 (https://github.com/sGTA123777/zona-gta)"}; L = []
def baja(u, n):
    try: im = Image.open(io.BytesIO(requests.get(u, headers=H, timeout=90).content)).convert("RGB"); L.append(f"{n} {im.size} {u[:140]}"); return im
    except Exception as e: L.append(f"{n} ERR {repr(e)[:80]}"); return Image.new("RGB", (600, 400))
def pag(t):
    r = requests.get("https://en.wikipedia.org/w/api.php", headers=H, params={"action": "query", "titles": t, "prop": "pageimages", "piprop": "original", "format": "json"}, timeout=60).json()
    return next(iter(r["query"]["pages"].values())).get("original", {}).get("source")
F = lambda a: f"https://commons.wikimedia.org/wiki/Special:FilePath/{a}?width=1000"
u = pag("Charles Joughin"); I = [("joughin", u)] if u else []
I += [("chaleco", F("Titanic%27s_life_jacket.jpg")), ("popa", F("Olympic_stern_and_rudder.jpg")), ("cubierta", F("Boat_Deck_of_Titanic.jpg")), ("botes", F("Lifeboats_on_Olympic_Boat_Deck.jpg")), ("barco", F("RMS_Titanic_3.jpg"))]
C = []
for n, x in I:
    im = baja(x, n); s = 700 / im.height; C.append(im.resize((int(im.width * s), 700))); time.sleep(1)
f1, f2 = C[:3], C[3:]; W = max(sum(i.width for i in f1), sum(i.width for i in f2)); S = Image.new("RGB", (W, 1400))
for k, f in enumerate((f1, f2)):
    x = 0
    for i in f: S.paste(i, (x, k * 700)); x += i.width
S.save("out/miniaturas.jpg", quality=88); open("out/estudio.md", "w").write("\n".join(L))
