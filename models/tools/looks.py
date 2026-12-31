# 比兩版的畫面：python looks.py 舊的資料夾 新的資料夾 拼圖.jpg [幾組]。差最多的排前面，上面舊、下面新
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
A, B, OUT = sys.argv[1:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 36; R = []
for f in sorted(os.listdir(A)):
    if not os.path.exists(f'{B}/{f}'): print('新的沒有', f); continue
    a, b = [Image.open(f'{d}/{f}').convert('RGB').resize((180, 240), Image.BOX) for d in (A, B)]; g = [np.asarray(q.filter(ImageFilter.GaussianBlur(1.5)), float) for q in (a, b)]; d = np.abs(g[0] - g[1]).mean(2); R.append((d.mean(), np.percentile(d, 98), f[:-4], a, b))
R.sort(key=lambda r: -r[0]); print('\n'.join('%-10s 平均差 %5.2f  大的地方 %5.1f' % (r[2], r[0], r[1]) for r in R))
C = 12; T = R[:N]; o = Image.new('RGB', (C * 184, -(-len(T) // C) * 496), (40, 40, 40)); w = ImageDraw.Draw(o)
for i, r in enumerate(T): x, y = i % C * 184, i // C * 496; o.paste(r[3], (x, y)); o.paste(r[4], (x, y + 242)); w.text((x + 4, y + 3), r[2], fill=(255, 220, 120))
o.save(OUT, quality=88)
