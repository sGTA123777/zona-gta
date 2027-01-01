ffmpeg -v error -y -i mix.wav -af "acompressor=threshold=-14dB:ratio=2:attack=10:release=150,loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=.84:level=false,aresample=48000" m2.wav
ffmpeg -v error -y -i $1 -i m2.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $2
ffmpeg -hide_banner -i $2 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2; ffmpeg -v error -y -i $2 -ar 16000 -ac 1 /tmp/f16.wav; python3 /tmp/tr.py /tmp/f16.wav
