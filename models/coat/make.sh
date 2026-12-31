#!/bin/bash
# 撐傘的人的大衣，從紙樣一路做到網站。bash make.sh 工作資料夾
#   PY   有 numpy、scipy、opencv、pillow 的 python
#   BL   有 mathutils 的 python（Blender 的）
#   MESHOPT=路徑/x.js   meshoptimizer
#   MAKEHUMAN=路徑/makehuman/data   身體的底稿（models/README.md 最上面有寫）
#   ../pose.pkl   撐傘的姿勢，head.py 的 pose_all() 會做
# 做好的在 工作資料夾/out：coat.json、man.json 放進 kitchen/assets/m，coat_n.jpg、coat_a.webp、man_n.jpg、man_a.webp 放進 kitchen/assets/t
set -e
C=$(cd "$(dirname "$0")" && pwd); R=$C/../..; mkdir -p "$1/cut" "$1/out"; cd "$1"; PY=${PY:-python3}; BL=${BL:-python3}; export PYTHONDONTWRITEBYTECODE=1
for f in cloth ras; do g++ -O3 -march=native -fopenmp -shared -fPIC "$C/$f.cpp" -o $f.so; done
[ -f old_man.json ] || git -C "$R" show a22062e:kitchen/assets/m/man.json > old_man.json                   # 換大衣之前的最後一版
[ -f old.pkl ] || $PY "$C/old.py" old_man.json "$R/kitchen/assets/m/bag.json"
[ -f poses.npz ] || $PY "$C/poses.py"
[ -f fall.npz ] || $PY "$C/wearit.py" fall .0078 B=9e-5 shear=120 thr=4 h=3.5e-4 wind=3.0                 # 布自己垂下來，一分鐘左右
$PY "$C/untie.py" fall coat                                                                               # 手肘內側纏在一起的地方撫平
$PY "$C/dress.py" coat mesh; $PY "$C/scarf.py"; $PY "$C/dress.py" coat mesh                               # 領子要等圍巾墊好才知道壓多低，所以跑兩次
node "$C/cut.mjs" 15000 4200
node "$C/../walk/poses.mjs" walk.json; $BL "$C/open.py" old_man.json walk.json
$PY "$C/bake.py" coat 2048
$PY "$C/export.py" out; cp coat_n.jpg coat_a.webp out/
for f in man_a.webp man_n.jpg; do git -C "$R" show a22062e:kitchen/assets/t/$f > old_$f; done
$PY "$C/tidy.py" out/man.json old_man_a.webp old_man_n.jpg out                                             # 人的貼圖：空出來的地方塗平，手腕的深淺接平
$BL "$C/legs.py" out/coat.json out/man.json walk.json                                                     # 走路時腿有沒有戳出來
