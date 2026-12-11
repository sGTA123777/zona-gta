#!/usr/bin/env python3
"""Lecciones semanales (10-dic-2026): cruza la retención REAL de jobs/analytics.md con el guion, el gancho y el formato de
cada Short (jobs/*/job.json + jobs/historial.json) y le pide a Gemini las reglas concretas para la semana.
Escribe jobs/lecciones.md, que las tareas diarias leen antes de escoger tema y gancho. Lo corre el workflow "lecciones"."""
import os, re, json, glob, time, requests

def fila_analytics():
    out = {}
    for l in open("jobs/analytics.md", encoding="utf-8"):
        p = [x.strip() for x in l.split("|")]
        if len(p) >= 9 and re.match(r"\d\d-\d\d", p[0]):
            out[p[8]] = dict(fecha=p[0], vistas=p[1], quedo=p[2], visto=p[3], seg=p[4], subs=p[5], likes=p[6])
    return out

A = fila_analytics()
hist = json.load(open("jobs/historial.json", encoding="utf-8"))
por_titulo = {}
for e in hist.get("shorts", []) + hist.get("publicados", []):
    if e.get("titulo"): por_titulo[e["titulo"].strip()] = e
filas = []
for titulo, a in A.items():
    e = por_titulo.get(titulo, {}); gancho = formato = ""
    jid = e.get("id")
    if jid and os.path.exists(f"jobs/{jid}/job.json"):
        j = json.load(open(f"jobs/{jid}/job.json", encoding="utf-8"))
        gancho = re.split(r"(?<=[.…?!])\s", j.get("texto", ""))[0][:140]; formato = j.get("formato", "")[:100]
    filas.append(f"- {titulo} | vistas {a['vistas']} | se quedó {a['quedo']} | visto {a['visto']} | seg {a['seg']} | subs {a['subs']} | gancho: \"{gancho}\" | formato: {formato or e.get('formato', '')}")
datos = "\n".join(filas)
P = f"""Eres el estratega de un canal de YouTube Shorts de GTA en español (México), @ZONA_GTA99. Abajo están los datos REALES de YouTube Analytics
de cada Short: "se quedó" = % de gente que no deslizó en el primer segundo (mide el GANCHO; <60 % es malo), "visto" = % promedio del Short
que ve quien se queda (mide RETENCIÓN), subs = suscriptores ganados. También el primer renglón del guion (gancho) y el formato.
Los que dicen "—" o 0 vistas todavía no tienen datos (no los uses).

{datos}

Responde en español, corto y concreto, en markdown con estas secciones:
## Qué ganchos detienen el dedo (con ejemplos de arriba y su % se quedó)
## Qué ganchos fallan (con ejemplos y por qué)
## Duración que mejor retiene
## Qué temas/formatos dan más suscriptores
## 5 reglas para los Shorts de esta semana (accionables: cómo arrancar el primer segundo, duración, tipo de tema)
No inventes números que no estén arriba."""
KEY = os.environ["GEMINI_KEY"].strip(); txt = None
for m in ["gemini-3.8-flash", "gemini-flash-latest", "gemini-3.5-flash-lite"]:
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": KEY},
                      json={"contents": [{"parts": [{"text": P}]}]}, timeout=300)
    if r.ok:
        try: txt = "".join(p.get("text", "") for p in r.json()["candidates"][0]["content"]["parts"]); break
        except Exception as e: print(m, e)
    else: print(m, r.status_code, r.text[:200])
    time.sleep(10)
hoy = time.strftime("%Y-%m-%d")
open("jobs/lecciones.md", "w", encoding="utf-8").write(f"# Lecciones de la semana — {hoy} (datos reales de YouTube Analytics + Gemini)\n\n"
    + (txt or "(Gemini no respondió esta semana; revisar jobs/analytics.md a mano)") + "\n\n## Datos usados\n" + datos + "\n")
print((txt or "")[:3000])
