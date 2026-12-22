#!/bin/sh
# звуковая основа (WAV в git не кладётся): make_sounds.sh голос.onnx — шаги из кода фильма и шёпот
cd "$(dirname "$0")" && node steps.js dark-gold.html steps.wav ../steps.json && python3 whisper_lines.py "$1" whisper && python3 whisper_track.py whisper whisper.wav
