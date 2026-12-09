# Datos exactos (fecha, vistas, duración, calidad) de los mejores Shorts de comparación y de las posibles fuentes de clips
import json, subprocess
from concurrent.futures import ThreadPoolExecutor
IDS = ["9HcsJJs7vPw", "MbXDXHyPwsw", "bMnsrZnK47M", "X936GUcBZMc", "Fc0OGB4sAs0", "GItRMrvLUUA", "d6tI-ibgf_w",
       "xIV5fK7Wgz0", "qLM1zCu_ibU", "Xfk0zviSStA", "E--PL5c344I", "IyhFVSxfzpk", "e3rHxbzMaDU", "9V0aUWxv1GM",
       "0KI1FEpj0kY", "jgbnsHSLWdk", "-rGwYb8n4Bs", "p0ulnGXD8CQ"]
def info(v):
    r = subprocess.run(["yt-dlp", "-J", "--skip-download", f"https://www.youtube.com/watch?v={v}"], capture_output=True, text=True, timeout=180)
    try: d = json.loads(r.stdout); assert d
    except Exception:
        r = subprocess.run(["yt-dlp", "--flat-playlist", "-J", f"https://www.youtube.com/shorts/{v}"], capture_output=True, text=True, timeout=120)
        try: d = json.loads(r.stdout) or {}
        except Exception: d = {}
        if not d: return f"{v} | ERROR {r.stderr[-150:]}"
    h = max([f.get("height") or 0 for f in d.get("formats", []) if f.get("vcodec") != "none"] or [0])
    ch = d.get("chapters") or []
    cap = " / ".join(f"{int(c['start_time'])}s {c['title'][:25]}" for c in ch[:14])
    return (f"{v} | {d.get('upload_date')} | {d.get('view_count'):,} vistas | {d.get('like_count')} likes | {d.get('duration')} s | {h}p | "
            f"{d.get('channel')} ({d.get('channel_follower_count')} subs) | {d.get('title','')[:80]}" + (f"\n    capítulos: {cap}" if cap else ""))
with ThreadPoolExecutor(6) as ex:
    for l in ex.map(info, IDS): print(l)
for q in ["GTA 6 falling from highest point", "GTA 6 jumping from highest building", "gta 6 highest point in the map fall"]:
    r = subprocess.run(["yt-dlp", "--flat-playlist", "-J", f"ytsearch12:{q}"], capture_output=True, text=True, timeout=180)
    print("\n#", q)
    for e in (json.loads(r.stdout or "{}") or {}).get("entries", []) or []:
        if e: print(f"  {e.get('view_count') or 0:>10,} | {e.get('duration')} s | https://youtu.be/{e['id']} | {e.get('title','')[:80]}")
