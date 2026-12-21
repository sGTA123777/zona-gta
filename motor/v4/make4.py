# -*- coding: utf-8 -*-
"""python3 v4/make4.py <id> ...  -> out/v4/ZONA_GTA_<id>_<slug>.mp4"""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render4, mix4
try: _J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "jobs", os.environ["ZG_JOB"], "job.json"), encoding="utf-8"))
except Exception: _J = {}
LUFS = max(float(_J.get("lufs", -14)), -16.0); LUFS = min(LUFS, -13.0); TP = -1.5   # 20-dic: YouTube baja todo a -14; más fuerte solo aplasta
os.makedirs("out/v4", exist_ok=True)
for vid in sys.argv[1:]:
    tl = json.load(open(f"build4/{vid}/timeline.json"))
    render4.video(vid); mix4.build(vid)
    out = f"out/v4/ZONA_GTA_{vid}_{tl['slug']}.mp4"
    # 20-dic: volumen fijo medido (dos pasos) en vez de loudnorm dinámico, que bombeaba y aplastaba la mezcla
    import re as _re
    _m = subprocess.run(["ffmpeg", "-i", f"build4/{vid}/audio.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    _i = float(_re.findall(r"I:\s+(-?[\d.]+) LUFS", _m)[-1]); _g = LUFS - _i
    af = f"volume={_g:.2f}dB,alimiter=limit={10 ** (TP / 20):.3f}:attack=3:release=60:level=false"
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", f"build4/{vid}/video_silent.mp4", "-i", f"build4/{vid}/audio.wav", "-map", "0:v", "-map", "1:a",
                           "-c:v", "copy", "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out + ".part.mp4"])
    os.replace(out + ".part.mp4", out)
    print("OK", out, round(os.path.getsize(out) / 1e6, 1), "MB")
