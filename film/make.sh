#!/bin/bash
# Build the film from nothing: ./make.sh [workers]   (needs ffmpeg, Python 3.11+, `pip install -r requirements.txt`; about 20 minutes on 4 cores)
set -e; cd "$(dirname "$0")"; W=${1:-4}; mkdir -p out
python3 get_samples.py vsco; python3 cues.py; VSCO=vsco python3 score.py out/score.wav
python3 -c "
N=int(247*24); k=24
for i in range(k): print(i*N//k,(i+1)*N//k,'%02d'%i)" | xargs -P "$W" -L1 sh -c 'python3 film.py chunk $0 $1 out/f$2.mp4'
for i in $(seq -w 0 23); do echo "file 'f$i.mp4'"; done > out/list.txt
ffmpeg -y -f concat -safe 0 -i out/list.txt -i out/score.wav -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart out/keep-the-pen.mp4
