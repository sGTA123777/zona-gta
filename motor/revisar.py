# -*- coding: utf-8 -*-
"""Mide el Short terminado y Gemini busca errores comprobables (sin puntaje).
python motor/revisar.py <short.mp4> <job.json> <salida.md>"""
import sys, os, json, base64, subprocess, time, requests
v, jj, out = sys.argv[1:4]; KEY = os.environ.get("GEMINI_KEY", "")
if not KEY: open(out, "w").write("(sin GEMINI_KEY)"); sys.exit()
job = json.load(open(jj))
subprocess.run(f'ffmpeg -v error -y -i "{v}" -vf scale=-2:960 -c:v libx264 -crf 30 -preset veryfast -c:a aac -b:a 96k /tmp/rev.mp4', shell=True, check=True)
# 22-dic: ya NO se pide puntaje. Comparado con las vistas reales, la nota de Gemini no predice nada (a Trevor, 84 mil vistas, le dio 5/10;
# correlación -0.34 en 43 Shorts). Gemini solo busca errores que se pueden comprobar. Lo medible se mide aquí.
def medir():
    d = float(subprocess.run(f'ffprobe -v error -show_entries format=duration -of csv=p=0 "{v}"', shell=True, capture_output=True, text=True).stdout or 0)
    t = subprocess.run(f'ffmpeg -hide_banner -i "{v}" -vf "fps=2,crop=iw:ih*0.45:0:ih*0.27,signalstats,metadata=print:key=lavfi.signalstats.YAVG" -an -f null -', shell=True, capture_output=True, text=True).stderr
    y = sorted(float(l.split("YAVG=")[1]) for l in t.splitlines() if "YAVG=" in l); luz = y[len(y) // 2] if y else 0
    return [f"- duración {d:.1f} s: {'OK' if d <= 20 else 'FALTA acortar a 20 s o menos (los de 30+ nunca pasaron de 2,302 vistas)'}",
            f"- luz {luz:.0f}: {'OK' if luz >= 85 else 'PROBLEMA: OSCURO, usa otra toma (los virales andan en 105-125)'}"]
MED = "\n".join(medir())
P = f"""Mira y escucha este Short COMPLETO. Guion previsto: "{job.get('texto','')}"
No des calificaciones ni opines si será viral. Solo reporta errores que se puedan comprobar, en español, corto, con segundo exacto [m:ss]. Si algo está bien, no lo menciones.
1. SE ENTIENDE: en una frase, ¿cuál es la situación y cuál es el chiste o remate? Si no te quedó claro, di "NO SE ENTIENDE" y por qué.
2. PROBLEMA: palabras mal pronunciadas o que no se oyen, voz cortada, restos de voces en inglés, voz que no va con quien habla, subtítulo distinto a lo dicho.
3. PROBLEMA de imagen: cuadros negros o borrosos, texto encimado o cortado, espaldas o relleno mientras pasa lo importante.
4. SEGUNDO MUERTO: en qué segundo se irían y por qué (uno solo).
5. VEREDICTO: SIN ERRORES o CORREGIR (qué)."""
partes = [{"inline_data": {"mime_type": "video/mp4", "data": base64.b64encode(open("/tmp/rev.mp4", "rb").read()).decode()}}]
partes.append({"text": P})
body = {"contents": [{"parts": partes}]}
txt = "(Gemini no respondió)"
for m in ["gemini-3.8-flash", "gemini-flash-latest", "gemini-3.8-flash", "gemini-3.5-flash-lite"]:
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": KEY}, json=body, timeout=600)
    if r.ok:
        try: txt = r.json()["candidates"][0]["content"]["parts"][0]["text"]; break
        except Exception: pass
    print(m, r.status_code, r.text[:200]); time.sleep(20)
open(out, "w").write(f"# Revisión ({job.get('id')})\n\n## Medido\n{MED}\n\n## Gemini (solo errores)\n{txt}\n"); print(MED, txt, sep="\n")
