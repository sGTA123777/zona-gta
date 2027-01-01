set -e
python3 ed.py $1_v.mp4; python3 au.py
ffmpeg -v error -y -i $1_v.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-2:LRA=11,aresample=48000,alimiter=limit=0.75:level=false" -c:a aac -b:a 256k -movflags +faststart $1.mp4
ffmpeg -v error -y -i $1.mp4 -vf "fps=4,scale=200:-1,drawtext=text='%{pts\:flt}':fontsize=20:fontcolor=yellow:box=1:boxcolor=black:y=335,tile=13x6" -frames:v 1 -q:v 4 $1.jpg
ffmpeg -i $1.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):"
