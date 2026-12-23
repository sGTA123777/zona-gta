#!/usr/bin/env python3
"""Qué funciona en el canal, con números y sin opiniones (22-dic-2026). Antes lo redactaba Gemini cada lunes y pedía "easter eggs" y "narración Orus"
aunque los datos decían lo contrario. Escribe jobs/lecciones.md desde jobs/analytics.md + historial. Corre diario (workflow canal) y los lunes."""
import re, json, statistics as st, datetime as dt
TIPOS = [("elige el correcto", r"correcto|rojo o azul|elige|cu[aá]l es"), ("caricatura", r"caricatura|vida de un npc|beto"), ("nostalgia / emoción", r"nostalgia|emocional|trevor|perro|chop|💔"),
         ("noticia / precio / plataforma", r"noticia|precio|hora sale|disco|online|60 fps|\bpc\b|xbox|doblado|212 gb|mapa de|calificado|glitch de dinero|nueva zelanda|internet|mundo real|absurdas"),
         ("comparación entre juegos", r"comparaci|cada gta|vs\b|se cansa|tabla"), ("easter egg / dato", r"escondi|esconde|huevo|secreto|bigfoot|aliens|llorona|silent hill|t[uú]nel|mansi[oó]n|kraken|detalles|scooter|big smoke|mario|en 2021")]
h = json.load(open("jobs/historial.json", encoding="utf-8")); F = {}
for e in h.get("shorts", []) + h.get("publicados", []):
    if e.get("titulo"): F[e["titulo"].strip()] = str(e.get("formato") or "")
V = []; hoy = dt.datetime.utcnow() - dt.timedelta(hours=7)
for l in open("jobs/analytics.md", encoding="utf-8"):
    p = [x.strip() for x in l.split("|")]
    if len(p) < 9 or not re.match(r"\d\d-\d\d \d\d:\d\d$", p[0]) or p[2] == "—": continue
    f = dt.datetime.strptime(f"{hoy.year}-{p[0]}", "%Y-%m-%d %H:%M"); f = f.replace(year=hoy.year - 1) if f > hoy else f
    t = p[8]; n = lambda x: int(re.sub(r"[^\d]", "", x.split("/")[0]) or 0); x = F.get(t, "") + " " + t
    V.append(dict(t=t, v=n(p[1]), q=n(p[2]), r=n(p[3]), subs=n(p[5]), comp=n(p[7]), h=(hoy - f).total_seconds() / 3600,
                  dur=int(p[4].split("/")[1]), tipo=next((a for a, b in TIPOS if re.search(b, x, re.I)), "otro")))
L = [f"# Lecciones con números — {hoy:%Y-%m-%d %H:%M} (YouTube Analytics; se calcula solo, sin opiniones de IA)", ""]
if V:
    M = [x for x in V if x["h"] >= 48]; med = lambda k, X: st.median(x[k] for x in X); base = med("v", M)
    L += [f"Mediana del canal con 48 h o más: {base:,.0f} vistas, {med('q', M):.0f} % se quedó, {med('r', M):.0f} % visto ({len(M)} Shorts).", "", "## Por formato", "formato | videos | mediana de vistas | máximo | % se quedó | % visto | subs por cada 10 mil vistas", "|---|"]
    G = {}
    for x in M: G.setdefault(x["tipo"], []).append(x)
    for k, X in sorted(G.items(), key=lambda kv: -med("v", kv[1])):
        L.append(f"{k} | {len(X)} | {med('v', X):,.0f} | {max(x['v'] for x in X):,} | {med('q', X):.0f} | {med('r', X):.0f} | {1e4 * sum(x['subs'] for x in X) / max(1, sum(x['v'] for x in X)):.1f}" + ("  (pocos videos: todavía no concluyas)" if len(X) < 4 else ""))
    L += ["", "## Últimos 8: ¿ya se puede decidir?"]
    for x in sorted(V, key=lambda x: x["h"])[:8]:
        d = "todavía no (menos de 48 h)" if x["h"] < 48 else "GANÓ: haz otro así" if x["v"] >= 2 * base else "normal" if x["v"] >= base else "PERDIÓ: gancho (la gente desliza)" if x["q"] < 45 else "PERDIÓ: no lo terminan" if x["r"] < 90 else "PERDIÓ: el tema no jaló"
        L.append(f"- {x['t']} | {x['tipo']} | {x['v']:,} vistas | {x['q']} % se quedó | {x['r']} % visto | {x['subs']} subs | {d}")
    L += ["", "## Reglas que salen de esto", "- Repite el formato que GANÓ; deja el que perdió 3 veces seguidas.", "- % visto de 100 o más es lo que más va con las vistas: que cierre en bucle y dure 20 s o menos.", "- Para probabilidad en otros canales: jobs/estudio.md."]
# Conserva arriba las "Notas de Claude" del reporte semanal (si no, este script las borraba cada día).
try: _prev = open("jobs/lecciones.md", encoding="utf-8").read()
except OSError: _prev = ""
_m = re.match(r"(## Notas de Claude.*?)(?=^# Lecciones)", _prev, re.S | re.M); NOTAS = _m.group(1) if _m else ""
open("jobs/lecciones.md", "w", encoding="utf-8").write(NOTAS + "\n".join(x for x in L if x != "|---|") + "\n"); print("\n".join(L))
