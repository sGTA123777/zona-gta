#!/usr/bin/env python3
"""Tablero de vistas de TODOS los canales en un solo lugar (gratis, sin Claude).

Lo corre .github/workflows/tablero.yml cada 30 min. Escribe en la carpeta de salida (por defecto ./out):
  datos.json      -> lo que muestra la página (index.html)
  historial.json  -> fotos de vistas por cuenta y por video, para calcular "vistas en 24 h"

Fuentes:
  YouTube: API oficial (mismo token que radar.py). ~8 unidades por corrida (~400 al día).
  TikTok:  página pública del perfil (totales) + yt-dlp (vistas por video). Si TikTok bloquea, queda el último dato.
  Instagram: perfil público (web_profile_info). Si Instagram bloquea, queda el último dato.
Uso: python3 tablero/tablero.py [carpeta_salida]
"""
import os, re, sys, json, time, subprocess, datetime as dt
import requests

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motor"))

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
AHORA = dt.datetime.now(dt.timezone.utc)
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

# Campañas de Content Rewards: qué cuenta como "ya pasó el mínimo".
CAMP = {
    "foltyn": {"nombre": "Foltyn", "vistas": 1000, "inter": None},          # meta propia de San
    "prime": {"nombre": "Prime Video", "vistas": 3000, "inter": 0.35},     # 3k vistas y 0.35 % interacción
}

CUENTAS = [
    {"id": "es", "nombre": "Shorts en español", "plataforma": "youtube", "canal": "UCGqoHKZfjCa0TL2ULDzI1CQ",
     "url": "https://studio.youtube.com/", "camp": None},
    {"id": "foltyn", "nombre": "Clips Foltyn", "plataforma": "youtube", "canal": "UCR6saDKyQyG1uK2DaESsBkA",
     "url": "https://studio.youtube.com/", "camp": "foltyn"},
    {"id": "pm_yt", "nombre": "Perfectos Mentirosos", "plataforma": "youtube", "titulo": "Perfectos Mentirosos Fan", "canal": "UC_pCWxUcRU4CGbS114Eq03Q",
     "url": "https://studio.youtube.com/", "camp": "prime"},
    {"id": "pm_tt", "nombre": "Perfectos Mentirosos", "plataforma": "tiktok", "usuario": "perfectosmentirosos.fan",
     "url": "https://www.tiktok.com/@perfectosmentirosos.fan", "camp": "prime"},
    {"id": "pm_ig", "nombre": "Perfectos Mentirosos", "plataforma": "instagram", "usuario": "perfectosmentirosos.fan",
     "url": "https://www.instagram.com/perfectosmentirosos.fan/", "camp": "prime"},
]


def leer(nombre, defecto):
    try:
        return json.load(open(os.path.join(OUT, nombre), encoding="utf-8"))
    except Exception:
        return defecto


def inter(v):
    if not v.get("vistas"):
        return 0.0
    return 100.0 * (v.get("likes", 0) + v.get("coms", 0) + v.get("shares", 0)) / v["vistas"]


# ---------------- YouTube ----------------
def youtube(cuentas):
    from radar import token, get, videos
    H = token()
    ids_g = leer("ids.json", {})
    for c in cuentas:
        if "canal" not in c:
            if ids_g.get(c["id"]):
                c["canal"] = ids_g[c["id"]]
                continue
            cid = canal_de_buffer()
            if cid:
                c["canal"] = ids_g[c["id"]] = cid
                print("canal desde Buffer:", cid)
                continue
            # 12-dic: el handle @PerfectosMentirososFan era de otra cuenta (FUNNIMALS). Busco por nombre exacto una sola vez (100 unidades).
            r = get(H, "search", part="snippet", q=c["titulo"], type="channel", maxResults=10)
            for it in r.get("items", []):
                if it["snippet"]["title"].strip().lower() == c["titulo"].lower():
                    c["canal"] = ids_g[c["id"]] = it["snippet"]["channelId"]
                    print("canal encontrado:", c["titulo"], c["canal"])
                    break
    json.dump(ids_g, open(os.path.join(OUT, "ids.json"), "w"))
    ids = [c["canal"] for c in cuentas if c.get("canal")]
    info = {i["id"]: i for i in get(H, "channels", part="snippet,statistics,contentDetails", id=",".join(ids)).get("items", [])}
    for c in cuentas:
        i = info.get(c.get("canal"))
        if not i:
            c["error"] = "No encontré el canal"
            continue
        st = i.get("statistics", {})
        c["seguidores"] = int(st.get("subscriberCount", 0) or 0)
        c["vistas_total"] = int(st.get("viewCount", 0) or 0)
        c["n_videos"] = int(st.get("videoCount", 0) or 0)
        up = i["contentDetails"]["relatedPlaylists"]["uploads"]
        r = get(H, "playlistItems", part="contentDetails", playlistId=up, maxResults=50)
        vids = [x["contentDetails"]["videoId"] for x in r.get("items", [])]
        V = videos(H, vids) if vids else {}
        c["videos"] = [{"id": v["id"], "titulo": v["titulo"], "url": f"https://youtube.com/shorts/{v['id']}",
                        "pub": v["pub"].isoformat(), "vistas": v["vistas"], "likes": v["likes"], "coms": v["coms"],
                        "shares": 0, "dur": v["dur"], "thumb": f"https://i.ytimg.com/vi/{v['id']}/mqdefault.jpg"}
                       for v in sorted(V.values(), key=lambda v: v["pub"], reverse=True)]
        if c["id"] == "es":
            try:
                retencion(H, c)
            except Exception as e:
                print("retención falló:", e)


def retencion(H, c):
    """Retención REAL (YouTube Analytics, últimos 90 días). El token es del canal de Shorts en español."""
    hoy = dt.date.today()
    r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", headers=H, timeout=60, params={
        "ids": "channel==MINE", "startDate": (hoy - dt.timedelta(days=90)).isoformat(), "endDate": hoy.isoformat(),
        "dimensions": "video", "metrics": "views,engagedViews,averageViewPercentage,averageViewDuration,subscribersGained,shares",
        "sort": "-views", "maxResults": 200})
    if not r.ok:
        print("analytics", r.status_code, r.text[:200]); return
    j = r.json(); cols = [h["name"] for h in j.get("columnHeaders", [])]
    por = {f[0]: dict(zip(cols, f)) for f in j.get("rows", [])}
    for v in c["videos"]:
        a = por.get(v["id"])
        if a:
            v["retencion"] = round(a["averageViewPercentage"], 1)          # % del Short que ven en promedio
            v["se_quedo"] = round(100 * a["engagedViews"] / a["views"], 1) if a["views"] else None   # % que no deslizó
            v["subs"] = a["subscribersGained"]
            v["shares"] = a["shares"]


def canal_de_buffer():
    """El canal de YouTube conectado a la cuenta 1 de Buffer ES el de Perfectos Mentirosos Fan."""
    key = os.environ.get("BUFFER_API_KEY")
    if not key:
        return None
    def gql(q, v=None):
        r = requests.post("https://api.buffer.com", json={"query": q, "variables": v or {}},
                          headers={"Authorization": f"Bearer {key}"}, timeout=60).json()
        if r.get("errors"):
            print("buffer:", str(r["errors"])[:300])
        return r.get("data") or {}
    org = gql("query{ account{ organizations{ id } } }").get("account", {}).get("organizations", [{}])[0].get("id")
    if not org:
        return None
    for campos in ("id name service serviceId", "id name service externalLink"):
        chs = gql("query($o:OrganizationId!){ channels(input:{organizationId:$o}){ %s } }" % campos, {"o": org}).get("channels")
        for ch in chs or []:
            if ch.get("service") == "youtube":
                m = re.search(r"UC[\w-]{22}", (ch.get("serviceId") or "") + " " + (ch.get("externalLink") or ""))
                print("buffer youtube:", ch)
                if m:
                    return m.group(0)
    return None


# ---------------- TikTok ----------------
def tiktok(c):
    u = c["usuario"]
    r = requests.get(f"https://www.tiktok.com/@{u}", headers={"User-Agent": UA, "Accept-Language": "es-MX,es;q=0.9"}, timeout=30)
    m = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', r.text, re.S)
    if m:
        d = (json.loads(m.group(1)) or {}).get("__DEFAULT_SCOPE__") or {}
        st = ((d.get("webapp.user-detail") or {}).get("userInfo") or {}).get("stats") or {}
        if st:
            c["seguidores"] = st.get("followerCount", 0)
            c["likes_total"] = st.get("heartCount", st.get("heart", 0))
            c["n_videos"] = st.get("videoCount", 0)
    if "seguidores" not in c:
        c["error"] = f"TikTok no dio el perfil esta vez (HTTP {r.status_code})"
    # vistas por video con yt-dlp (sin descargar nada). 
    j, err = {}, ""
    try:
        p = subprocess.run(["yt-dlp", "--flat-playlist", "-J", "--playlist-end", "40", f"https://www.tiktok.com/@{u}"],
                           capture_output=True, text=True, timeout=180)
        j = json.loads(p.stdout or "{}") or {}
        err = (p.stderr.strip().splitlines() or [""])[-1][:160]
    except Exception as e:
        err = str(e)[:160]
    vids = []
    for e in j.get("entries") or []:
        ts = e.get("timestamp")
        vids.append({"id": str(e.get("id")), "titulo": (e.get("title") or e.get("description") or "")[:120],
                     "url": e.get("url") or f"https://www.tiktok.com/@{u}/video/{e.get('id')}",
                     "pub": dt.datetime.fromtimestamp(ts, dt.timezone.utc).isoformat() if ts else None,
                     "vistas": e.get("view_count") or 0, "likes": e.get("like_count") or 0,
                     "coms": e.get("comment_count") or 0, "shares": e.get("repost_count") or 0,
                     "dur": e.get("duration"), "thumb": ((e.get("thumbnails") or [{}])[-1]).get("url")})
    if vids:
        c["videos"] = vids
    elif c.get("n_videos"):
        c["aviso"] = "No salieron las vistas por video" + (f" ({err})" if err else "")
    elif "seguidores" in c:
        c["videos"] = []   # cuenta sin videos todavía: dato bueno


# ---------------- Instagram ----------------
def ig_cuenta(tok, usuario):
    """Encuentra la cuenta de Instagram del token. Devuelve (base_url, id) o (None, motivo).
    Sirve con token de Instagram (graph.instagram.com) o de Facebook / usuario del sistema (graph.facebook.com)."""
    GI, GF = "https://graph.instagram.com/v23.0/", "https://graph.facebook.com/v23.0/"
    r = requests.get(GI + "me", params={"fields": "id,username", "access_token": tok}, timeout=30)
    if r.ok and r.json().get("id"):
        return GI, r.json()["id"]
    motivo = f"instagram {r.status_code}"
    campo = "instagram_business_account{id,username}"
    intentos = [("me/accounts", {"fields": f"name,{campo}", "limit": 50}),
                ("me/instagram_accounts", {"fields": "id,username"}),
                ("me/assigned_instagram_accounts", {"fields": "id,username"})]
    b = requests.get(GF + "me/businesses", params={"fields": "id,name", "access_token": tok}, timeout=30)
    for bz in (b.json().get("data", []) if b.ok else []):
        intentos += [(f"{bz['id']}/instagram_accounts", {"fields": "id,username"}),
                     (f"{bz['id']}/owned_pages", {"fields": f"name,{campo}"})]
    for path, prm in intentos:
        q = requests.get(GF + path, params={**prm, "access_token": tok}, timeout=30)
        if not q.ok:
            motivo += f" · {path.split('/')[-1]} {q.status_code}"
            continue
        for it in q.json().get("data", []):
            ig = it.get("instagram_business_account") or (it if "username" in it else None)
            if ig and ig.get("id") and (ig.get("username", "").lower() == usuario or not ig.get("username")):
                print("instagram encontrado vía", path.split("/")[-1])
                return GF, ig["id"]
    try:   # diagnóstico sin datos sensibles
        me = requests.get(GF + "me", params={"fields": "id,name", "access_token": tok}, timeout=30)
        pe = requests.get(GF + "me/permissions", params={"access_token": tok}, timeout=30)
        ac = requests.get(GF + "me/accounts", params={"fields": "name", "access_token": tok}, timeout=30)
        print("diag fb me:", me.status_code, me.text[:150])
        print("diag permisos:", [x.get("permission") for x in pe.json().get("data", []) if x.get("status") == "granted"] if pe.ok else pe.text[:200])
        print("diag paginas:", ac.status_code, ac.text[:200], "| negocios:", b.status_code, b.text[:200])
        print("diag ig:", r.text[:200])
    except Exception as e:
        print("diag error", e)
    print("instagram no encontrado:", motivo)
    return None, motivo


def instagram_api(c, tok):
    """API oficial de Instagram (secreto IG_TOKEN; el de San es de usuario del sistema y no caduca)."""
    G, ig = ig_cuenta(tok, c["usuario"])
    if not G:
        c["error"] = f"El token de Instagram no encontró la cuenta ({ig}). Revisa el secreto IG_TOKEN."
        return
    pre = "me" if ig is None else ig
    me = requests.get(G + pre, params={"fields": "username,followers_count,media_count", "access_token": tok}, timeout=30).json()
    c["seguidores"] = me.get("followers_count", 0)
    c["n_videos"] = me.get("media_count", 0)
    m = requests.get(G + pre + "/media", params={"fields": "id,caption,permalink,timestamp,like_count,comments_count,thumbnail_url,media_url",
                                                  "limit": 40, "access_token": tok}, timeout=30).json().get("data", [])
    vids = []
    for e in m:
        ins = {}
        for met in ("views,shares", "views", "plays"):
            q = requests.get(G + e["id"] + "/insights", params={"metric": met, "access_token": tok}, timeout=30)
            if q.ok:
                ins = {d["name"]: (d.get("values") or [{}])[0].get("value", 0) for d in q.json().get("data", [])}
                break
        vids.append({"id": e["id"], "titulo": (e.get("caption") or "")[:120], "url": e.get("permalink"),
                     "pub": dt.datetime.strptime(e["timestamp"], "%Y-%m-%dT%H:%M:%S%z").isoformat(),
                     "vistas": ins.get("views", ins.get("plays", 0)), "likes": e.get("like_count", 0),
                     "coms": e.get("comments_count", 0), "shares": ins.get("shares", 0),
                     "thumb": e.get("thumbnail_url") or e.get("media_url")})
    c["videos"] = vids
    print(f"instagram: {c['seguidores']} seguidores, {len(vids)} publicaciones")


def instagram(c):
    u = c["usuario"]
    if os.environ.get("IG_TOKEN"):
        return instagram_api(c, os.environ["IG_TOKEN"])
    r = requests.get("https://i.instagram.com/api/v1/users/web_profile_info/", params={"username": u},
                     headers={"User-Agent": UA, "x-ig-app-id": "936619743392459"}, timeout=30)
    j = r.json() if r.ok else None
    if not (j and j.get("data", {}).get("user")):
        c["error"] = f"Instagram no deja leer el perfil desde GitHub (HTTP {r.status_code}). Falta conectar la API oficial (secreto IG_TOKEN)."
        return
    us = j["data"]["user"]
    c["seguidores"] = us.get("edge_followed_by", {}).get("count", 0)
    med = us.get("edge_owner_to_timeline_media", {})
    c["n_videos"] = med.get("count", 0)
    vids = []
    for e in med.get("edges", []):
        n = e["node"]
        cap = (n.get("edge_media_to_caption", {}).get("edges") or [{"node": {"text": ""}}])[0]["node"]["text"]
        vids.append({"id": n.get("shortcode"), "titulo": cap[:120], "url": f"https://www.instagram.com/reel/{n.get('shortcode')}/",
                     "pub": dt.datetime.fromtimestamp(n.get("taken_at_timestamp", 0), dt.timezone.utc).isoformat(),
                     "vistas": n.get("video_play_count") or n.get("video_view_count") or 0,
                     "likes": n.get("edge_liked_by", {}).get("count") or n.get("edge_media_preview_like", {}).get("count", 0),
                     "coms": n.get("edge_media_to_comment", {}).get("count", 0), "shares": 0})
    c["videos"] = vids


HMO = dt.timezone(dt.timedelta(hours=-7))


def por_dia(serie):
    """Vistas ganadas por día (hora de Hermosillo), con el último dato de cada día."""
    ult = {}
    for ts, vis, _ in serie:
        ult[dt.datetime.fromisoformat(ts).astimezone(HMO).date().isoformat()] = vis
    d = sorted(ult.items())
    return [[d[i][0], d[i][1] - d[i - 1][1]] for i in range(1, len(d))][-14:]


def mediana(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else 0


def velocidad(c):
    """vph = vistas por hora desde que salió; viral = va muy por encima de lo normal de esa cuenta."""
    for v in c["videos"]:
        if v.get("pub"):
            h = max((AHORA - dt.datetime.fromisoformat(v["pub"])).total_seconds() / 3600, 0.5)
            v["horas"] = round(h, 1)
            v["vph"] = round(v["vistas"] / h, 1)
    base24 = mediana([v["v24"] for v in c["videos"] if v.get("v24") is not None])
    basevph = mediana([v["vph"] for v in c["videos"] if "vph" in v])
    for v in c["videos"]:
        ritmo = v["v24"] if v.get("v24") is not None else (v["vistas"] if v.get("horas", 99) <= 24 else 0)
        normal = max(base24, basevph * 24, 50)
        v["viral"] = bool(ritmo >= 2.5 * normal and ritmo >= 300)


def resumen(cuentas):
    """Lo que sirve para decidir: top del día, mejor hora y duración (para leerlo también desde las tareas)."""
    todos = [dict(v, cuenta=c["id"], cuenta_nombre=c["nombre"], plataforma=c["plataforma"]) for c in cuentas for v in c["videos"]]
    ritmo = lambda v: v["v24"] if v.get("v24") is not None else (v["vistas"] if v.get("horas", 99) <= 24 else 0)
    top = [v for v in sorted(todos, key=ritmo, reverse=True) if ritmo(v) > 0][:8]
    for v in top:
        v["ritmo"] = ritmo(v)
    R = {"top24": [{k: v.get(k) for k in ("cuenta", "cuenta_nombre", "plataforma", "id", "titulo", "url", "thumb", "vistas", "v24", "ritmo", "vph", "viral", "retencion")} for v in top]}
    es = [v for v in todos if v["cuenta"] == "es" and v.get("horas", 0) >= 48]
    horas = {}
    for v in es:
        horas.setdefault(dt.datetime.fromisoformat(v["pub"]).astimezone(HMO).hour, []).append(v["vistas"])
    R["por_hora"] = [[h, mediana(x), len(x)] for h, x in sorted(horas.items())]
    cajas = [("menos de 20 s", 0, 20), ("20-35 s", 20, 35), ("35-50 s", 35, 50), ("más de 50 s", 50, 9999)]
    R["por_duracion"] = [[n, mediana([v["vistas"] for v in es if v.get("dur") and a <= v["dur"] < b]),
                          len([v for v in es if v.get("dur") and a <= v["dur"] < b])] for n, a, b in cajas]
    ret = sorted([v for v in es if v.get("retencion") is not None], key=lambda v: v["vistas"], reverse=True)
    if len(ret) >= 6:
        t = len(ret) // 3
        R["retencion"] = {"top": round(sum(v["retencion"] for v in ret[:t]) / t, 1),
                          "resto": round(sum(v["retencion"] for v in ret[-t:]) / t, 1),
                          "se_quedo_top": round(sum(v.get("se_quedo") or 0 for v in ret[:t]) / t, 1),
                          "se_quedo_resto": round(sum(v.get("se_quedo") or 0 for v in ret[-t:]) / t, 1)}
    return R


def main():
    os.makedirs(OUT, exist_ok=True)
    viejo = {c["id"]: c for c in leer("datos.json", {}).get("cuentas", [])}
    hist = leer("historial.json", {"cuentas": {}, "videos": {}})
    cuentas = [dict(c) for c in CUENTAS]
    if hist.get("pm_yt_v") != 2:   # 12-dic: antes se leía otra cuenta (FUNNIMALS); borro ese historial una vez
        hist["cuentas"].pop("pm_yt", None)
        hist["videos"] = {k: v for k, v in hist["videos"].items() if not k.startswith("pm_yt:")}
        viejo.pop("pm_yt", None)
        hist["pm_yt_v"] = 2

    try:
        youtube([c for c in cuentas if c["plataforma"] == "youtube"])
    except BaseException as e:   # radar.token() usa sys.exit si falla el token
        for c in cuentas:
            if c["plataforma"] == "youtube":
                c["error"] = f"YouTube: {e}"[:200]
    for c in cuentas:
        try:
            if c["plataforma"] == "tiktok":
                tiktok(c)
            elif c["plataforma"] == "instagram":
                instagram(c)
        except Exception as e:
            c["error"] = f"{type(e).__name__}: {e}"[:200]

    ts = AHORA.isoformat(timespec="seconds")
    lim_c = (AHORA - dt.timedelta(days=30)).isoformat()
    lim_v = (AHORA - dt.timedelta(hours=50)).isoformat()
    for c in cuentas:
        v0 = viejo.get(c["id"], {})
        if "videos" not in c and v0.get("videos"):          # si la fuente falló, conservo lo último que sí llegó
            for k in ("videos", "seguidores", "vistas_total", "n_videos", "likes_total"):
                if k in v0 and k not in c:
                    c[k] = v0[k]
            c["dato_de"] = v0.get("dato_de", v0.get("actualizado"))
        elif "videos" in c:
            c["actualizado"] = ts
        c.setdefault("videos", [])
        # la estadística del canal llega con horas de retraso: nunca menos que la suma de sus videos
        c["vistas_total"] = max(c.get("vistas_total", 0) or 0, sum(v["vistas"] for v in c["videos"]))
        cp = CAMP.get(c["camp"]) if c.get("camp") else None
        for v in c["videos"]:
            v["inter"] = round(inter(v), 2)
            hv = hist["videos"].setdefault(f'{c["id"]}:{v["id"]}', [])
            if c.get("actualizado") == ts:
                hv.append([ts, v["vistas"]])
            hist["videos"][f'{c["id"]}:{v["id"]}'] = [p for p in hv if p[0] >= lim_v]
            antes = [p for p in hist["videos"][f'{c["id"]}:{v["id"]}'] if p[0] <= (AHORA - dt.timedelta(hours=24)).isoformat()]
            base = antes[-1][1] if antes else (0 if v.get("pub") and v["pub"] >= (AHORA - dt.timedelta(hours=24)).isoformat() else None)
            v["v24"] = v["vistas"] - base if base is not None else None
            if cp:
                v["meta"] = bool(v["vistas"] >= cp["vistas"] and (cp["inter"] is None or v["inter"] >= cp["inter"]))
        hc = hist["cuentas"].setdefault(c["id"], [])
        if c.get("actualizado") == ts:
            hc.append([ts, c.get("vistas_total", 0), c.get("seguidores", 0)])
        hist["cuentas"][c["id"]] = [p for p in hc if p[0] >= lim_c]
        antes = [p for p in hist["cuentas"][c["id"]] if p[0] <= (AHORA - dt.timedelta(hours=24)).isoformat()]
        c["v24"] = c.get("vistas_total", 0) - antes[-1][1] if antes else None
        c["s24"] = c.get("seguidores", 0) - antes[-1][2] if antes else None
        c["serie"] = hist["cuentas"][c["id"]][-48 * 7:]   # 7 días para la gráfica
        a48 = [p for p in hist["cuentas"][c["id"]] if p[0] <= (AHORA - dt.timedelta(hours=48)).isoformat()]
        c["v24_prev"] = antes[-1][1] - a48[-1][1] if antes and a48 else None
        c["dias"] = por_dia(hist["cuentas"][c["id"]])
        velocidad(c)
    hist["videos"] = {k: v for k, v in hist["videos"].items() if v}
    # quito llaves internas
    for c in cuentas:
        for k in ("canal", "handle", "usuario", "titulo"):
            c.pop(k, None)
    datos = {"actualizado": ts, "campanas": CAMP, "resumen": resumen(cuentas), "cuentas": cuentas}
    json.dump(datos, open(os.path.join(OUT, "datos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(hist, open(os.path.join(OUT, "historial.json"), "w", encoding="utf-8"), ensure_ascii=False)
    for c in cuentas:
        print(f'{c["nombre"]:22} {c["plataforma"]:9} seg={c.get("seguidores")} vistas={c.get("vistas_total")} '
              f'videos={len(c["videos"])} {c.get("error", "")} {c.get("aviso", "")}')


if __name__ == "__main__":
    main()
