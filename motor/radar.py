#!/usr/bin/env python3
"""Datos REALES de YouTube con la API oficial (mismo token que comentar/miniatura). Gratis, sin Gemini.

Uso:
  python3 motor/radar.py tendencias   -> jobs/competencia.md (Shorts de GTA 6 de 24 h / 7 días con vistas por hora)
  python3 motor/radar.py canal        -> jobs/canal_videos.tsv (mismo formato de siempre) + jobs/canal_stats.md

Por qué existe: yt-dlp en modo lista ya no trae vistas (salían "NA"/0) y la búsqueda de Google de Gemini
no tiene cuota (respondía sin internet). La API da vistas, likes, fecha exacta y suscriptores reales.
Cuota: tendencias ~36 llamadas a search.list + ~10 a videos/channels.list; canal ~5 unidades.
"""
import os, re, sys, time, json, datetime as dt, requests

API = "https://www.googleapis.com/youtube/v3/"
CANAL = "UCGqoHKZfjCa0TL2ULDzI1CQ"
OFICIAL = ("Rockstar", "IGN", "PlayStation", "Netflix", "Xbox", "GameSpot")
AHORA = dt.datetime.now(dt.timezone.utc)

# (consulta, idioma, país). Pocas y variadas: cada una se busca en 24 h y en 7 días.
Q = [("gta 6", "es", "MX"), ("gta 6 que pasa si", "es", "MX"), ("gta 6 lucia", "es", "MX"), ("gta 6 secreto", "es", "ES"),
     ("gta 6", "es", "AR"), ("gta 6", "en", "US"), ("gta 6 what happens if", "en", "US"), ("gta 6 funny", "en", "US"),
     ("gta 6 realistic", "en", "US"), ("gta 6 vs gta 5", "en", "US"), ("gta 6 npc", "en", "GB"), ("gta 6", "en", "IN"),
     ("gta 6", "pt", "BR"), ("gta 6", "fr", "FR"), ("gta 6", "de", "DE"), ("gta 6", "tr", "TR"), ("gta 6", "id", "ID"),
     ("gta 6", "ru", None)]


def token():
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=30).json()
    if "access_token" not in r:
        sys.exit(f"ERROR token: {r.get('error')} {r.get('error_description')}")
    return {"Authorization": "Bearer " + r["access_token"]}


def get(H, path, **p):
    for i in range(3):
        r = requests.get(API + path, params=p, headers=H, timeout=30)
        if r.ok:
            return r.json()
        print("API", path, r.status_code, r.text[:200], flush=True)
        if r.status_code in (400, 401, 403, 404):
            break
        time.sleep(5 * (i + 1))
    return {}


def dur_s(iso):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return None
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


ES = set("el la los las de del que en y por para con se lo su una pero como cuando si qué cómo esto este esta todo nadie nunca jugar juego".split())


def idioma(sn):
    """Idioma REAL del video (no el de la búsqueda): el que declara el canal, o se adivina por el título."""
    l = (sn.get("defaultAudioLanguage") or sn.get("defaultLanguage") or "")[:2].lower()
    if l:
        return l
    t = sn.get("title", "").lower()
    if re.search(r"[ñ¿¡áéíóú]", t) or len(ES & set(re.findall(r"[a-záéíóúñ]+", t))) >= 2:
        return "es?"
    if re.search(r"[\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7af\u0400-\u04ff\u0600-\u06ff\u0900-\u097f]", t):
        return "otro"
    return "?"


def videos(H, ids):
    out = {}
    ids = list(dict.fromkeys(ids))
    for i in range(0, len(ids), 50):
        for v in get(H, "videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]), maxResults=50).get("items", []):
            pub = dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
            horas = max((AHORA - pub).total_seconds() / 3600, 0.5)
            st = v.get("statistics", {})
            vistas = int(st.get("viewCount", 0))
            sn = v["snippet"]
            out[v["id"]] = dict(id=v["id"], titulo=sn["title"], idioma=idioma(sn), canal=v["snippet"]["channelTitle"],
                                canal_id=v["snippet"]["channelId"], pub=pub, horas=horas, vistas=vistas,
                                likes=int(st.get("likeCount", 0)), coms=int(st.get("commentCount", 0)),
                                dur=dur_s(v["contentDetails"].get("duration")), vph=vistas / horas,
                                edad=v["contentDetails"].get("contentRating", {}).get("ytRating") == "ytAgeRestricted")
    return out


def subs(H, cids):
    out = {}
    cids = list(dict.fromkeys(cids))
    for i in range(0, len(cids), 50):
        for c in get(H, "channels", part="statistics", id=",".join(cids[i:i + 50]), maxResults=50).get("items", []):
            out[c["id"]] = int(c.get("statistics", {}).get("subscriberCount", 0) or 0)
    return out


n = lambda x: f"{int(x):,}"


def tendencias(H):
    hallados = {}  # id -> (idioma, consulta)
    for q, lang, reg in Q:
        for horas in (24, 168):
            p = dict(part="snippet", type="video", q=q, videoDuration="short", order="viewCount", maxResults=50,
                     relevanceLanguage=lang, publishedAfter=(AHORA - dt.timedelta(hours=horas)).strftime("%Y-%m-%dT%H:%M:%SZ"))
            if reg:
                p["regionCode"] = reg
            for it in get(H, "search", **p).get("items", []):
                hallados.setdefault(it["id"]["videoId"], (lang, q))
    print("encontrados", len(hallados), flush=True)
    if not hallados:
        sys.exit("ERROR: la API no devolvió nada (¿cuota?)")
    V = videos(H, list(hallados))
    S = subs(H, [v["canal_id"] for v in V.values()])
    cortos = [v for v in V.values() if not any(o in v["canal"] for o in OFICIAL) and (v["dur"] or 0) <= 180]
    for v in cortos:
        v["q"] = hallados[v["id"]][1]
        v["lang"] = v["idioma"]
        v["subs"] = S.get(v["canal_id"], 0)
        v["outlier"] = v["vistas"] / max(v["subs"], 1)
    fila = lambda v: (f"{n(v['vistas'])} | {n(v['vph'])}/h | hace {v['horas']:.0f} h | {v['lang']} | {v['canal']} ({n(v['subs'])} subs, x{v['outlier']:.1f}) | "
                      f"{v['titulo']} | https://youtube.com/shorts/{v['id']}")
    H_ = "vistas | vistas por hora | publicado | idioma | canal (subs, vistas/subs) | título | link"
    hoy = sorted([v for v in cortos if v["horas"] <= 24], key=lambda x: -x["vph"])[:40]
    d2 = sorted([v for v in cortos if 24 < v["horas"] <= 48], key=lambda x: -x["vph"])[:25]
    sem = sorted([v for v in cortos if v["horas"] > 48], key=lambda x: -x["vistas"])[:40]
    es = sorted([v for v in cortos if v["lang"].startswith("es") and v["horas"] <= 72], key=lambda x: -x["vph"])[:20]
    out = sorted([v for v in cortos if v["horas"] <= 168 and v["subs"] < 200000], key=lambda x: -x["outlier"])[:20]
    hora_mx = (AHORA - dt.timedelta(hours=7)).strftime("%Y-%m-%d %H:%M")
    L = [f"# Shorts de GTA 6 que más pegan — {hora_mx} (Hermosillo) — API oficial de YouTube, datos reales", "",
         "Vistas por hora = qué está explotando AHORA. vistas/subs alto = pegó el TEMA, no el canal. Idioma: el que declara el video; 'es?' = adivinado por el título.",
         "OJO: la búsqueda trae algo de basura (videos que solo ponen #gta6); descártala al leer.", "",
         "## PEGANDO HOY: publicados hace 24 h o menos, por vistas por hora", H_] + [fila(v) for v in hoy] + \
        ["", "## AYER (24-48 h), por vistas por hora", H_] + [fila(v) for v in d2] + \
        ["", "## EN ESPAÑOL (72 h): para ver si un tema ya está saturado en español", H_] + [fila(v) for v in es] + \
        ["", "## OUTLIERS (7 días, canales <200k subs): el tema pegó más que el canal", H_] + [fila(v) for v in out] + \
        ["", "## ESTA SEMANA (2-7 días), por vistas", H_] + [fila(v) for v in sem]
    open("jobs/competencia.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L[:30]))
    # 11-dic: datos en JSON para motor/preparar.py (deja los mejores temas con sus clips ya bajados)
    corto = lambda v: {k: v.get(k) for k in ("id", "titulo", "canal", "vistas", "vph", "horas", "lang", "subs", "outlier", "dur")}
    json.dump({"hora": hora_mx, "hoy": [corto(v) for v in hoy], "ayer": [corto(v) for v in d2], "es": [corto(v) for v in es],
               "outliers": [corto(v) for v in out], "semana": [corto(v) for v in sem]}, open("jobs/radar.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0, default=str)


def canal(H):
    ch = get(H, "channels", part="contentDetails,statistics", id=CANAL).get("items", [{}])[0]
    up = ch.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
    if not up:
        sys.exit("ERROR: no encontré la lista de subidas del canal")
    ids, tok = [], None
    for _ in range(6):
        r = get(H, "playlistItems", part="contentDetails", playlistId=up, maxResults=50, **({"pageToken": tok} if tok else {}))
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
        tok = r.get("nextPageToken")
        if not tok:
            break
    V = sorted(videos(H, ids).values(), key=lambda v: v["pub"], reverse=True)
    # Mismo formato de siempre (otras partes lo leen): "id | N vistas | título"
    open("jobs/canal_videos.tsv", "w", encoding="utf-8").write(
        "".join(f"{v['id']} | {v['vistas']} vistas | {v['titulo']}\n" for v in sorted(V, key=lambda v: v["id"])))
    st = ch.get("statistics", {})
    hora_mx = (AHORA - dt.timedelta(hours=7)).strftime("%Y-%m-%d %H:%M")
    L = [f"# ZONA GTA — {hora_mx} (Hermosillo) — {n(st.get('subscriberCount', 0))} subs, {n(st.get('viewCount', 0))} vistas totales, {len(V)} videos", "",
         "publicado (Hermosillo) | vistas | vistas por hora | likes | comentarios | likes por 1000 vistas | 18+ | título | link"]
    for v in V:
        lpm = 1000 * v["likes"] / max(v["vistas"], 1)
        L.append(f"{(v['pub'] - dt.timedelta(hours=7)).strftime('%m-%d %H:%M')} | {n(v['vistas'])} | {n(v['vph'])}/h | {v['likes']} | {v['coms']} | {lpm:.0f} | {'SÍ' if v['edad'] else 'no'} | {v['titulo']} | https://youtube.com/shorts/{v['id']}")
    open("jobs/canal_stats.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L[:25]))


if __name__ == "__main__":
    modo = (sys.argv[1:] or ["tendencias"])[0]
    H = token()
    {"tendencias": tendencias, "canal": canal}[modo](H)
