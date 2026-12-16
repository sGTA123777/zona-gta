#!/usr/bin/env python3
"""Borra comentarios con la cuenta del token (jobs/borrar_comentarios.txt, uno por línea):
  <id_comentario>          borra ese comentario
  duplicados <videoId>     borra los comentarios del canal REPETIDOS (mismo texto) en ese video y deja el más viejo"""
import os, requests
L = [l.split() for l in open("jobs/borrar_comentarios.txt") if l.strip() and not l.startswith("#")]
t = requests.post("https://oauth2.googleapis.com/token", data={"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                  "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=30).json()["access_token"]
H = {"Authorization": "Bearer " + t}
yo = requests.get("https://www.googleapis.com/youtube/v3/channels", params={"part": "id", "mine": "true"}, headers=H, timeout=30).json()["items"][0]["id"]
ids = []
for p in L:
    if p[0] != "duplicados": ids.append(p[0]); continue
    r = requests.get("https://www.googleapis.com/youtube/v3/commentThreads", headers=H, timeout=30,
                     params={"part": "snippet", "videoId": p[1], "maxResults": 100, "order": "time", "textFormat": "plainText"}).json()
    vistos = {}
    for it in sorted(r.get("items", []), key=lambda i: i["snippet"]["topLevelComment"]["snippet"]["publishedAt"]):
        sn = it["snippet"]["topLevelComment"]["snippet"]
        if sn.get("authorChannelId", {}).get("value") != yo: continue
        k = " ".join(sn.get("textOriginal", "").lower().split())
        if k in vistos: ids.append(it["id"]); print("DUPLICADO", it["id"], sn["publishedAt"], k[:60], "(se queda", vistos[k] + ")")
        else: vistos[k] = it["id"]
for c in ids:
    r = requests.delete("https://www.googleapis.com/youtube/v3/comments", params={"id": c}, headers=H, timeout=30)
    print("BORRADO" if r.status_code == 204 else f"ERROR {r.status_code} {r.text[:150]}", c)
if not ids: print("Nada que borrar")
