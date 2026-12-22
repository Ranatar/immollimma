#!/bin/sh
# mux.sh фильм.mp4 выход.mp4 — громкость поднимается одним числом: loudnorm комплекта в динамическом режиме
# вытягивает тихое начало до громкости напева и стирает форму. Пики шагов держит лимитер.
cd "$(dirname "$0")/.." || exit 1
I=$(ffmpeg -hide_banner -nostats -i out/audio.wav -af ebur128 -f null - 2>&1 | sed -n 's/^ *I: *\(-[0-9.]*\) LUFS/\1/p' | tail -1)
G=$(python3 -c "print(round(-17.5-($I),2))"); echo "измерено $I LUFS, усиление $G дБ"
F="volume=${G}dB,alimiter=limit=0.84:level=false:attack=2:release=60:latency=true,atrim=0:86,afade=t=out:st=84.6:d=1.4"
ffmpeg -y -loglevel error -i out/audio.wav -af "$F" -ar 48000 -c:a libmp3lame -b:a 320k out/audio.mp3
ffmpeg -y -loglevel error -i "$1" -i out/audio.wav -map 0:v:0 -map 1:a:0 -c:v copy -af "$F" -ar 48000 -c:a aac -b:a 256k -movflags +faststart "$2"
