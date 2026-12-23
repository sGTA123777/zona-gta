"""Pone la miniatura del Short del elevador en Professor Bolts."""
import sys, requests
sys.path.insert(0, "clipping/links")
import links

VID = "U7sDWcHj1Pk"
at = links.acceso("foltyn")
r = requests.post("https://www.googleapis.com/upload/youtube/v3/thumbnails/set",
                  params={"videoId": VID, "uploadType": "media"},
                  headers={"Authorization": "Bearer " + at, "Content-Type": "image/jpeg"},
                  data=open("jobs/bolts_miniatura.jpg", "rb").read(), timeout=60)
v = links.yt(at, "GET", "videos", params={"part": "status,snippet", "id": VID}).get("items", [])
msg = f"Video existe: {bool(v)} {v[0]['status'] if v else ''}\nMiniatura {VID}: HTTP {r.status_code} {r.text[:300]}"
open("jobs/bolts_resultado.md", "w").write(msg + "\n")
print(msg)
