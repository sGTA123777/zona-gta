"""Pone público el Short del elevador en Professor Bolts (antes GTA 6 Moments) con su configuración."""
import json, sys
sys.path.insert(0, "clipping/links")
import links

TITULO = "What happens if every elevator cable snaps?"
DESC = ("Ever wondered what keeps an elevator from falling? We build one piece by piece, "
        "then cut every single cable to see what happens.\n\n#shorts #elevator #howitworks")
out = []
at = links.acceso("foltyn")
ch = links.yt(at, "GET", "channels", params={"part": "snippet,contentDetails", "mine": "true"})["items"][0]
out.append(f"Canal: {ch['snippet']['title']}")
up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
items = links.yt(at, "GET", "playlistItems", params={"part": "contentDetails", "playlistId": up, "maxResults": 10})["items"]
ids = ",".join(i["contentDetails"]["videoId"] for i in items)
vids = links.yt(at, "GET", "videos", params={"part": "snippet,status", "id": ids})["items"]
v = next((x for x in vids if "elevator" in x["snippet"]["title"].lower()), None)
if not v:
    out.append("No encontré el video del elevador: " + json.dumps([x["snippet"]["title"] for x in vids]))
else:
    body = {"id": v["id"],
            "snippet": {"title": TITULO, "description": DESC, "categoryId": "27",
                        "tags": ["elevator", "how it works", "engineering", "elevator cables", "safety brakes"],
                        "defaultLanguage": "en", "defaultAudioLanguage": "en"},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "embeddable": True}}
    r = links.yt(at, "PUT", "videos", params={"part": "snippet,status"}, json=body)
    out.append(f"Listo: https://youtube.com/shorts/{r['id']} -> {r['status']['privacyStatus']} «{r['snippet']['title']}»")
open("jobs/bolts_resultado.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
