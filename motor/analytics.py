#!/usr/bin/env python3
"""Retención REAL de cada Short con la API de YouTube Analytics (permiso yt-analytics.readonly, 10-dic-2026).
Escribe jobs/analytics.md:  por Short -> vistas, vistas con interacción (engaged), % que se quedó viendo
(engaged/vistas ≈ "visto vs. deslizado": si es bajo, falló el GANCHO), % promedio visto y duración vista
(si es bajo, falló la RETENCIÓN), suscriptores ganados, likes, compartidos; y de dónde vienen las vistas.
Uso: python3 motor/analytics.py   (lo corre el workflow "canal", o sea motor/stats.sh)"""
import os, sys, datetime as dt, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from radar import token, get, videos, CANAL

A = "https://youtubeanalytics.googleapis.com/v2/reports"
HOY = dt.date.today()


def q(H, **p):
    p = {"ids": "channel==MINE", "startDate": (HOY - dt.timedelta(days=90)).isoformat(), "endDate": HOY.isoformat(), **p}
    r = requests.get(A, params=p, headers=H, timeout=60)
    if not r.ok: print("analytics", r.status_code, r.text[:300]); return None
    j = r.json(); cols = [c["name"] for c in j.get("columnHeaders", [])]
    return [dict(zip(cols, fila)) for fila in j.get("rows", [])]


def main():
    H = token()
    # lista de Shorts del canal (id, título, fecha)
    ch = get(H, "channels", part="contentDetails", id=CANAL)["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, pt = [], None
    while True:
        r = get(H, "playlistItems", part="contentDetails", playlistId=ch, maxResults=50, **({"pageToken": pt} if pt else {}))
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]; pt = r.get("nextPageToken")
        if not pt: break
    V = videos(H, ids)
    completas = "views,engagedViews,averageViewDuration,averageViewPercentage,subscribersGained,likes,shares,comments"
    filas = q(H, dimensions="video", metrics=completas, sort="-views", maxResults=200)
    if filas is None:   # por si alguna métrica no existe en esta versión de la API
        filas = q(H, dimensions="video", metrics="views,averageViewDuration,averageViewPercentage,subscribersGained,likes,shares", sort="-views", maxResults=200) or []
    por = {f["video"]: f for f in filas}
    L = [f"# Retención por Short — ZONA GTA — {HOY} (YouTube Analytics, últimos 90 días)", "",
         "**% se quedó** = vistas con interacción ÷ vistas (≈ visto vs. deslizado). <60 % = el GANCHO falló.",
         "**% visto** = cuánto del Short ve en promedio quien se queda. >90 % (con loop puede pasar de 100 %) = buena RETENCIÓN.", "",
         "publicado | vistas | % se quedó | % visto | seg vistos / dur | subs | likes | compartidos | título"]
    for v in sorted(V.values(), key=lambda v: v["pub"], reverse=True):
        f = por.get(v["id"], {})
        vis = f.get("views", 0); eng = f.get("engagedViews")
        quedo = f"{100 * eng / vis:.0f} %" if eng is not None and vis else "—"
        L.append(f"{(v['pub'] - dt.timedelta(hours=7)).strftime('%m-%d %H:%M')} | {vis:,} | {quedo} | {f.get('averageViewPercentage', 0):.0f} % | "
                 f"{f.get('averageViewDuration', 0):.0f}/{v['dur'] or 0} | {f.get('subscribersGained', 0)} | {f.get('likes', 0)} | {f.get('shares', 0)} | {v['titulo']}")
    fuentes = q(H, dimensions="insightTrafficSourceType", metrics="views", sort="-views") or []
    tot = sum(f["views"] for f in fuentes) or 1
    L += ["", "## De dónde vienen las vistas (todo el canal, 90 días)"] + [f"- {f['insightTrafficSourceType']}: {f['views']:,} ({100 * f['views'] / tot:.0f} %)" for f in fuentes]
    open("jobs/analytics.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L[:30]))


if __name__ == "__main__":
    main()
