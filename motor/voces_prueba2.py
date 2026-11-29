import os, subprocess, time
TXT = "GTA 6 escondió a las Tortugas Ninja, y casi nadie lo ha visto. Mira. Si vas de noche al canal del lago, el agua empieza a brillar verde… y de repente, salen cuatro tortuguitas caminando en fila. ¿Cuál era tu favorita?"
os.makedirs("out", exist_ok=True)
def mp3(wav, name): subprocess.run(f"ffmpeg -v error -y -i {wav} -b:a 128k out/{name}.mp3", shell=True)
try:
    import soundfile as sf, numpy as np, torch
    from kokoro import KPipeline
    p = KPipeline(lang_code="e")
    def gen(voice, name, speed=1.05):
        a = np.concatenate([x.audio.numpy() if hasattr(x.audio, "numpy") else x.audio for x in p(TXT, voice=voice, speed=speed)])
        sf.write("/tmp/k.wav", a, 24000); mp3("/tmp/k.wav", name); print("ok", name, flush=True)
    gen("em_alex", "kokoro_alex"); gen("em_santa", "kokoro_santa")
    va = p.load_voice("em_alex"); vb = p.load_voice("am_puck"); vc = p.load_voice("am_michael")
    gen(va * 0.7 + vb * 0.3, "kokoro_mezcla1"); gen(va * 0.6 + vc * 0.4, "kokoro_mezcla2")
except Exception as e: print("kokoro fallo", repr(e)[:400])
try:
    for v in ["es_MX-ald-medium", "es_MX-claude-high"]:
        loc, nm, q = v.split("-")
        base = f"https://huggingface.co/rhasspy/piper-voices/resolve/main/es/{loc}/{nm}/{q}/{v}.onnx"
        subprocess.run(f"curl -sL -o /tmp/{v}.onnx {base} && curl -sL -o /tmp/{v}.onnx.json {base}.json", shell=True)
        subprocess.run(["bash", "-c", f"echo '{TXT}' | piper --model /tmp/{v}.onnx --output_file /tmp/p.wav"])
        mp3("/tmp/p.wav", "piper_" + nm); print("ok piper", nm, flush=True)
except Exception as e: print("piper fallo", repr(e)[:400])
