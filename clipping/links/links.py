#!/usr/bin/env python3
"""Manda a Content Rewards los clips que Buffer publica, sin PC (corre en GitHub Actions).

Uso:
  python clipping/links/links.py explorar            -> muestra qué campos da Buffer de un post (para sacar el link)
  python clipping/links/links.py autorizar foltyn|pm -> autoriza YouTube con un código en google.com/device
  python clipping/links/links.py probar              -> revisa sesiones (YouTube y Content Rewards); si todo bien, escribe latido
  python clipping/links/links.py revisar             -> espera los posts que tocan, marca promo pagada y manda a Content Rewards

Secretos: BUFFER_API_KEY (PM), BUFFER_API_KEY_2 (Foltyn), YT_TV_CLIENT_ID, YT_TV_CLIENT_SECRET (cliente OAuth "TV"),
CR_COOKIES (exportadas con Cookie-Editor desde contentrewards.com).
Los tokens de YouTube se guardan cifrados en clipping/links/tokens.enc (clave = YT_TV_CLIENT_SECRET). Nunca se imprimen.
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time

import requests

AQUI = "clipping/links"
BUF = "clipping/buffer"
TOKENS = f"{AQUI}/tokens.enc"
ENVIADOS = f"{AQUI}/enviados.json"
SALIDA = f"{AQUI}/resultado.md"
LATIDO = f"{BUF}/latido.txt"
CUENTAS_APAGADAS = {  # 16-dic: terminó la campaña de Foltyn
    "foltyn": {"estado": f"{BUF}/foltyn_estado.json", "buffer": "BUFFER_API_KEY_2",
               "campana": "https://contentrewards.com/c/campaigns/fca02c06-f8ae-411b-90b3-62ef6d2a6c1b",
               "categoria": "20"},
}
CUENTAS = {
    "pm": {"estado": f"{BUF}/pm_estado.json", "buffer": "BUFFER_API_KEY",
           "campana": "https://contentrewards.com/c/campaigns/9bf3ce23-c93b-4276-ae83-693492f1f62e",
           "categoria": None},
}
VENTANA_ANTES = 70   # min: posts que salen dentro de esto se esperan
VENTANA_DESPUES = 27  # min: después de esto Content Rewards ya no acepta (límite 30)
log_lines = []


def log(s=""):
    print(s, flush=True)
    log_lines.append(str(s))


def guardar():
    os.makedirs(AQUI, exist_ok=True)
    with open(SALIDA, "w", encoding="utf-8") as f:
        f.write("\n".join(log_lines) + "\n")


def ahora():
    return dt.datetime.now(dt.timezone.utc)


def fecha(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def hmo(t):  # hora de Hermosillo para leer
    return (t - dt.timedelta(hours=7)).strftime("%d-%b %H:%M")


# ---------------- Buffer ----------------
def gql(key, query, variables=None):
    r = requests.post("https://api.buffer.com", json={"query": query, "variables": variables or {}},
                      headers={"Authorization": f"Bearer {key}"}, timeout=60)
    d = r.json()
    if d.get("errors"):
        raise RuntimeError(json.dumps(d["errors"], ensure_ascii=False)[:800])
    return d["data"]


def _nombre(t):
    while t and t.get("ofType"):
        t = t["ofType"]
    return t and t.get("name"), t and t.get("kind")


_esquema = {}


def esquema_post(key):
    if key in _esquema:
        return _esquema[key]
    q = gql(key, """query{ __schema{ queryType{ fields{ name args{ name type{ name kind ofType{ name kind ofType{ name kind } } } } } } }
      __type(name:"Post"){ fields{ name type{ name kind ofType{ name kind ofType{ name kind } } } } } }""")
    campo = next(f for f in q["__schema"]["queryType"]["fields"] if f["name"] == "post")
    arg = campo["args"][0]
    tn, kind = _nombre(arg["type"])
    entrada = None
    if kind == "INPUT_OBJECT":
        t = gql(key, 'query($n:String!){ __type(name:$n){ inputFields{ name } } }', {"n": tn})["__type"]
        entrada = [x["name"] for x in t["inputFields"]]
    escalares = [f["name"] for f in q["__type"]["fields"] if _nombre(f["type"])[1] in ("SCALAR", "ENUM")]
    _esquema[key] = (arg["name"], tn, entrada, escalares)
    return _esquema[key]


def post_buffer(key, pid):
    arg, tn, entrada, escalares = esquema_post(key)
    sel = [c for c in escalares if re.search(r"link|url|status|sent|error|id$", c, re.I)] or ["id"]
    v = ({"id": pid} if "id" in entrada else {entrada[0]: pid}) if entrada else pid
    d = gql(key, f"query($v:{tn}!){{ post({arg}:$v){{ {' '.join(sel)} }} }}", {"v": v})
    return d["post"] or {}


def link_de(post, red):
    pat = {"youtube": r"(youtube\.com|youtu\.be)", "tiktok": r"tiktok\.com", "instagram": r"instagram\.com"}[red]
    for k, v in post.items():
        if isinstance(v, str) and v.startswith("http") and re.search(pat, v):
            return v
    return None


def id_youtube(url):
    m = re.search(r"(?:shorts/|v=|youtu\.be/)([\w-]{11})", url or "")
    return m and m.group(1)


# ---------------- YouTube ----------------
def _clave():
    return os.environ.get("YT_TV_CLIENT_SECRET", "")


def leer_tokens():
    if not os.path.exists(TOKENS):
        return {}
    out = subprocess.run(["openssl", "enc", "-d", "-aes-256-cbc", "-pbkdf2", "-a", "-A", "-in", TOKENS, "-pass", "env:YT_TV_CLIENT_SECRET"],
                         capture_output=True, text=True)
    if out.returncode:
        raise RuntimeError("No pude descifrar tokens.enc (¿cambió YT_TV_CLIENT_SECRET?)")
    return json.loads(out.stdout)


def guardar_tokens(tk):
    subprocess.run(["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-salt", "-a", "-A", "-out", TOKENS, "-pass", "env:YT_TV_CLIENT_SECRET"],
                   input=json.dumps(tk), text=True, check=True)


def acceso(alias):
    rt = leer_tokens().get(alias)
    if not rt:
        raise RuntimeError(f"Falta autorizar YouTube de '{alias}' (correr: autorizar {alias})")
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": os.environ["YT_TV_CLIENT_ID"], "client_secret": _clave(),
        "refresh_token": rt, "grant_type": "refresh_token"}, timeout=30).json()
    if "access_token" not in r:
        raise RuntimeError(f"YouTube de '{alias}' ya no deja entrar: {r.get('error')} (volver a autorizar)")
    return r["access_token"]


def yt(at, metodo, ruta, **kw):
    r = requests.request(metodo, "https://www.googleapis.com/youtube/v3/" + ruta,
                         headers={"Authorization": "Bearer " + at}, timeout=60, **kw)
    if r.status_code >= 300:
        raise RuntimeError(f"YouTube {ruta}: HTTP {r.status_code} {r.text[:300]}")
    return r.json()


def subir_resultado():
    """Sube resultado.md al momento (para ver el código sin esperar a que termine)."""
    sh = lambda *a: subprocess.run(list(a), capture_output=True)
    sh("git", "config", "user.name", "links-bot")
    sh("git", "config", "user.email", "actions@github.com")
    rama = os.environ.get("GITHUB_REF_NAME", "main")
    sh("git", "add", SALIDA)
    sh("git", "commit", "-m", "links: código para autorizar")
    sh("git", "pull", "-q", "--rebase", "origin", rama)
    sh("git", "push", "-q", "origin", "HEAD:" + rama)


def autorizar(alias):
    cid = os.environ["YT_TV_CLIENT_ID"]
    d = requests.post("https://oauth2.googleapis.com/device/code",
                      data={"client_id": cid, "scope": "https://www.googleapis.com/auth/youtube"}, timeout=30).json()
    if "user_code" not in d:
        raise RuntimeError(f"Google no dio código: {d}")
    log(f"## Autorizar YouTube ({alias})")
    log(f"Entra a {d['verification_url']} y escribe el código: {d['user_code']}")
    log("Elige la cuenta y el canal correctos. Tienes 15 minutos.")
    guardar()
    subir_resultado()
    fin = time.time() + min(d.get("expires_in", 900), 900)
    while time.time() < fin:
        time.sleep(max(d.get("interval", 5), 5))
        t = requests.post("https://oauth2.googleapis.com/token", data={
            "client_id": cid, "client_secret": _clave(), "device_code": d["device_code"],
            "grant_type": "urn:ietf:params:oauth:grant-type:device_code"}, timeout=30).json()
        if t.get("refresh_token"):
            ch = yt(t["access_token"], "GET", "channels", params={"part": "snippet", "mine": "true"}).get("items", [{}])[0]
            tk = leer_tokens()
            tk[alias] = t["refresh_token"]
            guardar_tokens(tk)
            log(f"Listo: canal autorizado = {ch.get('snippet', {}).get('title')}")
            return
        if t.get("error") not in ("authorization_pending", "slow_down"):
            raise RuntimeError(f"Google respondió: {t.get('error')}")
    raise RuntimeError("Se acabó el tiempo sin autorizar")


def buscar_short(at, titulo):
    """Respaldo si Buffer no da el link: últimos videos del canal por título."""
    ch = yt(at, "GET", "channels", params={"part": "contentDetails", "mine": "true"})["items"][0]
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    items = yt(at, "GET", "playlistItems", params={"part": "snippet", "playlistId": up, "maxResults": 10})["items"]
    t0 = titulo.strip().lower()[:40]
    for it in items:
        if it["snippet"]["title"].strip().lower()[:40] == t0:
            return it["snippet"]["resourceId"]["videoId"]
    return None


def promo_pagada(at, vid, categoria):
    yt(at, "PUT", "videos", params={"part": "paidProductPlacementDetails"},
       json={"id": vid, "paidProductPlacementDetails": {"hasPaidProductPlacement": True}})
    if categoria:
        sn = yt(at, "GET", "videos", params={"part": "snippet", "id": vid})["items"][0]["snippet"]
        if sn.get("categoryId") != categoria:
            body = {k: sn[k] for k in ("title", "description", "tags", "defaultLanguage") if k in sn}
            body["categoryId"] = categoria
            yt(at, "PUT", "videos", params={"part": "snippet"}, json={"id": vid, "snippet": body})
    for _ in range(6):  # YouTube tarda unos segundos en mostrar el cambio
        v = yt(at, "GET", "videos", params={"part": "paidProductPlacementDetails", "id": vid})["items"][0]
        if v.get("paidProductPlacementDetails", {}).get("hasPaidProductPlacement") is True:
            return True
        time.sleep(10)
    return False


# ---------------- Content Rewards ----------------
def cookies_cr():
    raw = json.loads(os.environ.get("CR_COOKIES") or "[]")
    if isinstance(raw, dict):
        raw = raw.get("cookies", [])
    ss = {"no_restriction": "None", "none": "None", "lax": "Lax", "strict": "Strict"}
    out = []
    for c in raw:
        k = {"name": c["name"], "value": c["value"], "domain": c.get("domain", "contentrewards.com"),
             "path": c.get("path", "/"), "secure": bool(c.get("secure", True)), "httpOnly": bool(c.get("httpOnly", False)),
             "sameSite": ss.get(str(c.get("sameSite", "lax")).lower(), "Lax")}
        if c.get("expirationDate") or c.get("expires"):
            k["expires"] = float(c.get("expirationDate") or c.get("expires"))
        if k["name"].startswith("__Host-"):
            k.pop("domain")
            k["url"] = "https://contentrewards.com/"
            k.pop("path")
        out.append(k)
    return out


class CR:
    def __enter__(self):
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start()
        self.b = self.pw.chromium.launch()
        self.ctx = self.b.new_context(locale="es-MX", timezone_id="America/Hermosillo", viewport={"width": 1280, "height": 900},
                                      user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36")
        self.ctx.add_cookies(cookies_cr())
        self.p = self.ctx.new_page()
        return self

    def __exit__(self, *a):
        self.b.close()
        self.pw.stop()

    def foto(self, nombre):
        try:
            self.p.screenshot(path=f"/tmp/cr_{nombre}.png")
        except Exception:
            pass

    def sesion_ok(self, campana):
        self.p.goto(campana, wait_until="domcontentloaded", timeout=60000)
        try:
            self.p.get_by_role("button", name=re.compile("Enviar clip|Submit clip", re.I)).last.wait_for(timeout=30000)
            return True
        except Exception:
            self.foto("sesion")
            return False

    def enviar(self, campana, url, ensayo=False):
        if not self.sesion_ok(campana):
            raise RuntimeError("Content Rewards no reconoce la sesión (renovar CR_COOKIES)")
        dlg = None
        for intento in range(4):
            self.p.get_by_role("button", name=re.compile("Enviar clip|Submit clip", re.I)).last.click()
            cand = self.p.locator("[role=dialog]:has(input[type=url]), [role=dialog]:has(input[placeholder*='enlace'])").last
            try:
                cand.wait_for(state="visible", timeout=12000)
                dlg = cand
                break
            except Exception:
                otros = " | ".join(t.strip().replace("\n", " / ")[:150] for t in self.p.locator("[role=dialog]").all_inner_texts())
                print(f"Intento {intento+1}: no apareció el formulario. Ventanas abiertas: {otros or 'ninguna'}")
                self.p.keyboard.press("Escape")  # cierra avisos que tapan el formulario
                time.sleep(2)
                if intento == 1:
                    self.sesion_ok(campana)
        if dlg is None:
            self.foto("sin_formulario")
            raise RuntimeError("No apareció el formulario de Enviar clip. Ventanas: " + (otros or "ninguna"))
        campo = dlg.locator("input[type=url], input[placeholder*='enlace'], input[placeholder*='link' i]").first
        campo.fill(url)
        time.sleep(6)  # deja que revise el enlace (cuenta vinculada, no enviado, <30 min)
        caja = dlg.locator("input[type=checkbox], [role=checkbox]").last
        try:
            caja.check(timeout=5000)
        except Exception:
            caja.click(force=True)
        boton = dlg.get_by_role("button", name=re.compile("^(Enviar clip|Submit clip)$", re.I)).last
        if ensayo:
            time.sleep(5)
            self.foto("ensayo")
            return "ensayo (sin enviar): " + dlg.inner_text()[:500].replace("\n", " / ")
        for _ in range(20):
            if boton.is_enabled():
                break
            time.sleep(1)
        if not boton.is_enabled():
            texto = dlg.inner_text()[:400].replace("\n", " / ")
            self.foto("bloqueado")
            if re.search(r"ya (fue )?enviado|already submitted", texto, re.I):
                return "ya estaba enviado"
            raise RuntimeError("El botón Enviar no se activó: " + texto)
        boton.click()
        try:
            self.p.get_by_text(re.compile("Clip enviado|Clip submitted|enviado", re.I)).first.wait_for(timeout=30000)
        except Exception:
            self.foto("sin_confirmar")
            raise RuntimeError("Mandé el clip pero no vi 'Clip enviado'")
        self.foto("enviado")
        return "enviado"


# ---------------- Flujo ----------------
def leer_enviados():
    try:
        return json.load(open(ENVIADOS, encoding="utf-8"))
    except Exception:
        return {}


def pendientes():
    t = ahora()
    env = leer_enviados()
    out = []
    for alias, c in CUENTAS.items():
        try:
            est = json.load(open(c["estado"], encoding="utf-8"))
        except Exception:
            continue
        for p in est.get("posts", []):
            due = fecha(p["dueAt"])
            if not (t - dt.timedelta(minutes=VENTANA_DESPUES) <= due <= t + dt.timedelta(minutes=VENTANA_ANTES)):
                continue
            for red, pid in (p.get("posts") or {}).items():
                if f"{pid}" not in env:
                    out.append({"alias": alias, "red": red, "pid": pid, "due": due, "titulo": p["titulo"]})
    return sorted(out, key=lambda x: x["due"])


def escribir_latido(origen):
    with open(LATIDO, "w") as f:
        f.write(ahora().strftime("%Y-%m-%dT%H:%M:%SZ") + f" ({origen})\n")


def probar():
    log("## Probar sesiones")
    ok = True
    for alias in CUENTAS:
        try:
            at = acceso(alias)
            ch = yt(at, "GET", "channels", params={"part": "snippet", "mine": "true"})["items"][0]["snippet"]["title"]
            log(f"- YouTube {alias}: ok ({ch})")
        except Exception as e:
            ok = False
            log(f"- YouTube {alias}: FALLA {e}")
    try:
        with CR() as cr:
            bien = cr.sesion_ok(CUENTAS["pm"]["campana"])
        log(f"- Content Rewards: {'ok' if bien else 'FALLA, la sesión no sirve'}")
        ok = ok and bien
    except Exception as e:
        ok = False
        log(f"- Content Rewards: FALLA {e}")
    if ok:
        escribir_latido("GitHub links")
    return ok


def revisar():
    lista = pendientes()
    if lista and (not os.environ.get("CR_COOKIES") or not os.path.exists(TOKENS)):
        print("Todavía no está configurado (faltan CR_COOKIES o tokens de YouTube). No hago nada.")
        return True
    if not lista:
        print("Nada que mandar ahora.")
        return True
    log(f"## Revisar {ahora().strftime('%Y-%m-%d %H:%M')} UTC")
    env = leer_enviados()
    todo_bien = True
    with CR() as cr:
        for x in lista:
            c = CUENTAS[x["alias"]]
            key = os.environ.get(c["buffer"], "")
            et = f"{x['alias']} {x['red']} {hmo(x['due'])} «{x['titulo'][:40]}»"
            espera = (x["due"] - ahora()).total_seconds()
            if espera > 0:
                print(f"Esperando {int(espera)} s a {et}")
                time.sleep(espera)
            limite = x["due"] + dt.timedelta(minutes=VENTANA_DESPUES)
            url, post = None, {}
            while ahora() < limite:
                try:
                    post = post_buffer(key, x["pid"])
                    url = link_de(post, x["red"])
                except Exception as e:
                    print("Buffer:", e)
                if url:
                    break
                if x["red"] == "youtube" and ahora() > x["due"] + dt.timedelta(minutes=3):
                    try:
                        vid = buscar_short(acceso(x["alias"]), x["titulo"])
                        if vid:
                            url = f"https://youtube.com/shorts/{vid}"
                            break
                    except Exception as e:
                        print("YouTube:", e)
                time.sleep(45)
            if not url:
                todo_bien = False
                log(f"- {et}: FALLA, no salió o no hallé el link en 27 min. Buffer dice: {json.dumps(post, ensure_ascii=False)[:300]}")
                continue
            nota = ""
            try:
                if x["red"] == "youtube":
                    vid = id_youtube(url)
                    url = f"https://youtube.com/shorts/{vid}"
                    nota = " promo pagada " + ("ok" if promo_pagada(acceso(x["alias"]), vid, c["categoria"]) else "NO quedó")
                res = cr.enviar(c["campana"], url)
                env[str(x["pid"])] = {"cuenta": x["alias"], "red": x["red"], "link": url, "hora": ahora().isoformat(), "cr": res}
                json.dump(env, open(ENVIADOS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
                log(f"- {et}: {url}{nota}; Content Rewards: {res}")
            except Exception as e:
                todo_bien = False
                log(f"- {et}: {url}{nota}; FALLA {e}")
            guardar()
    if todo_bien:
        escribir_latido("GitHub links")
    return todo_bien


def explorar():
    log("## Campos de un post en Buffer")
    for alias, c in CUENTAS.items():
        key = os.environ.get(c["buffer"], "")
        arg, tn, entrada, escalares = esquema_post(key)
        log(f"- post({arg}: {tn} {entrada}) campos: {', '.join(escalares)}")
        est = json.load(open(c["estado"], encoding="utf-8"))
        hechos = [p for p in est.get("posts", []) if fecha(p["dueAt"]) < ahora()][-2:]
        for p in hechos:
            for red, pid in (p.get("posts") or {}).items():
                try:
                    log(f"  {alias} {red} {p['dueAt']}: {json.dumps(post_buffer(key, pid), ensure_ascii=False)[:500]}")
                except Exception as e:
                    log(f"  {alias} {red} {pid}: {e}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "revisar"
    try:
        if cmd == "autorizar":
            autorizar(sys.argv[2])
            ok = True
        elif cmd == "probar":
            ok = probar()
        elif cmd == "promo":  # promo <alias> <videoId>: prueba marcar promoción pagada
            ok = promo_pagada(acceso(sys.argv[2]), sys.argv[3], CUENTAS[sys.argv[2]]["categoria"])
            log(f"Promo pagada {sys.argv[3]}: {'ok' if ok else 'NO quedó'}")
        elif cmd == "ensayo":  # ensayo <alias> <url>: abre el formulario y lo llena, SIN enviar
            with CR() as cr:
                for i in range(2):
                    log(f"Ensayo {i+1}: " + cr.enviar(CUENTAS[sys.argv[2]]["campana"], sys.argv[3], ensayo=True))
            ok = True
        elif cmd == "explorar":
            explorar()
            ok = True
        else:
            ok = revisar()
    except Exception as e:
        log(f"\nERROR: {e}")
        ok = False
    if log_lines:
        guardar()
    sys.exit(0 if ok else 1)
