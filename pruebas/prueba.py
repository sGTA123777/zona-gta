import subprocess
for v in ["D2nOcgWsG1k","QETiKEP7VVM","6wc8R7-Vo2s"]:
    r=subprocess.run(["yt-dlp","--skip-download","--print","%(id)s | %(channel)s | %(uploader_id)s",f"https://www.youtube.com/watch?v={v}"],capture_output=True,text=True,timeout=120)
    print(r.stdout.strip() or r.stderr[-300:])
