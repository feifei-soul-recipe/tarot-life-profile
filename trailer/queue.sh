#!/bin/bash
# 正式算圖：每個鏡頭一份工作，三個一起跑；算完的寫進 log/render.txt
cd "$(dirname "$0")"; mkdir -p log
printf '%s\n' "a17 0 9999" "a9 0 25" "a2 0 9999" "a9 25 9999" "a1 0 9999" "a18 0 9999" "a14 0 9999" "a4 0 9999" "a10 0 9999" "a11 0 9999" "a3 0 9999" "a16 0 9999" "a5 0 9999" "a7 0 9999" "a13 0 9999" "a10b 0 9999" "a12a 0 9999" "a2b 0 9999" "a12b 0 9999" "a12v 0 9999" "a12c 0 9999" "a12e 0 9999" "a12f 0 9999" "a12g 0 9999" "a12h 0 9999" "a12i 0 9999" "a8 0 9999" "a6 0 9999" | xargs -P 3 -L 1 bash -c 'nice -n 10 node film.js $0 1080 1920 $1 $2 out/$0 >> log/render.txt 2>&1'
echo DONE >> log/render.txt
