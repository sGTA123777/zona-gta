#!/usr/bin/env python3
"""Publica el comentario del canal en un Short (API oficial) y avisa al celular (ntfy) para fijarlo.
jobs/comentar.txt: línea 1 = videoId, línea 2+ = texto del comentario."""
import os, sys, requests

L = open("jobs/comentar.txt", encoding="utf-8").read().strip().splitlines()
# formato A: línea 1 videoId, resto texto. formato B: varias líneas "videoId|texto"
P = [tuple(x.split("|", 1)) for x in L if "|" in x] or [(L[0].strip(), "\n".join(L[1:]).strip())]
tok = requests.post("https://oauth2.googleapis.com/token", data={
    "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
    "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=30).json()
if "access_token" not in tok:
    print("ERROR token:", tok.get("error"), tok.get("error_description")); sys.exit(1)
ch = requests.get("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true",
                  headers={"Authorization": "Bearer " + tok["access_token"]}, timeout=30).json().get("items", [{}])[0]
print("CANAL", ch.get("id"), ch.get("snippet", {}).get("title"))
if ch.get("id") != "UCGqoHKZfjCa0TL2ULDzI1CQ":
    print("ERROR canal equivocado: no se publica nada"); sys.exit(1)
def ya_esta(vid, texto):
    """12-dic: nunca repetir. True si el canal ya tiene un comentario con ese texto en el video."""
    r = requests.get("https://www.googleapis.com/youtube/v3/commentThreads", headers={"Authorization": "Bearer " + tok["access_token"]},
                     params={"part": "snippet", "videoId": vid, "maxResults": 100, "order": "time", "textFormat": "plainText"}, timeout=30)
    if r.status_code != 200:
        print("ERROR al revisar comentarios existentes:", r.status_code, r.text[:150], "-> no se publica para no duplicar"); return True
    norm = lambda t: " ".join((t or "").lower().split())
    for it in r.json().get("items", []):
        sn = it["snippet"]["topLevelComment"]["snippet"]
        if sn.get("authorChannelId", {}).get("value") == ch.get("id") and norm(sn.get("textOriginal") or sn.get("textDisplay")) == norm(texto):
            print("YA EXISTE, no se repite:", it["id"]); return True
    return False
for vid, texto in P:
 vid = vid.strip(); texto = texto.strip()
 if ya_esta(vid, texto): continue
 r = requests.post("https://www.googleapis.com/youtube/v3/commentThreads?part=snippet",
                  headers={"Authorization": "Bearer " + tok["access_token"]},
                  json={"snippet": {"videoId": vid, "topLevelComment": {"snippet": {"textOriginal": texto}}}},
                  timeout=30)
 j = r.json()
 if r.status_code != 200:
     print("ERROR comentario:", r.status_code, j.get("error", {}).get("message")); sys.exit(1)
 cid = j["id"]
 link = f"https://www.youtube.com/watch?v={vid}&lc={cid}"
 print("OK comentario", cid, link)
 # La app de YouTube abre con la cuenta que esté activa; Studio recuerda el canal ZONA GTA.
 studio = f"https://studio.youtube.com/video/{vid}/comments"
 requests.post("https://ntfy.sh/zonagta-pulines-7k3q", data=f"Fija el comentario (canal ZONA GTA): {texto[:80]}".encode(),
               headers={"Title": "ZONA GTA: fija el comentario", "Click": studio, "Tags": "pushpin",
                        "Actions": f"view, Abrir en Studio, {studio}; view, Ver en YouTube, {link}"}, timeout=30)
 print("OK aviso enviado")
