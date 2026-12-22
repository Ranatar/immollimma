#!/bin/sh
# звуковая основа (WAV в git не кладётся): шаги из кода фильма и шорох
cd "$(dirname "$0")" && node steps.js dark-gold.html steps.wav ../steps.json && python3 rustle.py rustle.wav
