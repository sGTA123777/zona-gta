# Música: phonk sin copyright (NCS y similares) más vista, para el Short del salto
import json, subprocess
for q in ["NCS phonk release", "phonk no copyright NCS", "drift phonk no copyright music free to use", "NoCopyrightSounds phonk"]:
    r = subprocess.run(["yt-dlp", "--flat-playlist", "-J", f"ytsearch15:{q}"], capture_output=True, text=True, timeout=180)
    print("\n#", q)
    for e in (json.loads(r.stdout or "{}") or {}).get("entries", []) or []:
        if e: print(f"  {e.get('view_count') or 0:>12,} | {e.get('duration')} s | https://youtu.be/{e['id']} | {(e.get('channel') or '')[:22]} | {e.get('title','')[:70]}")
