# Baja las fuentes del Short "salto" (URLs de vidIQ), las deja en 1080p y hace hojas de cuadros con el segundo marcado
import subprocess, os
F = {
 "uc": "https://storage.googleapis.com/vidiq-user-videos/f6b88ee4-9958-45c8-a6f9-c20f76d890cb/7e8e80ef-ad7e-4863-93d6-8359a240a6f0.mp4?GoogleAccessId=ai-proxy-20261001%40studious-pen-429.vid.io.iam.gserviceaccount.com&Expires=1797457779&Signature=CmJmGpMtuUYT3kNiqeGku8oQhhpKuA3Ps41HUaNQ9TItu4nqLdNQqtXS8JLB2EsIqociD9XmAIc8fzrD4RQh163Us9mIEvESV16YF8sUit%2B5CpOLQ8yAVgUPyIu0bDTJN%2BdBFkCbiujTFWJMtTTLNPHD0cDCXpVvjThblmQn2wtXo7R3m5uKL4hHQEHA9rYN%2BBYpAJ%2BdolfJlsPyaKxH6RZ%2F6494lFrl%2FDVaaiMLL5chSxEfCpGqR2yWmtM1DIQtnEY9JLQw5PddHk%2F%2FVLNN%2FFxie%2B0ifNedLX%2FWc9pjg1myWwqJ5gtdQ2PYRFk0ynzyM7rpkD3RbTS4GoRTQ%2FJL3g%3D%3D",
 "cbr": "https://storage.googleapis.com/vidiq-user-videos/f6b88ee4-9958-45c8-a6f9-c20f76d890cb/c06614a2-404c-4258-ad3c-8bb83534b5a9.mp4?GoogleAccessId=ai-proxy-20261001%40studious-pen-429.vid.io.iam.gserviceaccount.com&Expires=1797457784&Signature=fVhucClMsDX9SaPilEfSgYh06unJmcf5YxJlOGY7ptO4C73MEqGj66NL99TtQ3x3tl7kLxSGX%2FqxcuA%2Fk0%2Bv%2BWClbpJhu%2FWJZwC%2F8TekihvVHnO9AzLcPspQR2EWPLpG6HKuzg25%2FN7EY9sBcd%2FN9UXxFwHiVfq038go9p3SYWGGF9CT2FqTQ8%2BB9Ke4m2IVlYg7uksk7fVwEUF2ljJ1MexCht3nWmaQKhHnZRCersmfBG3OtLBQtPUAv5Ztn%2Fig%2Bac2y5yN31LleoE51n8oSs%2FNtNJEl1wPnF6mXig8cPa4WHKUDqcsFCL7eluHoS2uQaNUn%2BXuUBesazeGOhXKMA%3D%3D",
}
os.makedirs("out", exist_ok=True)
for n, u in F.items():
    subprocess.run(["curl", "-sSfL", "-o", f"/tmp/{n}.mp4", u], check=True)
    print(n, subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height,r_frame_rate",
                                       "-of", "compact", f"/tmp/{n}.mp4"]).decode())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"/tmp/{n}.mp4", "-vf", "scale=-2:'min(1080,ih)'", "-c:v", "libx264",
                    "-crf", "17", "-preset", "fast", "-c:a", "aac", "-b:a", "192k", f"out/{n}.mp4"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"/tmp/{n}.mp4", "-vf",
                    "fps=1/2,scale=320:-1,drawtext=text='%{pts\\:hms}':x=5:y=5:fontsize=22:fontcolor=yellow:box=1:boxcolor=black,tile=8x5",
                    f"out/{n}_hoja%02d.jpg"], check=True)
print(sorted(os.listdir("out")))
