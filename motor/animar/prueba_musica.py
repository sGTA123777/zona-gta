import requests, re, os
os.makedirs("out", exist_ok=True)
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0"
h = S.get("https://freepd.com/", timeout=30).text
print("LINKS", re.findall(r'href=["\']([^"\']+)["\']', h)[:60], flush=True)
open("out/ok.txt", "w").write("ok")
