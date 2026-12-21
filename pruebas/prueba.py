import subprocess
Q=["GTA Vice City Tommy can't swim drowning","GTA 5 underwater UFO submarine","GTA 6 kraken shipwreck underwater","GTA 6 scuba diving ocean floor","GTA San Andreas CJ swimming underwater"]
for q in Q:
    print("##",q)
    r=subprocess.run(["yt-dlp","--flat-playlist","--print","%(id)s | %(view_count)s | %(duration)s | %(title)s",f"ytsearch10:{q}"],capture_output=True,text=True,timeout=120)
    print(r.stdout or r.stderr[-500:])
