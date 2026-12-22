#!/usr/bin/env python3
"""Programa videos en Buffer (gratis) para que se publiquen solos.

Uso:
  python clipping/buffer/buffer.py explorar   -> lista organizaciones, canales y campos de la API
  python clipping/buffer/buffer.py programar clipping/buffer/semana1.json
  Añadir --cuenta2 para la 2a cuenta de Buffer (GTA 6 Moments, secreto BUFFER_API_KEY_2).

Escribe el resultado en clipping/buffer/resultado.md (sin la API key).
Necesita el secreto BUFFER_API_KEY.
"""
import json, os, sys, time
import requests

API = "https://api.buffer.com"
UPLOAD_URL = "https://uploads.buffer.com/uploads/url"
CUENTA2 = "--cuenta2" in sys.argv
if CUENTA2:
    sys.argv.remove("--cuenta2")
KEY = os.environ.get("BUFFER_API_KEY_2" if CUENTA2 else "BUFFER_API_KEY", "").strip()
SALIDA = "clipping/buffer/resultado2.md" if CUENTA2 else "clipping/buffer/resultado.md"
log_lines = []


def log(s=""):
    print(s, flush=True)
    log_lines.append(str(s))


def guardar():
    with open(SALIDA, "w", encoding="utf-8") as f:
        f.write("\n".join(log_lines) + "\n")


def gql(query, variables=None):
    r = requests.post(API, json={"query": query, "variables": variables or {}},
                      headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"},
                      timeout=60)
    try:
        data = r.json()
    except Exception:
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:500]}")
    if data.get("errors"):
        raise RuntimeError(json.dumps(data["errors"], ensure_ascii=False)[:1500])
    return data["data"]


def tipo(name):
    q = """query($n:String!){ __type(name:$n){ name kind
      inputFields{ name type{ kind name ofType{ kind name ofType{ kind name } } } }
      fields{ name type{ kind name ofType{ kind name ofType{ kind name } } } }
      enumValues{ name } } }"""
    return gql(q, {"n": name})["__type"]


def nombre_tipo(t):
    while t and t.get("name") is None:
        t = t.get("ofType")
    return t.get("name") if t else None


def organizaciones():
    d = gql("query{ account{ organizations{ id name } } }")
    return d["account"]["organizations"]


def canales(org):
    d = gql("query($o:OrganizationId!){ channels(input:{organizationId:$o}){ id name displayName service } }", {"o": org})
    return d["channels"]


def explorar():
    log("# Buffer: exploración")
    for o in organizaciones():
        log(f"- Organización {o['name']} id={o['id']}")
        for c in canales(o["id"]):
            log(f"  - {c['service']}: {c.get('displayName') or c['name']} id={c['id']}")
    vistos = set()
    pend = ["CreatePostInput", "PostInputMetaData", "AssetInput", "ShareMode", "SchedulingType"]
    while pend:
        n = pend.pop(0)
        if n in vistos or n is None:
            continue
        vistos.add(n)
        t = tipo(n)
        if not t:
            continue
        log(f"\n## {n} ({t['kind']})")
        for f in (t.get("inputFields") or []):
            tn = nombre_tipo(f["type"])
            log(f"- {f['name']}: {tn}")
            low = (tn or "").lower()
            if n in ("PostInputMetaData", "AssetInput") or any(k in low for k in ("youtube", "instagram", "tiktok", "video", "posttype", "privacy", "category", "license")):
                pend.append(tn)
        for e in (t.get("enumValues") or []):
            log(f"- enum {e['name']}")
    q = gql("query{ __schema{ queryType{ fields{ name } } mutationType{ fields{ name } } } }")
    log("\n## Queries: " + ", ".join(f["name"] for f in q["__schema"]["queryType"]["fields"]))
    log("## Mutations: " + ", ".join(f["name"] for f in q["__schema"]["mutationType"]["fields"]))


def subir_url(url, nombre, org):
    r = requests.post(UPLOAD_URL, json={"url": url, "metadata": {"name": nombre, "organizationId": org}},
                      headers={"Authorization": f"Bearer {KEY}"}, timeout=300)
    if r.status_code >= 300:
        raise RuntimeError(f"Subida {nombre}: HTTP {r.status_code} {r.text[:400]}")
    d = r.json()
    aid = d.get("id") or (d.get("asset") or {}).get("id") or (d.get("data") or {}).get("id")
    if not aid:
        raise RuntimeError(f"Subida {nombre}: no vino id: {json.dumps(d)[:400]}")
    return aid, d.get("status")


CREATE = """mutation($i:CreatePostInput!){ createPost(input:$i){
  ... on PostActionSuccess { post { id dueAt } }
  ... on MutationError { message } } }"""


def crear(inp):
    espera = 10
    for intento in range(6):
        d = gql(CREATE, {"i": inp})["createPost"]
        if d.get("post"):
            return d["post"]
        msg = d.get("message", "")
        log(f"  intento {intento+1}: {msg[:300]}")
        guardar()
        if any(k in msg.lower() for k in ("processing", "not ready", "pending")) and intento < 5:
            time.sleep(espera)
            espera = min(espera * 2, 60)
            continue
        raise RuntimeError(msg)


def programar(plan_path):
    plan = json.load(open(plan_path, encoding="utf-8"))
    org = plan.get("organizationId") or organizaciones()[0]["id"]
    chans = {c["service"].lower(): c["id"] for c in canales(org)}
    log(f"# Buffer: programar {plan_path}")
    log(f"Canales: {', '.join(chans)}")
    base = plan["base_url"].rstrip("/")
    for p in plan["posts"]:
        url = f"{base}/{p['archivo']}"
        video = {"url": url, "metadata": {"thumbnailOffset": 1000}}
        log(f"\n## {p['archivo']}")
        for red, extra in p["redes"].items():
            if red not in chans:
                log(f"- {red}: NO CONECTADO, saltado")
                continue
            inp = {"text": extra.get("text", p["texto"]), "channelId": chans[red],
                   "schedulingType": "automatic", "mode": "customScheduled", "dueAt": p["dueAt"],
                   "assets": [{"video": video}]}
            if extra.get("metadata"):
                inp["metadata"] = extra["metadata"]
            try:
                try:
                    post = crear(inp)
                except Exception as e1:
                    if "video" not in json.dumps(inp):
                        raise
                    log(f"  (con url falló: {str(e1)[:200]}; subo el archivo)")
                    aid, st = subir_url(url, p["archivo"], org)
                    video.clear(); video.update({"id": aid, "metadata": {"thumbnailOffset": 1000}})
                    post = crear(inp)
                log(f"- {red}: programado {post.get('dueAt')} (post {post['id']})")
            except Exception as e:
                log(f"- {red}: ERROR {e}")
        guardar()


def rellenar(cola_path, estado_path):
    """Programa en Buffer los siguientes clips de una cola, solo dentro del horizonte
    (normalmente lo del día) y solo si la PC de San dio latido hace poco. Así, si la PC
    está apagada, los clips se guardan para otro día en vez de salir sin mandarse a Content Rewards."""
    import datetime as dt
    cola = json.load(open(cola_path, encoding="utf-8"))
    try:
        estado = json.load(open(estado_path, encoding="utf-8"))
    except FileNotFoundError:
        estado = {"posts": []}
    ahora = dt.datetime.now(dt.timezone.utc)
    f = lambda x: dt.datetime.fromisoformat(x.replace("Z", "+00:00"))
    log(f"# Rellenar {cola_path}")
    if cola.get("latido", True):
        try:
            lat = f(open("clipping/buffer/latido.txt").read().strip().split()[0])
        except Exception:
            lat = None
        horas_lat = (ahora - lat).total_seconds() / 3600 if lat else 999
        log(f"Último latido de la PC: {lat} (hace {horas_lat:.1f} h)")
        if horas_lat > cola.get("latido_max_horas", 20):
            log("PAUSADO: la PC no ha dado latido. No programo nada nuevo para no perder clips.")
            guardar()
            raise SystemExit(2)
    org = organizaciones()[0]["id"]
    chans = {c["service"].lower(): c["id"] for c in canales(org)}
    horas = sorted(tuple(h) for h in cola.get("horas", [[18, 30], [23, 30]]))
    limite = ahora + dt.timedelta(hours=cola.get("horizonte_horas", 16))
    hechos = {p["url"] for p in estado["posts"]}
    futuros = [p for p in estado["posts"] if f(p["dueAt"]) > ahora]
    ultimo = max([f(p["dueAt"]) for p in estado["posts"]] + [ahora + dt.timedelta(minutes=20)])
    log(f"{len(futuros)} en cola, {len([c for c in cola['clips'] if c['url'] not in hechos])} por programar, horizonte {limite:%Y-%m-%d %H:%M} UTC")

    def siguiente(t):
        d = t.date()
        while True:
            for h, m in horas:
                c = dt.datetime(d.year, d.month, d.day, h, m, tzinfo=dt.timezone.utc)
                if c > t:
                    return c
            d += dt.timedelta(days=1)

    for c in cola["clips"]:
        if len(futuros) >= cola.get("maximo", 10) or c["url"] in hechos:
            continue
        cand = siguiente(ultimo)
        if cand > limite:
            break
        ultimo = cand
        due = cand.strftime("%Y-%m-%dT%H:%M:%S.000Z")
        reg = {"titulo": c["titulo"], "url": c["url"], "dueAt": due, "posts": {}}
        for red, meta in cola["redes"].items():
            if red not in chans:
                log(f"- {red}: no conectado")
                continue
            m = dict(meta)
            if red == "youtube":
                m["title"] = c.get("titulo_yt", c["titulo"])[:100]
            inp = {"text": c.get("texto", cola.get("texto", "")), "channelId": chans[red], "schedulingType": "automatic",
                   "mode": "customScheduled", "dueAt": due,
                   "assets": [{"video": {"url": c["url"], "metadata": {"thumbnailOffset": 1000}}}], "metadata": {red: m}}
            try:
                reg["posts"][red] = crear(inp)["id"]
                log(f"- {due} {red}: {c['titulo']} (post {reg['posts'][red]})")
            except Exception as e:
                log(f"- {due} {red}: ERROR {e}")
        if reg["posts"]:
            estado["posts"].append(reg)
            futuros.append(reg)
        with open(estado_path, "w", encoding="utf-8") as fh:
            json.dump(estado, fh, ensure_ascii=False, indent=1)
        guardar()
    # Copia legible para la tarea de links
    if cola.get("salida"):
        lista = []
        for p in estado["posts"]:
            c = next((x for x in cola["clips"] if x["url"] == p["url"]), {})
            lista.append({"archivo": p["url"].rsplit("/", 1)[-1], "dueAt": p["dueAt"], "titulo": p["titulo"],
                          "redes": sorted(p.get("posts", {}) or ["youtube"]), "comentario": c.get("comentario", "")})
        json.dump({"nota": f"Generado por rellenar desde {estado_path}. Todo lo programado.", "posts": lista},
                  open(cola["salida"], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not futuros:
        log("Nada programado hacia adelante (cola terminada o fuera del horizonte).")


if __name__ == "__main__":
    if not KEY:
        log("Falta el secreto " + ("BUFFER_API_KEY_2" if CUENTA2 else "BUFFER_API_KEY"))
        guardar()
        sys.exit(1)
    try:
        if sys.argv[1] == "limites":
            q = gql("""query{ __schema{ queryType{ fields{ name args{ name type{ name kind ofType{ name } } } type{ name kind ofType{ name kind ofType{ name } } } } } } }""")
            for f in q["__schema"]["queryType"]["fields"]:
                if f["name"] in ("dailyPostingLimits", "posts"):
                    log(json.dumps(f, ensure_ascii=False))
            for tn in ("DailyPostingLimitsInput", "DailyPostingLimit", "DailyPostingLimits", "PostsInput", "PostsFiltersInput"):
                t = tipo(tn)
                if t:
                    log(tn + ": " + json.dumps([(x["name"], nombre_tipo(x["type"])) for x in (t.get("inputFields") or t.get("fields") or [])], ensure_ascii=False))
        elif sys.argv[1] == "borrar":
            # borrar <archivo con ids de posts, uno por línea>
            q = gql("""query{ __schema{ mutationType{ fields{ name args{ name type{ name kind ofType{ name } } } } } } }""")
            arg = [f for f in q["__schema"]["mutationType"]["fields"] if f["name"] == "deletePost"][0]["args"][0]
            tn = nombre_tipo(arg["type"])
            log(f"# Borrar posts (deletePost({arg['name']}: {tn}))")
            campos = [x["name"] for x in (tipo(tn).get("inputFields") or [])] if tn and tipo(tn) else []
            for pid in [l.strip() for l in open(sys.argv[2]) if l.strip()]:
                if campos:
                    v = {"id": pid} if "id" in campos else {campos[0]: pid}
                    d = gql(f"mutation($v:{tn}!){{ deletePost({arg['name']}:$v){{ __typename }} }}", {"v": v})
                else:
                    d = gql(f"mutation($v:{tn}!){{ deletePost({arg['name']}:$v){{ __typename }} }}", {"v": pid})
                log(f"- {pid}: {json.dumps(d['deletePost'])}")
        elif sys.argv[1] == "rellenar":
            rellenar(sys.argv[2], sys.argv[3])
        elif sys.argv[1] == "canal":
            # canal -> a qué canal real apunta la conexión (Buffer guarda el nombre viejo) y sus últimos posts
            c = [f["name"] for f in tipo("Channel")["fields"]]; log("campos: " + ", ".join(c))
            ok = [x for x in ("id", "name", "displayName", "service", "serviceId", "externalLink", "avatar", "isDisconnected", "isLocked", "isQueuePaused", "timezone") if x in c]
            for o in organizaciones():
                log(json.dumps(gql("query($o:OrganizationId!){ channels(input:{organizationId:$o}){ " + " ".join(ok) + " } }", {"o": o["id"]}), ensure_ascii=False))
                pf = [f["name"] for f in tipo("Post")["fields"]]; pk = [x for x in ("id", "status", "dueAt", "sentAt", "externalLink", "text") if x in pf]
                log(json.dumps(gql("query($o:OrganizationId!){ posts(input:{organizationId:$o}, first:8){ edges{ node{ " + " ".join(pk) + " } } } }", {"o": o["id"]}), ensure_ascii=False))
        elif sys.argv[1] == "explorar":
            explorar()
        else:
            programar(sys.argv[2])
    except Exception as e:
        log(f"\nERROR: {e}")
        guardar()
        sys.exit(1)
    guardar()
