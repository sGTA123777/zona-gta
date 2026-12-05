# -*- coding: utf-8 -*-
"""Rayos X de edición: analiza Shorts exitosos y dice EXACTAMENTE cómo están editados.
python motor/edicion.py jobs/edicion.txt out
edicion.txt: 1a línea etiqueta; luego rutas/URLs de videos (rama/x.mp4, release, storage...).
Por video: cortes medidos con ffmpeg (segundo de cada corte, duración media de toma), curva de volumen,
y desglose de Gemini (gancho, subtítulos, efectos, sonidos, zooms, música, ritmo). Al final, Gemini compara
todos contra el nuestro (el último de la lista) y escribe las reglas de edición."""
import sys, os, re, json, base64, subprocess, time, requests
L = [l.strip() for l in open(sys.argv[1]) if l.strip() and not l.startswith("#")]
OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True); KEY = os.environ["GEMINI_KEY"]
def sh(c): return subprocess.run(c, shell=True, capture_output=True, text=True).stdout or ""
def gem(parts, tries=("gemini-3.8-flash", "gemini-flash-latest", "gemini-3.8-flash", "gemini-3.5-flash-lite"), tools=None):
    body = {"contents": [{"parts": parts}]}
    if tools: body["tools"] = tools
    for m in tries:
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": KEY}, json=body, timeout=900)
        if r.ok:
            try: return "".join(p.get("text", "") for p in r.json()["candidates"][0]["content"]["parts"])
            except Exception: pass
        print(m, r.status_code, r.text[:200], flush=True); time.sleep(20)
    return "(Gemini no respondió)"
P = """Eres el mejor editor de YouTube Shorts del mundo. Analiza la EDICIÓN de este Short con precisión de segundo (imagen y audio).
Devuelve en español, con marcas [m:ss]:
1. GANCHO 0-3 s: qué se ve, qué se oye, qué texto aparece, por qué atrapa.
2. CORTES: lista de cada cambio de toma y tipo (corte seco, zoom, transición, congelado), y ritmo general.
3. SUBTÍTULOS/TEXTO: fuente, tamaño, color, borde, posición, cuántas palabras a la vez, animación, palabras resaltadas y cómo.
4. GRÁFICOS: flechas, círculos, logos, mapas, imágenes, emojis, stickers; cuándo aparecen y cómo se animan.
5. SONIDO: voz (tono, velocidad, emoción), música (tipo, volumen, cambios), efectos de sonido (cuáles y en qué segundo), audio original del juego.
6. CÁMARA/MOVIMIENTO: zooms, paneos, sacudidas, cámara lenta, en qué segundos.
7. ESTRUCTURA DEL GUION: frase por frase con su función (gancho, prueba, giro, final) y cómo termina (loop, pregunta, CTA).
8. LAS 5 TÉCNICAS QUE MÁS EXPLICAN SU ÉXITO, en orden."""
fichas = []
for n, u in enumerate(L[1:], 1):
    v = f"/tmp/v{n}.mp4"
    if os.path.exists(u): sh(f'cp "{u}" {v}')
    else: sh(f'curl -sSfL -o {v} "{u}"')
    dur = float(sh(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {v}") or 0)
    try:   # PySceneDetect (librería probada) detecta cortes, incluso con mucho movimiento
        from scenedetect import detect, AdaptiveDetector
        cuts = [round(a.get_seconds(), 2) for a, b in detect(v, AdaptiveDetector())][1:]
    except Exception as e:
        print("scenedetect falló, uso ffmpeg:", e, flush=True)
        sc = sh(f"ffmpeg -i {v} -vf \"select='gt(scene,0.30)',showinfo\" -an -f null - 2>&1 | grep -o 'pts_time:[0-9.]*'")
        cuts = [round(float(x.split(':')[1]), 2) for x in sc.split()]
    tomas = sorted(b - a for a, b in zip([0.0] + cuts, cuts + [dur])) or [dur]
    lv = sh(f"ffmpeg -i {v} -af ebur128 -f null - 2>&1 | grep -o 'I: *-[0-9.]* LUFS' | tail -1")
    sh(f"ffmpeg -v error -y -i {v} -vf scale=-2:960 -c:v libx264 -crf 30 -preset veryfast -c:a aac -b:a 96k /tmp/c{n}.mp4")
    g = gem([{"inline_data": {"mime_type": "video/mp4", "data": base64.b64encode(open(f'/tmp/c{n}.mp4', 'rb').read()).decode()}}, {"text": P}])
    med = f"Duración {dur:.1f}s · {len(cuts)} cortes · 1 corte cada {dur/max(1,len(cuts)):.2f}s · tomas: mín {tomas[0]:.1f}s, mediana {tomas[len(tomas)//2]:.1f}s, máx {tomas[-1]:.1f}s · volumen {lv.strip()}\nCortes en: {cuts}"
    f = f"## Video {n}: {u.split('/')[-1][:80]}\n**Medido:** {med}\n\n{g}\n"
    fichas.append(f); open(f"{OUT}/video_{n}.md", "w").write(f); print(med, flush=True)
resumen = gem([{"text": "Estos son análisis de edición de Shorts de GTA 6. Los primeros son virales (de 200 mil a 25 millones de vistas); EL ÚLTIMO es el nuestro (ZONA GTA).\n\n" + "\n\n".join(fichas) +
  "\n\nEscribe en español el MANUAL DE EDICIÓN para nuestro canal: 1) qué hacen TODOS los virales (reglas concretas con números: segundos por toma, tamaño de subtítulo, palabras por subtítulo, cuándo poner flechas, efectos de sonido, volumen de música vs voz). 2) en qué falla el nuestro comparado con ellos, punto por punto. 3) las 10 correcciones de mayor impacto, ordenadas. Sé muy concreto (valores exactos), nada genérico."}])
inv = gem([{"text": "Investiga en internet (2025-2026) qué herramientas existen para ANALIZAR la edición de YouTube Shorts virales (detectar cortes, subtítulos, efectos, retención) y para EDITAR Shorts automáticamente con estilo de editor humano (APIs o programas que se puedan usar desde código, gratis o baratas). Para cada una: qué hace, precio, si tiene API, y si serviría para un canal automatizado de Shorts de GTA 6 en español. Responde en español, en tabla, y recomienda las 3 mejores."}], tools=[{"google_search": {}}])
open(f"{OUT}/MANUAL_EDICION.md", "w").write("# Manual de edición (Gemini, comparando virales vs nuestro)\n\n" + resumen + "\n\n# Herramientas investigadas por Gemini (con Google)\n\n" + inv + "\n\n# Fichas\n\n" + "\n".join(fichas))
print("OK")
