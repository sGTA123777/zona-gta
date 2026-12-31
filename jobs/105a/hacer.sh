set -e
python3 au.py & python3 ed.py $1_v.mp4; wait
L=$(ffmpeg -i mix0.wav -af loudnorm=I=-14:TP=-1.5:print_format=json -f null - 2>&1 | grep -E 'input_i"|input_tp"' | tr -dc '0-9.\n-' | tr '\n' ' '); echo "medido $L"
ffmpeg -v error -y -i $1_v.mp4 -i mix0.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000 -c:a aac -b:a 256k -movflags +faststart $1.mp4
ffprobe -v error -show_entries stream=codec_type,width,height,duration -of csv=p=0 $1.mp4
ffmpeg -v error -y -i $1.mp4 -vf "fps=4,scale=180:-1,drawtext=text='%{pts\:flt}':fontsize=20:fontcolor=yellow:box=1:boxcolor=black:y=300,tile=14x6" -frames:v 1 $1.jpg
