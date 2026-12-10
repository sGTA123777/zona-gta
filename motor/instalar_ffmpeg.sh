#!/usr/bin/env bash
# Instala ffmpeg en GitHub Actions sin fallar (10-dic-2026: la imagen ubuntu-26.04 a veces no trae "universe"
# y "apt-get install ffmpeg" daba "Unable to locate package"). 1) apt; 2) apt con universe; 3) binario estático.
command -v ffmpeg >/dev/null && exit 0
sudo apt-get update -qq >/dev/null 2>&1; sudo apt-get install -y -qq ffmpeg >/dev/null 2>&1 && exit 0
sudo add-apt-repository -y universe >/dev/null 2>&1; sudo apt-get update -qq >/dev/null 2>&1
sudo apt-get install -y -qq ffmpeg >/dev/null 2>&1 && exit 0
echo "apt sin ffmpeg: uso el binario estático"
curl -sSL https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-linux64-gpl.tar.xz | tar xJ -C /tmp
sudo cp /tmp/ffmpeg-master-latest-linux64-gpl/bin/ff* /usr/local/bin/ && ffmpeg -version | head -1
