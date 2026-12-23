# -*- coding: utf-8 -*-
"""words.json + content4 -> build4/<id>/timeline.json (tomas, subtítulos, palabras clave, golpes, efectos)."""
import sys, os, re, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import content4
from align4 import norm

TRS = ["whip", "glitch", "zoom", "whip", "flash", "glitch", "zoom"]
MONEY = {"dolares", "millones", "pesos", "dinero", "mil"}

def find(words, phrase, start=0):
    toks = [norm(x) for x in phrase.split() if norm(x)]
    nw = [norm(w["w"]) for w in words]
    for i in range(start, len(nw) - len(toks) + 1):
        if nw[i:i + len(toks)] == toks: return i
    raise SystemExit(f"ancla no encontrada: {phrase!r} desde {start}")

def captions(words, kwidx, maxw=3, maxc=15):
    caps = []; cur = []
    def flush():
        if cur: caps.append(cur.copy()); cur.clear()
    for i, w in enumerate(words):
        txt = w["w"]
        clean = re.sub(r"[¿¡]", "", txt)
        if maxw > 1 and not cur and caps and len(re.sub(r"\W", "", clean)) <= 2 and len(caps[-1]) < 4 and re.search(r"[.?!…:,]$", txt):
            caps[-1].append({"w": clean.rstrip(",:;.").replace("…", ""), "t": w["t"], "k": i in kwidx}); continue
        pegada = bool(cur) and len(cur) <= maxw and (bool(re.fullmatch(r"\d+|[IVX]{1,3}", clean))     # "GTA 6" nunca se parte
                 or (clean[:1].isupper() and cur[-1]["w"][:1].isupper() and i > 0 and not re.search(r"[.?!…:,]$", words[i - 1]["w"]))  # "Vice City"
                 or all(re.sub(r"\W", "", c["w"]).lower() in VACIAS for c in cur))                    # "hasta tú lo" + palabra
        if cur and not pegada and (len(cur) >= maxw or sum(len(c["w"]) for c in cur) + len(clean) > maxc): flush(True)
        cur.append({"w": clean.rstrip(",:;.").replace("…", ""), "t": w["t"], "k": i in kwidx or bool(re.search(r"\d", clean))})
        if re.search(r"[.?!…:,]$", txt): flush()
    flush()
    merged = []
    for g in caps:
        if maxw > 1 and merged and len(g) == 1 and len(re.sub(r"\W", "", g[0]["w"])) <= 2 and len(merged[-1]) < 4: merged[-1].append(g[0])
        else: merged.append(g)
    caps = merged
    out = []
    for j, g in enumerate(caps):
        end = caps[j + 1][0]["t"] if j + 1 < len(caps) else words[-1]["e"] + 0.3
        out.append({"t": g[0]["t"], "end": round(end, 3), "words": g})
    return out

VACIAS = set("y o de del la el los las que en a con por para un una se lo le su sus mi tu tú él al es no ya hasta aunque sea muy más pero si".split())

RESALTAR = set()

def captions_grupos(words, kwidx, maxw=3, maxc=16):
    """Subtítulos en bloques de 2-3 palabras que forman idea (receta 7-dic): nunca termina un bloque en "y/de/que…",
    Todo en blanco; amarillo solo en las palabras que el job pida con "resaltar": ["palabra", ...] (10-dic: a Pulines
    no le gustó que se pintaran palabras al azar)."""
    caps, cur = [], []
    def flush(partir=False):
        if not cur: return
        carga = []   # solo al partir por largo: "y/de/que" del final pasa al siguiente bloque
        vacia = lambda c: re.sub(r"\W", "", c["w"]).lower() in VACIAS
        while partir and len(cur) > 1 and vacia(cur[-1]) and not all(vacia(c) for c in cur[:-1]): carga.insert(0, cur.pop())
        caps.append(cur.copy()); cur.clear(); cur.extend(carga)
    for i, w in enumerate(words):
        txt = w["w"]; clean = re.sub(r"[¿¡]", "", txt).rstrip(",:;.").replace("…", "")
        pegada = bool(cur) and len(cur) <= maxw and (bool(re.fullmatch(r"\d+|[IVX]{1,3}", clean))     # "GTA 6" nunca se parte
                 or (clean[:1].isupper() and cur[-1]["w"][:1].isupper() and i > 0 and not re.search(r"[.?!…:,]$", words[i - 1]["w"]))  # "Vice City"
                 or all(re.sub(r"\W", "", c["w"]).lower() in VACIAS for c in cur))                    # "hasta tú lo" + palabra
        if cur and not pegada and (len(cur) >= maxw or sum(len(c["w"]) for c in cur) + len(clean) > maxc): flush(True)
        cur.append({"w": clean, "t": w["t"], "k": re.sub(r"\W", "", clean).lower() in RESALTAR})   # amarillo SOLO si el job lo pide
        if re.search(r"[.?!…:,]$", txt): flush()
    flush()
    out = []
    for j, g in enumerate(caps):
        end = caps[j + 1][0]["t"] if j + 1 < len(caps) else words[-1]["e"] + 0.3
        out.append({"t": g[0]["t"], "end": round(end, 3), "words": g})
    return out

def pro_extras(v, words, shots, kws, dur, hook_end, rnd):
    """Modo PRO: emojis, fotos emergentes, zooms de golpe, congelar, marcas y diseño de sonido con efectos reales."""
    J = v["job"]
    def at(ph, pos=0):
        i = find(words, ph, pos); return i, round(words[i]["t"], 3)
    out = dict(emo=[], pics=[], zooms=[], freeze=[], marks=[])
    sfx = [{"k": "boom", "t": 0.0, "v": 0}]
    pos = 0
    for j, e in enumerate(J.get("emojis", [])):           # [frase, "😂", x?, y?]
        i, t = at(e[0]); side = j % 2
        out["emo"].append(dict(t=t, end=round(t + 1.15, 3), e=e[1], x=e[2] if len(e) > 2 else (.78 if side else .22), y=e[3] if len(e) > 3 else .50))
        sfx.append({"k": "pop", "t": t, "v": j})
    for j, f in enumerate(J.get("fotos", [])):            # [frase, "clip:nombre@seg", "der|izq", dur?]
        i, t = at(f[0]); nm, cs = f[1][5:].split("@"); n = int(float(cs) * 30) + 1
        out["pics"].append(dict(t=t, end=round(t + (f[3] if len(f) > 3 else 1.8), 3), src=f"../clips/{nm}/f{n:04d}.jpg", side=f[2] if len(f) > 2 else ("der" if j % 2 == 0 else "izq")))
        sfx.append({"k": "camera", "t": t, "v": j}); sfx.append({"k": "swoosh", "t": round(t + .02, 3), "v": j})
    for z in J.get("zooms", []):                          # [frase, escala?]
        i, t = at(z[0]); out["zooms"].append(dict(t=t, z=z[1] if len(z) > 1 else 1.3)); sfx.append({"k": "boom", "t": t, "v": 1})
    for fz in J.get("congelar", []):                      # [frase, segundos?]
        i, t = at(fz[0]); out["freeze"].append(dict(t=t, d=fz[1] if len(fz) > 1 else .8)); sfx.append({"k": "scratch", "t": t, "v": 0})
    for m in J.get("marcas", []):                         # [frase, fx, fy]
        i, t = at(m[0]); out["marks"].append(dict(t=t, end=round(t + 1.6, 3), fx=m[1], fy=m[2])); sfx.append({"k": "ding", "t": round(t + .5, 3), "v": 0})
    out.update(counters=[], z3d=[], grid=[], tags=[], black=[], leak=[], sen=[])
    for sg in J.get("senales", []):                       # [frase, "flecha"|"circulo", fx, fy, dur?]  señala el objeto exacto
        i, t = at(sg[0]); out["sen"].append(dict(t=t, end=round(t + (sg[4] if len(sg) > 4 else 1.8), 3), k=sg[1], fx=sg[2], fy=sg[3]))
        sfx.append({"k": "pop", "t": t, "v": 0})
    for c in J.get("contadores", []):                     # [frase, desde, hasta, sufijo?]
        i, t = at(c[0]); out["counters"].append(dict(t=t, end=round(t + 1.25, 3), a=c[1], b=c[2], suf=c[3] if len(c) > 3 else ""))
        sfx.append({"k": "whoosh", "t": round(max(0, t - .08), 3), "v": 0}); sfx.append({"k": "ding", "t": round(t + .9, 3), "v": 0})
    for z in J.get("zoom3d", []):                         # [frase, fx, fy, escala, duración?]
        i, t = at(z[0]); out["z3d"].append(dict(t=t, end=round(t + (z[4] if len(z) > 4 else 1.6), 3), fx=z[1], fy=z[2], z=z[3]))
        sfx.append({"k": "whoosh", "t": round(max(0, t - .05), 3), "v": 0})
    for g in J.get("collage", []):                        # [frase, ["clip:a@s", ...], duración?]
        i, t = at(g[0]); cl_ = []
        for c in g[1]:
            nm, cs = c[5:].split("@"); cl_.append(dict(clip=nm, cs=float(cs)))
        out["grid"].append(dict(t=t, end=round(t + (g[2] if len(g) > 2 else 2.0), 3), cells=cl_))
        sfx.append({"k": "impact", "t": t, "v": 0})
    for e in J.get("etiquetas", []):                      # [frase, "TEXTO"]  (estilo menú del juego)
        i, t = at(e[0]); out["tags"].append(dict(t=t, end=round(t + (e[2] if len(e) > 2 else 2.2), 3), text=e[1])); sfx.append({"k": "ding", "t": t, "v": 0})
    for b in J.get("negro", []):                          # [frase, segundos]
        i, t = at(b[0]); out["black"].append(dict(t=t, d=b[1] if len(b) > 1 else .6)); sfx.append({"k": "boom", "t": t, "v": 0})
    for l in J.get("destello", []):
        i, t = at(l); out["leak"].append(t); sfx.append({"k": "whoosh", "t": round(max(0, t - .1), 3), "v": 0})
    for r in J.get("risas", []):
        i, t = at(r); sfx.append({"k": "laugh", "t": t, "v": 0})
    for r in J.get("tension", []):                        # riser que termina justo en la frase
        i, t = at(r); sfx.append({"k": "riser", "t": max(0, round(t - 1.4, 3)), "v": 0})
    for s_ in shots[1:]:
        if s_.get("lay"): continue
        k = {"whip": "whoosh", "zoom": "whoosh", "flash": "camera", "glitch": "glitch", "cut": None}[s_["tr"]]
        if k: sfx.append({"k": k, "t": round(max(0, s_["t0"] - .1), 3), "v": 0})
        elif J.get("whoosh_cortes"): sfx.append({"k": "whoosh", "t": round(max(0, s_["t0"] - .06), 3), "v": 2})
    for k in kws:
        sfx.append({"k": "heart" if k.get("mision") else "impact", "t": k["t"], "v": 0})
    for w in words:
        if norm(w["w"]) in MONEY: sfx.append({"k": "cash", "t": w["t"], "v": 0})
    sfx.sort(key=lambda e: e["t"]); out["sfx"] = sfx
    out["hits"] = sorted(set([z["t"] for z in out["zooms"]] + [k["t"] for k in kws]))
    return out

def plan(vid):
    v = content4.V[vid]; d = f"build4/{vid}"
    W = json.load(open(f"{d}/words.json")); words = W["words"]; dur = W["duration"]
    # tomas
    anchors = []; pos = 0
    for sh in v["shots"]:
        ph, img, mv = sh[:3]; lay = sh[3] if len(sh) > 3 else None
        i = find(words, ph, pos); pos = i + 1; anchors.append((max(0.0, words[i]["t"] - 0.04), img, mv, lay))
    hook_end = anchors[0][0]
    if v.get("v10") and v["montage"][:1] == [anchors[0][1]]:   # 23-dic: el gancho y la 1a frase son la misma toma: una sola, sin el salto a los 0.2 s (el clip volvía a empezar)
        anchors[0] = (0.0,) + anchors[0][1:]; v["montage"] = []
    shots = []
    mont = v["montage"][:1] if v.get("v10") else v["montage"]; n = len(mont)
    seg = [0.0] + [hook_end * (0.32 + 0.30 * k) for k in range(n - 1)] + [hook_end]   # cortes rápidos en el gancho
    for k, img in enumerate(mont):
        shots.append(dict(t0=seg[k], t1=seg[k + 1], img=img, move="punch" if k == 0 else ("push" if k % 2 else "right"), tr="cut" if k == 0 else "flash"))
    import random; rnd = random.Random((int(vid) if str(vid).isdigit() else __import__("zlib").crc32(str(vid).encode()) % 1000) * 7 + 1)
    for j, (t0, img, mv, lay) in enumerate(anchors):
        t1 = anchors[j + 1][0] if j + 1 < len(anchors) else dur
        tr = "cut" if (mv == "punch" or lay) else rnd.choice(TRS)
        if v.get("v5"):
            tr = "cut" if v.get("v8") else ("flash" if (j % 5 == 4 and not lay) else "cut")
            if v.get("v10"): tr = "cut"
            elif v.get("v9"): tr = "cut" if (mv == "punch" or lay) else rnd.choice(["whip", "zoom", "whip", "zoom", "flash", "cut"])
            if not lay and mv not in ("punch", "hold"): mv = rnd.choice(["snap", "snap", "push"])
        shots.append(dict(t0=t0, t1=t1, img=img, move=mv, tr=tr, lay=lay))
    if v.get("v10"):
        cut = []
        for s in shots:
            L = s["t1"] - s["t0"]
            if L > 2.6 and s["img"].startswith("clip:") and not s.get("lay"):
                k = int(L // 2.0) + (1 if L % 2.0 > 0.6 else 0); k = max(2, k); step = L / k
                nm, _, off = s["img"][5:].partition("@"); off = float(off or 0)
                for q in range(k):
                    cut.append(dict(s, t0=s["t0"] + q * step, t1=s["t0"] + (q + 1) * step, img=f"clip:{nm}@{off + q * step:.2f}",
                                    move=(s["move"] if q == 0 else ("punch" if q % 2 else "snap")), tr="cut"))
            else: cut.append(s)
        shots = cut
    for s in shots:
        if s["img"].startswith("clip:"):
            nm = s["img"][5:]; cs = 0.0
            sp = 1.0
            if "~" in nm: nm, sp = nm.split("~"); sp = float(sp)
            if "@" in nm: nm, cs = nm.split("@"); cs = float(cs)
            s["clip"], s["cs"], s["img"] = nm, cs, None; fx, fy = .5, .5
            if sp != 1.0: s["speed"] = sp
        else: fx, fy = content4.FX[s["img"]]
        s["fx"], s["fy"] = fx, fy; s["t0"] = round(s["t0"], 3); s["t1"] = round(s["t1"], 3)
    # palabras clave
    kws = []; pos = 0; kwidx = set()
    for item in v["kw"]:
        ph, text, c = item[:3]; ex = item[3] if len(item) > 3 else {}
        i = find(words, ph, pos); pos = i + 1
        for j in range(i, i + len(ph.split())): kwidx.add(j)
        t = round(words[i]["t"], 3)
        if ex.get("list") and kws and kws[-1].get("list") == ex["list"]:
            kws[-1]["items"].append(dict(text=text, c=c, t=t)); continue
        if ex.get("list"): kws.append(dict(list=ex["list"], t=t, items=[dict(text=text, c=c, t=t)]))
        elif ex.get("mision"): kws.append(dict(text=text, c=c, t=t, mision=ex["mision"]))
        else: kws.append(dict(text=text, c=c, t=t))
    if v.get("v10"):
        import unicodedata as _u
        _n = lambda x: _u.normalize("NFD", x.lower()).encode("ascii", "ignore").decode().strip(".,;:¿?¡!…")
        H = {_n(h) for h in (v.get("job") or {}).get("hits", [])}
        for idx, w in enumerate(words):
            if _n(w["w"]) in H: kwidx.add(idx)
    blockers = [s_["t0"] for s_ in shots if s_.get("lay") and s_["lay"]["k"] in (("news", "count", "slam", "split", "card", "anim", "shot") if v.get("v7") else ("news", "count", "slam", "split", "card", "focus", "anim", "shot"))]
    for j, k in enumerate(kws):
        last = k["items"][-1]["t"] if k.get("list") else k["t"]
        nxt = kws[j + 1]["t"] if j + 1 < len(kws) else dur
        nxt = min([nxt] + [b for b in blockers if b > k["t"] + 0.05])
        k["end"] = round(min(nxt - 0.02, last + (2.4 if (k.get("list") or k.get("mision")) else 2.0)), 3)
        if v.get("v7"):
            nb = [s_["t0"] for s_ in shots if s_["t0"] > last + 0.5]
            k["end"] = round(min([k["end"], last + 1.4] + ([nb[0] - 0.02] if nb and not k.get("list") else [])), 3)
    # golpes de cámara
    hits = []
    for i, w in enumerate(words):
        if norm(w["w"]) in v["hits"] and (not hits or w["t"] - hits[-1] > 0.7): hits.append(round(w["t"], 3))
    RESALTAR.clear(); RESALTAR.update(re.sub(r"\W", "", x).lower() for x in v["job"].get("resaltar", []))
    caps = captions_grupos(words, kwidx) if v["job"].get("subs") == "grupos" else captions(words, kwidx, 1, 30) if v.get("v10") else (captions(words, kwidx, 2, 12) if v.get("v8") else captions(words, kwidx))
    if v.get("v8") and not v.get("v9"):  # humano: solo se quedan los letreros con números (contadores, kilos, precios)
        kws = [k for k in kws if k.get("list") or k.get("mision") or re.search(r"\d", k.get("text", ""))]
    # efectos de sonido
    rnd = random.Random((int(vid) if str(vid).isdigit() else __import__("zlib").crc32(str(vid).encode()) % 1000) * 13 + 5)
    sfx = [{"k": "boom", "t": 0.0, "v": rnd.randrange(3)}, {"k": "riser", "t": max(0, hook_end - 0.9), "v": rnd.randrange(3)}]
    mgaps = []
    LAYS = {"anim": "pop", "split": "swish", "card": "swoosh_up", "shot": "swoosh_up", "focus": "zoom_in", "slam": "bass_drop", "count": "counter", "news": "typing", "cine": "boom_soft", "mono": "scratch"}
    for j, s_ in enumerate(shots[1:], 1):
        L = s_.get("lay")
        if L:
            sfx.append({"k": LAYS[L["k"]], "t": s_["t0"], "v": rnd.randrange(3)})
            if L["k"] == "slam": mgaps.append([round(s_["t0"] - 0.35, 3), round(s_["t0"], 3)])
            if L["k"] == "focus": sfx.append({"k": "ding", "t": round(s_["t0"] + 0.55, 3), "v": rnd.randrange(3)})
            if L["k"] == "count": sfx.append({"k": "ding", "t": round(s_["t0"] + 0.9, 3), "v": rnd.randrange(3)})
            continue
        if j <= len(mont) - 1 or rnd.random() < (0.85 if v.get('v5') else 0.62):
            k = {"whip": "whip", "glitch": "glitch", "zoom": "whoosh", "flash": "camera", "cut": "thump"}[s_["tr"]]
            if v.get("v5"): k = "whoosh" if s_["tr"] == "cut" else "swish"
            sfx.append({"k": k, "t": round(max(0, s_["t0"] - (0.12 if s_["tr"] in ("whip", "zoom") else 0)), 3), "v": rnd.randrange(3)})
    for k in kws:
        sfx.append({"k": "impact", "t": k["t"], "v": rnd.randrange(3)})
        if k.get("list"):
            for it in k["items"][1:]: sfx.append({"k": "pop", "t": it["t"], "v": rnd.randrange(3)})
    for h in hits:
        if not any(abs(e["t"] - h) < 0.25 for e in sfx): sfx.append({"k": "thump", "t": h, "v": rnd.randrange(3)})
    for w in words:
        if norm(w["w"]) in MONEY: sfx.append({"k": "cash", "t": w["t"], "v": 0})
    sfx.sort(key=lambda e: e["t"])
    if v.get("v6"): sfx = [e for e in sfx if e["k"] in ("impact", "ding", "counter", "cash")]
    if v.get("v7"):
        strong = [k["t"] for k in kws if not k.get("list") and k.get("c") in ("yellow", "cyan", "green")]
        sfx = []
    extra = pro_extras(v, words, shots, kws, dur, hook_end, rnd) if v.get("v9") else {}
    if v.get("v9"): sfx = extra.pop("sfx"); hits = extra.pop("hits", hits)
    tl = dict(id=vid, slug=v["slug"], tone=v.get("tone", "#22E3D6"), duration=dur, hook=v["hook"], hookEnd=round(hook_end + 0.25, 3),
              shots=shots, kw=kws, hits=hits, caps=caps, subs=v['job'].get('subs'), sfx=sfx, mgaps=mgaps, banner=v.get('banner'), parallax=not v.get('v5'), style=v.get('music', ['phonk','trap','synth'][(int(vid) if str(vid).isdigit() else __import__("zlib").crc32(str(vid).encode()) % 1000) % 3]), song=v.get('song'), song_start=v.get('song_start', 0.0), v6=bool(v.get('v6')), v7=bool(v.get('v7')), v8=bool(v.get('v8')), v9=bool(v.get('v9')), v10=bool(v.get('v10')), **extra)
    tl["titulo"] = (v.get("job") or {}).get("titulo", "")   # 23-dic: la situación en una línea corta, visible desde el cuadro 0
    tl["loop"] = bool((v.get("job") or {}).get("loop"))
    for s in shots:   # 23-dic: si la frase dura más que la toma, el último cuadro se queda congelado
        dt = (v["job"].get("tomas") or {}).get(s.get("clip")); falta = s["cs"] + (s["t1"] - s["t0"]) * s.get("speed", 1) - float(dt[5] if len(dt) > 5 else 4) if dt and s.get("clip") else 0
        if falta > 0.15:
            av = f"- CONGELADO: la toma {s['clip']} se queda quieta {falta:.1f} s (desde {s['t1'] - falta:.1f} s): alarga su duración en \"tomas\""; print(av)
            pr = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out", "preparacion.md")   # lo que enseña hacer_short.sh
            if os.path.exists(pr): open(pr, "a", encoding="utf-8").write(av + "\n")
    json.dump(tl, open(f"{d}/timeline.json", "w"), ensure_ascii=False, indent=1)
    print(f"{vid}: {dur:.1f}s  tomas={len(shots)} (cada {dur/len(shots):.1f}s)  claves={len(kws)}  golpes={len(hits)}  subtítulos={len(caps)}")

if __name__ == "__main__":
    for vid in sys.argv[1:]: plan(vid)
