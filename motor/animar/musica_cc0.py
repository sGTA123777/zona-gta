# Baja una pista alegre de FreePD (dominio público CC0: no pide crédito). Uso: python musica_cc0.py salida.mp3
import re, sys, requests, urllib.parse
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0"
for pag in ("https://freepd.com/comedy.php", "https://freepd.com/upbeat.php", "https://freepd.com/misc.php"):
    try:
        html = S.get(pag, timeout=30).text
    except Exception as e:
        print("no", pag, e); continue
    mp3 = re.findall(r'["\'](/?music/[^"\']+?\.mp3)["\']', html) or re.findall(r'["\'](https?://freepd\.com/music/[^"\']+?\.mp3)["\']', html)
    print(pag, len(mp3), mp3[:5])
    for m in mp3:
        url = urllib.parse.urljoin("https://freepd.com/", m)
        r = S.get(url, timeout=60)
        if r.ok and len(r.content) > 200000:
            open(sys.argv[1], "wb").write(r.content); print("música:", url); raise SystemExit(0)
raise SystemExit("sin pista")
