# -*- coding: utf-8 -*-
"""Gemini ve y escucha el Short terminado como si fuera un espectador exigente y lo califica.
python motor/revisar.py <short.mp4> <job.json> <salida.md>"""
import sys, os, json, base64, subprocess, time, requests
v, jj, out = sys.argv[1:4]; KEY = os.environ.get("GEMINI_KEY", "")
if not KEY: open(out, "w").write("(sin GEMINI_KEY)"); sys.exit()
job = json.load(open(jj))
subprocess.run(f'ffmpeg -v error -y -i "{v}" -vf scale=-2:960 -c:v libx264 -crf 30 -preset veryfast -c:a aac -b:a 96k /tmp/rev.mp4', shell=True, check=True)
P = f"""Eres el mejor editor de YouTube Shorts de videojuegos en español (canales de 1M+ suscriptores) y un espectador exigente de 16-25 años.
Mira y escucha este Short COMPLETO de GTA 6. Guion previsto: "{job.get('texto','')}"
Responde en español, corto y concreto:
1. CALIFICACIÓN 1-10 de: gancho (0-2 s), retención, coherencia voz/imagen, calidad de imagen, qué tan "hecho por IA" se siente (10 = parece editor humano), probabilidad de 100k vistas.
2. PROBLEMAS con segundo exacto [m:ss]: imagen que no coincide con lo que dice la voz, cuadros negros/oscuros/borrosos, textos o marcas de otros canales, flechas mal puestas, palabras mal pronunciadas, partes aburridas, audio raro.
3. LO QUE LO HACE SENTIR "IA" y cómo lo haría un editor humano (máx 5 puntos).
4. VEREDICTO: PUBLICAR o CORREGIR (y qué corregir primero)."""
partes = [{"inline_data": {"mime_type": "video/mp4", "data": base64.b64encode(open("/tmp/rev.mp4", "rb").read()).decode()}}]
# 17-dic (ahorro): si el job trae "original" (link mp4 del viral), Gemini compara los dos en vez de que Claude mire hojas de cuadros
orig = job.get("original")
# 20-dic: si el "original" es un video largo (fuente cruda, no un Short), no se compara: Gemini se confundía y daba puntajes falsos
def _dur(u):
    try: return float(subprocess.run(f'ffprobe -v error -show_entries format=duration -of csv=p=0 "{u}"', shell=True, capture_output=True, text=True).stdout.strip())
    except Exception: return 0.0
if orig and _dur(orig) > 75:
    orig = None
    P += """
5. PUNTAJE 0-100 de potencial viral de NUESTRO Short tal como está (gancho, ritmo, imagen, sonido, remate, loop). Da el número como "PUNTAJE: NN"
6. LO QUE FALTA para llegar a 85+: lista corta de cambios concretos con segundo exacto. No inventes partes que no existen en el video."""
if orig and subprocess.run(f'curl -sfL -o /tmp/orig_raw.mp4 "{orig}" && ffmpeg -v error -y -i /tmp/orig_raw.mp4 -t 90 -vf scale=-2:640 -c:v libx264 -crf 32 -preset veryfast -c:a aac -b:a 64k /tmp/orig.mp4', shell=True).returncode == 0:
    partes.append({"inline_data": {"mime_type": "video/mp4", "data": base64.b64encode(open("/tmp/orig.mp4", "rb").read()).decode()}})
    P += """
El SEGUNDO video es el ORIGINAL VIRAL en el que nos basamos. Compáralos:
5. COMPARACIÓN 0-100: qué tanto le llega nuestro Short al original en gancho 0-2 s, que se vea lo que hace gracioso al original (caras/reacciones), remate, sonido (SFX, risas, golpes), subtítulos y que no se corte. Da el número como "PUNTAJE: NN".
6. LO QUE FALTA para llegar a 85+: lista corta de cambios concretos con segundo exacto."""
partes.append({"text": P})
body = {"contents": [{"parts": partes}]}
txt = "(Gemini no respondió)"
for m in ["gemini-3.8-flash", "gemini-flash-latest", "gemini-3.8-flash", "gemini-3.5-flash-lite"]:
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": KEY}, json=body, timeout=600)
    if r.ok:
        try: txt = r.json()["candidates"][0]["content"]["parts"][0]["text"]; break
        except Exception: pass
    print(m, r.status_code, r.text[:200]); time.sleep(20)
open(out, "w").write(f"# Revisión de Gemini ({job.get('id')})\n\n{txt}\n"); print(txt)
