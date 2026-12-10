#!/usr/bin/env python3
"""Casillas de YouTube Studio que Pulines quiere marcadas en cada Short (10-dic-2026), con la API oficial:
  - Restricción de edad: NO (no se toca: por defecto ningún video está restringido; la API no la cambia)
  - Promoción pagada: NO   -> paidProductPlacementDetails.hasPaidProductPlacement = false
  - Uso de IA: SÍ          -> status.containsSyntheticMedia = true
  - Hecho para niños: NO   -> status.selfDeclaredMadeForKids = false
Uso: python3 motor/ajustes.py VIDEO_ID [VIDEO_ID...]   (miniatura.py lo llama solo con cada video)
     python3 motor/ajustes.py --todos                  (todos los videos del canal; workflow "ajustes")"""
import os, sys, requests

API = "https://www.googleapis.com/youtube/v3/videos"


def token():
    return requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=30).json()["access_token"]


def ajustar(vid, tok):
    H = {"Authorization": "Bearer " + tok}
    it = requests.get(API, params={"part": "status,paidProductPlacementDetails", "id": vid}, headers=H, timeout=30).json().get("items", [])
    if not it:
        print("ajustes: no encontré", vid); return False
    st = it[0]["status"]
    nuevo = {k: st[k] for k in ("privacyStatus", "license", "embeddable", "publicStatsViewable", "publishAt") if k in st}
    nuevo.update(containsSyntheticMedia=True, selfDeclaredMadeForKids=False)
    body = {"id": vid, "status": nuevo, "paidProductPlacementDetails": {"hasPaidProductPlacement": False}}
    r = requests.put(API, params={"part": "status,paidProductPlacementDetails"}, headers=H, json=body, timeout=30)
    ok = r.status_code == 200
    print(("ajustes OK" if ok else f"ajustes ERROR {r.status_code} {r.text[:300]}"), vid,
          "IA=sí, promoción pagada=no, para niños=no, restricción de edad=no")
    return ok


def todos(tok):
    H = {"Authorization": "Bearer " + tok}
    up = requests.get("https://www.googleapis.com/youtube/v3/channels", params={"part": "contentDetails", "id": "UCGqoHKZfjCa0TL2ULDzI1CQ"},
                      headers=H, timeout=30).json()["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, pt = [], None
    while True:
        r = requests.get("https://www.googleapis.com/youtube/v3/playlistItems", params={"part": "contentDetails", "playlistId": up,
                         "maxResults": 50, **({"pageToken": pt} if pt else {})}, headers=H, timeout=30).json()
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
        pt = r.get("nextPageToken")
        if not pt: return ids


if __name__ == "__main__":
    t = token()
    ids = todos(t) if sys.argv[1:] == ["--todos"] else sys.argv[1:]
    ok = sum(bool(ajustar(v, t)) for v in ids)
    print(f"listo: {ok} de {len(ids)} videos ajustados")
