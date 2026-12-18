# Baja una pista alegre de dominio público (CC0: no pide crédito). Uso: python musica_cc0.py salida.mp3
import re, sys, requests, urllib.parse
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
def probar(url):
    try:
        r = S.get(url, timeout=60)
        print("  ", r.status_code, len(r.content), url, flush=True)
        if r.ok and len(r.content) > 200000 and r.content[:3] in (b"ID3", b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"):
            open(sys.argv[1], "wb").write(r.content); print("música:", url, flush=True); return True
    except Exception as e: print("  error", url, e, flush=True)
    return False
for pag in ("https://freepd.com/comedy.php", "https://freepd.com/upbeat.php", "https://freepd.com/"):
    try:
        r = S.get(pag, timeout=30); html = r.text; print(pag, r.status_code, len(html), flush=True)
    except Exception as e:
        print("no", pag, e, flush=True); continue
    mp3 = re.findall(r'(?:href|src|data-src)=["\']([^"\']+?\.mp3)["\']', html, re.I) or re.findall(r'[\w/%.\-]+\.mp3', html)
    print("  mp3:", mp3[:8], flush=True)
    for m in mp3[:6]:
        if probar(urllib.parse.urljoin(pag, m)): raise SystemExit(0)
raise SystemExit("sin pista")
