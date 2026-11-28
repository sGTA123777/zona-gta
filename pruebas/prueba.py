# Canal (uploader) de cada video fuente, para los créditos
import subprocess, json
ids = ["_EnkF4qSd_w", "VveGhDSYq9o", "LN-kS0giqrs", "DHpqBx0ZBSc", "09839DpTctU", "Q0ngG4lefGo"]
for v in ids:
    r = subprocess.run(["yt-dlp", "-J", "--skip-download", f"https://www.youtube.com/watch?v={v}"], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout); print(v, "|", d.get("channel") or d.get("uploader"), "|", d.get("uploader_id"), "|", d.get("title"), "|", d.get("duration"))
    except Exception:
        print(v, "ERROR", r.stderr[-300:])
