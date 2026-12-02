# -*- coding: utf-8 -*-
"""Oído + vista para Claude: analiza videos y deja todo en texto.
python motor/oido.py jobs/oido.txt out_dir
oido.txt: 1a línea = etiqueta; luego una URL por línea (YouTube, Twitch, TikTok, mp4...).
Por cada video: transcripción palabra por palabra (Whisper), análisis de audio+imagen con
Gemini (sonidos, gritos, risas, música, emociones, mejores momentos), picos de volumen y hojas de fotogramas."""
import sys, os, json, base64, subprocess, re, requests
lines = [l.strip() for l in open(sys.argv[1]) if l.strip() and not l.startswith("#")]
OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True); KEY = os.environ.get("GEMINI_KEY", "")
def sh(c): print("+", c[:150], flush=True); return subprocess.run(c, shell=True, check=True, capture_output=True, text=True).stdout
def mmss(t): return "%d:%04.1f" % (int(t // 60), t % 60)
PROMPT = """Analiza este video (imagen Y audio) como editor de YouTube Shorts. Responde en español con:
1. RESUMEN: qué pasa, en 2 líneas.
2. LÍNEA DE TIEMPO: cada evento con marca [m:ss]: qué se ve, qué se dice (cita corta), y TODOS los sonidos
   (gritos, risas, golpes, choques, explosiones, disparos, música, silencios) y la emoción/tono de quien habla.
3. MEJORES MOMENTOS para un Short: inicio-fin exactos y por qué enganchan (sorpresa, risa, reacción, clímax).
4. TEXTO EN PANTALLA o marcas de agua de otros canales (dónde y cuándo).
5. IDIOMA/ACENTO y si hay groserías (cuándo).
Sé preciso con los tiempos."""
whisper = None
md = [f"# Análisis: {lines[0]}\n"]
for n, url in enumerate(lines[1:], 1):
    d = f"{OUT}/v{n}"; os.makedirs(d, exist_ok=True); v = f"{d}/video.mp4"
    if os.path.exists(url): sh(f'cp "{url}" "{v}"')
    else:
      try:
        sh(f'yt-dlp -q --no-playlist --extractor-args "youtube:player_client=default,mweb" -f "bv*[height<=1080]+ba/b" --merge-output-format mp4 -o "{v}" "{url}"')
      except subprocess.CalledProcessError:
        sh(f'curl -sSfL -o "{v}" "{url}"')
    dur = float(sh(f'ffprobe -v error -show_entries format=duration -of csv=p=0 "{v}"'))
    md.append(f"\n## Video {n}: {url}\nDuración: {mmss(dur)}\n")
    # 1) Whisper: lo que se dice, con tiempo de cada palabra
    sh(f'ffmpeg -v error -y -i "{v}" -ac 1 -ar 16000 "{d}/a.wav"')
    if whisper is None:
        from faster_whisper import WhisperModel
        whisper = WhisperModel("small", device="cpu", compute_type="int8")
    import wave, numpy as np
    with wave.open(f"{d}/a.wav") as wf: audio = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
    segs, info = whisper.transcribe(audio, language=None, word_timestamps=True, vad_filter=True)
    palabras, frases = [], []
    for s in segs:
        frases.append(f"[{mmss(s.start)}-{mmss(s.end)}] {s.text.strip()}")
        palabras += [{"w": w.word.strip(), "t": round(w.start, 2), "e": round(w.end, 2)} for w in (s.words or [])]
    json.dump(palabras, open(f"{d}/palabras.json", "w"), ensure_ascii=False)
    md.append(f"### Lo que se dice (Whisper, idioma {info.language})\n" + "\n".join(frases) + "\n")
    # 2) Picos de volumen (gritos, choques, explosiones)
    lv = sh(f'ffmpeg -v info -i "{v}" -af "astats=metadata=1:reset=15,ametadata=print:key=lavfi.astats.Overall.RMS_level" -f null - 2>&1 || true')
    vals = [float(x) for x in re.findall(r"RMS_level=(-?[\d.]+)", lv)]
    if vals:
        step = dur / len(vals); top = sorted(range(len(vals)), key=lambda i: -vals[i])[:8]
        md.append("### Picos de volumen\n" + ", ".join(f"{mmss(i*step)} ({vals[i]:.0f} dB)" for i in sorted(top)) + "\n")
    # 3) Hojas de fotogramas (1 por segundo, con tiempo)
    sh(f'ffmpeg -v error -y -i "{v}" -vf "fps=1,scale=320:-2,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text=%{{eif\\:t\\:d}}:x=4:y=4:fontsize=22:fontcolor=yellow:box=1:boxcolor=black,tile=6x5" "{d}/hoja_%02d.jpg" || ffmpeg -v error -y -i "{v}" -vf "fps=1,scale=320:-2,tile=6x5" "{d}/hoja_%02d.jpg"')  # 1 cuadro por segundo, 30 por hoja
    # 4) Gemini mira y escucha el video completo
    if KEY:
        sh(f'ffmpeg -v error -y -i "{v}" -t 900 -vf "scale=-2:360,fps=1" -c:v libx264 -crf 32 -preset veryfast -c:a aac -b:a 64k -ac 1 "{d}/chico.mp4"')
        b64 = base64.b64encode(open(f"{d}/chico.mp4", "rb").read()).decode()
        body = {"contents": [{"parts": [{"inline_data": {"mime_type": "video/mp4", "data": b64}}, {"text": PROMPT}]}]}
        txt = "(Gemini no respondió)"
        for m in ["gemini-3.8-flash", "gemini-flash-latest", "gemini-3.8-flash", "gemini-3.5-flash-lite"]:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                              headers={"x-goog-api-key": KEY}, json=body, timeout=600)
            if r.ok:
                try: txt = r.json()["candidates"][0]["content"]["parts"][0]["text"]; break
                except Exception: pass
            print(m, r.status_code, r.text[:200], flush=True); __import__("time").sleep(20)
        md.append(f"### Gemini (vio y escuchó el video)\n{txt}\n")
    for f in ("a.wav", "chico.mp4"):
        if os.path.exists(f"{d}/{f}"): os.remove(f"{d}/{f}")
open(f"{OUT}/analisis.md", "w").write("\n".join(md)); print("OK")
