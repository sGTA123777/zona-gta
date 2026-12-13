# 13-dic: prueba de formato "protagonistas de GTA hoy" con imágenes IA gratis (Pollinations) + render vertical.
import os, time, urllib.parse, subprocess, requests
os.makedirs("out", exist_ok=True); os.makedirs("ia", exist_ok=True)
BASE = ("vertical photorealistic cinematic portrait photo, {d}, nostalgic warm film grain, shallow depth of field, "
        "emotional melancholic mood, 35mm, highly detailed skin, original fictional face not resembling any real person, no text")
P = [
 ("cj", "a 58 year old african american man with grey stubble beard and short grey hair, faded white tank top under open green plaid flannel shirt, thin gold chain, standing on the porch of a worn green house in a 90s los angeles style hood at golden hour sunset, lowrider cars blurred behind"),
 ("tommy", "a 75 year old italian american man with white slicked back hair and deep wrinkles, faded blue hawaiian shirt with palm print, gold watch, sitting alone on the balcony of an old pink art deco mansion facing a miami style ocean at night, pink and cyan neon reflections, glass of whiskey"),
 ("niko", "a 48 year old eastern european man with short dark hair grey at the temples, heavy stubble, scar on eyebrow, worn brown leather jacket over grey track jacket, rainy new york style street at night, yellow taxi lights blurred, cold blue tones, sad serious eyes"),
 ("trevor", "a 59 year old bald man with messy grey beard and intense eyes softened by loneliness, dirty white t-shirt, sitting alone on the steps of a rundown desert trailer at dusk, empty beer cans, purple orange desert sky"),
 ("claude", "a 50 year old silent man with short brown hair and stubble, black leather jacket, standing alone under a bridge in a rainy 2001 style american city at night, sodium street lights, cold mood"),
]
ok = []
for n, d in P:
    q = urllib.parse.quote(BASE.format(d=d))
    for url in [f"https://image.pollinations.ai/prompt/{q}?width=1080&height=1920&model=flux&nologo=true&seed=7",
                f"https://gen.pollinations.ai/image/{q}?width=1080&height=1920&model=flux&nologo=true&seed=7"]:
        try:
            r = requests.get(url, timeout=240)
            print(n, url[:40], r.status_code, r.headers.get("content-type"), len(r.content), flush=True)
            if r.ok and r.headers.get("content-type", "").startswith("image") and len(r.content) > 50000:
                open(f"ia/{n}.jpg", "wb").write(r.content); ok.append(n); break
        except Exception as e: print(n, "error", e, flush=True)
    time.sleep(8)
print("ok:", ok)
# hoja de contacto
if ok:
    from_args = " ".join(f"-i ia/{n}.jpg" for n in ok)
    subprocess.run(f"ffmpeg -y {from_args} -filter_complex \"" + "".join(f"[{i}:v]scale=360:640,setsar=1[v{i}];" for i in range(len(ok)))
                   + "".join(f"[v{i}]" for i in range(len(ok))) + f"hstack=inputs={len(ok)}[o]\" -map \"[o]\" -q:v 3 out/hoja.jpg", shell=True)
    for n in ok: subprocess.run(f"cp ia/{n}.jpg out/{n}.jpg", shell=True)
# video de prueba: 2.8 s por retrato con zoom lento + título
F = "motor/fonts/Anton-Regular.ttf"
NOM = {"cj": "CJ · GTA SAN ANDREAS", "tommy": "TOMMY VERCETTI · VICE CITY", "niko": "NIKO BELLIC · GTA IV", "trevor": "TREVOR · GTA V", "claude": "CLAUDE · GTA III"}
partes = []
for i, n in enumerate(ok):
    txt = NOM[n].replace(":", "\\:")
    arriba = "ASÍ SE VERÍAN HOY" if i == 0 else ""
    vf = (f"scale=1188:2112,zoompan=z='min(zoom+0.0009,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=84:s=1080x1920:fps=30,"
          f"drawtext=fontfile={F}:text='{txt}':fontsize=78:fontcolor=white:borderw=6:bordercolor=black:x=(w-tw)/2:y=h*0.72")
    if arriba: vf += f",drawtext=fontfile={F}:text='{arriba}':fontsize=110:fontcolor=yellow:borderw=7:bordercolor=black:x=(w-tw)/2:y=h*0.12"
    subprocess.run(f"ffmpeg -y -loop 1 -i ia/{n}.jpg -vf \"{vf}\" -t 2.8 -c:v libx264 -pix_fmt yuv420p ia/p{i}.mp4", shell=True)
    partes.append(f"ia/p{i}.mp4")
if partes:
    open("ia/lista.txt", "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in partes))
    subprocess.run("cd ia && ffmpeg -y -f concat -safe 0 -i lista.txt -c copy ../out/prueba_nostalgia.mp4", shell=True)
print(os.listdir("out"))
