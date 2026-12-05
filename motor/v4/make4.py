# -*- coding: utf-8 -*-
"""python3 v4/make4.py <id> ...  -> out/v4/ZONA_GTA_<id>_<slug>.mp4"""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render4, mix4
try: _J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "jobs", os.environ["ZG_JOB"], "job.json"), encoding="utf-8"))
except Exception: _J = {}
LUFS = float(_J.get("lufs", -14)); TP = -1.0 if LUFS > -12 else -1.5
os.makedirs("out/v4", exist_ok=True)
for vid in sys.argv[1:]:
    tl = json.load(open(f"build4/{vid}/timeline.json"))
    render4.video(vid); mix4.build(vid)
    out = f"out/v4/ZONA_GTA_{vid}_{tl['slug']}.mp4"
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", f"build4/{vid}/video_silent.mp4", "-i", f"build4/{vid}/audio.wav", "-map", "0:v", "-map", "1:a",
                           "-c:v", "copy", "-af", f"loudnorm=I={LUFS}:TP={TP}:LRA=9", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out + ".part.mp4"])
    os.replace(out + ".part.mp4", out)
    print("OK", out, round(os.path.getsize(out) / 1e6, 1), "MB")
