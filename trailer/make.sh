#!/bin/bash
# 合成並轉檔：make.sh 30|15 （分四段一起合成，再壓成 mp4）
cd "$(dirname "$0")"; F=$1; N=$((F*24)); Q=$((N/4)); rm -rf fr$F; mkdir -p fr$F ship
for k in 0 1 2 3; do ${PY:-python3} comp.py $F $((k*Q)) $(((k+1)*Q)) fr$F & done; wait
[ "$(ls fr$F/*.jpg | wc -l)" = "$N" ] || { echo "格數不對"; exit 1; }
ffmpeg -y -v error -framerate 24 -i fr$F/%04d.jpg -i audio/$F.wav -vf "scale=1080:1920:in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p" -c:v libx264 -preset ${PRE:-medium} -crf ${CRF:-23} -maxrate 18M -bufsize 30M -profile:v high -level 4.2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -movflags +faststart -shortest ship/$F.mp4
ls -la ship/$F.mp4; ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration,pix_fmt,sample_rate,channels -of compact ship/$F.mp4
