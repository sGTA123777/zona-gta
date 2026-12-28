python3 video.py r 0 18 v1.mp4 & python3 video.py r 18 99 v2.mp4 & wait
printf "file v1.mp4\nfile v2.mp4\n" > l.txt; ffmpeg -nostdin -v error -y -f concat -safe 0 -i l.txt -i final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart "$1"
ffprobe -v error -show_entries stream=codec_type,nb_frames,duration -of csv=p=0 "$1"; ls -la "$1" | cut -c20-60
