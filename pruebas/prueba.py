# Audio de NCS "RAIZHELL - Faster" (libre con crédito) para el Short del salto
import subprocess, os
U = "https://storage.googleapis.com/vidiq-user-videos/f6b88ee4-9958-45c8-a6f9-c20f76d890cb/742dc4c1-6643-419e-8f52-61d3af325468.mp4?GoogleAccessId=ai-proxy-20261001%40studious-pen-429.vid.io.iam.gserviceaccount.com&Expires=1797461264&Signature=JligRX4v2nxkCoarSBBXncHC77EuqVIEl0%2FaAXDG3VW2mM5Nk2GKpJWUizSrB1Hvmz6tXvsuppA1deMgdc1u9eHbCcSFbkPbmxSRfK12M4anauL91pVMp2dy7hCtm4HybcaavlKMrmfuN8lDlQHuPRR%2F1kKmOe3z1oQymXY56%2BrVS3j4d9kY4GhfRHG6MXhbhbqeG6VNHaDTlPi4Ru5%2BjJIV5NeFZT24rSW25mrSFw9hC7cL1wXiy4BnOKYOIR8t4xpcVYuzQNGJbhdEPICNDtOxo3UHxp%2BNo7OgPHQ5oOVcPO12UoqD0yL82sd9DfU8XExKd5w87TLClKcCFIsd9A%3D%3D"
os.makedirs("out", exist_ok=True)
subprocess.run(["curl", "-sSfL", "-o", "/tmp/ncs.mp4", U], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/ncs.mp4", "-vn", "-c:a", "libmp3lame", "-b:a", "256k", "out/faster.mp3"], check=True)
print(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "out/faster.mp3"]).decode())
