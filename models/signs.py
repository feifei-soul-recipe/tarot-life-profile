"""巷子裡每一樣有字的東西。字的內容在 words.js，改了句子重印一次就好。照片放在 PHOTOS 指到的資料夾，用 tools/photos.js 拍。
FONTS=字型資料夾 PHOTOS=照片資料夾 python signs.py look 名字,名字 輸出資料夾     看一眼，一樣一張圖
                                              bake 輸出資料夾 [0 1 2 3]    印好，拼成四張大圖（ink0 到 ink3），後面可以只寫要重印哪幾張
                                              single 輸出資料夾            自己一張圖的：販賣機的面板、手冊、門上的便條、22 號門牌
                                              map 輸出資料夾               每一樣在哪一張的哪裡，寫進 kitchen/js/lane/inkmap.js"""
import sys, os, json, subprocess, functools
import numpy as np, cv2
from ink import Sheet, lin, srgb, hexc, step, mix
HERE = os.path.dirname(os.path.abspath(__file__)); LANE = HERE + '/words.js'

@functools.lru_cache(None)
def TXT():
    js = "import('file://%s').then(m=>console.log(JSON.stringify(m.W)))" % os.path.abspath(LANE); return json.loads(subprocess.run(['node', '--input-type=module', '-e', js], capture_output=True, text=True, check=True).stdout)

# ---------- 門牌：壓印的鐵牌，烤漆，字和框是凸的，漆磨掉了 ----------
def screw(s, x, y, r=3.4, turn=20, rusty=.5):
    d = np.hypot(s.x - x, s.y - y); m = s.edge(r - d); s.h = mix(s.h, .9 * np.sqrt(np.clip(1 - (d / (r * 1.25)) ** 2, 0, 1)) + .5, m); a = np.radians(turn); u = (s.x - x) * np.cos(a) + (s.y - y) * np.sin(a); v = -(s.x - x) * np.sin(a) + (s.y - y) * np.cos(a); slot = np.maximum(s.edge(.42 - np.abs(u)) * s.edge(r * .62 - np.abs(v)), s.edge(.42 - np.abs(v)) * s.edge(r * .62 - np.abs(u))); s.h -= slot * .55
    ru = np.clip(rusty + .5 * s.noise(2.2, 3), 0, 1); s.over(m, mix(hexc('#8d8f8c'), hexc('#5a3418'), ru[..., None]), 1, .5); s.over(slot, '#0d0b0a', .8); s.over(np.exp(-np.maximum(d - r, 0) / .55) * (1 - m), '#120e0b', .75)
def plate(no, name='配方巷', w=205, h=115, ppm=5, seed=3, old=.5, loose=False):
    s = Sheet(w, h, ppm, '#0f4a43', .30, seed); green = hexc('#0f4a43')
    # 凸起來的字和框
    fr = s.frame(7, 7, w - 7, h - 7, 2.6, 7.5); k = w / 205; t = np.maximum.reduce([s.text('round', name, w / 2, 33 * k, 25 * k, 600, 5.5 * k), s.text('round', no, w / 2 - 11 * k, 75 * k, 64 * k, 600, 2 * k), s.text('round', '號', w / 2 + 43 * k, 87 * k, 21 * k, 600)]); d = np.maximum(s.dist(s.blur(t, .10)), s.dist(fr)); up = step(-.55, .75, d); s.h = up * 1.05
    s.h += .55 * s.noise(75, 2) + .10 * s.noise(18, 2); rim = np.minimum(np.minimum(s.x, w - s.x), np.minimum(s.y, h - s.y)); s.h -= .9 * step(2.4, 0, rim)
    # 烤漆：太陽曬得有深有淺；字是後來用滾筒刷上去的白漆，邊緣會少一點、過頭一點
    cl = s.noise(46, 3); s.rgb = green * (1 + .16 * cl + .10 * s.noise(7, 3) + .16 * (.5 - s.y / h))[..., None]; s.r += .06 * s.noise(9, 3)
    d2 = d + .30 * s.noise(1.5, 3) + .10 * s.noise(.5, 2); wh = s.edge(d2 + .10, .10); worn = step(.62, 1.05, .52 * old + .42 * s.noise(7, 3) + .30 * s.noise(1.1, 3) + .42 * np.exp(-(d / .42) ** 2)); s.over(wh * (1 - worn * .86), hexc('#dfe0d2') * (1 + .06 * s.noise(12, 3))[..., None], 1, .42)
    # 積在字腳邊的灰、雨帶下來的髒
    low = np.exp(-np.maximum(-d, 0) / 1.5) * (1 - up); s.over(low * (.42 + .25 * s.noise(9, 2)), '#0b1512', 1, .62); s.over(step(-.1, 1.3, s.noise(30, 3, (.35, 3)) + .9 * (s.y / h - .55)) * .30, '#4a4a3c', 1, .66)
    # 掉漆：邊緣和框上，先看到底漆，再看到鏽
    edge = np.exp(-rim / 2.6); ch = .34 * old + .36 * s.noise(10, 3) + .38 * s.noise(1.9, 3) + .52 * edge + .12 * np.exp(-(d / .8) ** 2) - .92; chip = step(0, .05, ch); core = step(.07, .20, ch); s.h -= chip * .16; s.over(chip, hexc('#6f675a') * (1 + .25 * s.noise(2, 2))[..., None], 1, .7); s.over(core, mix(hexc('#3a1c0d'), hexc('#7a4019'), step(-.6, .9, s.noise(1.2, 3))[..., None]), 1, .86)
    pts = [(11.5, 11.5), (w - 11.5, 11.5), (11.5, h - 11.5), (w - 11.5, h - 11.5)]; pts = [(x + (6.5 if x < w / 2 else -6.5), y + (6.5 if y < h / 2 else -6.5)) for x, y in pts]; hole = np.zeros_like(s.h)
    for i, (x, y) in enumerate(pts): hole = np.maximum(hole, s.disc(x, y, 3.0, .5))
    tr = s.pull(np.clip(core * .55 + hole, 0, 1), 26 * k, 1.0) * np.clip(.55 + .5 * s.noise(4, 2, (.5, 4)), 0, 1); s.rgb *= 1 - (np.clip(tr, 0, 1) * .62 * old)[..., None] * np.array([.10, .42, .70], 'f4'); s.over(tr * .34 * old, '#6e3a17', 1, .7)
    for i, (x, y) in enumerate(pts):
        if loose and i == 1: m = s.disc(x, y, 2.3); s.over(m, '#050505', 1, .9); s.h -= m * 1.2; s.over(s.ring(x, y, 2.8, 1.0, .3), '#6a3516', .9, .85); continue      # 掉了一顆
        screw(s, x, y, 3.3, s.rs.uniform(0, 90), .35 + .4 * old)
    # 細刮痕
    sc = np.zeros_like(s.h)
    for _ in range(26): x, y, a, l = s.rs.uniform(0, w), s.rs.uniform(0, h), s.rs.normal(.2, .5), s.rs.uniform(4, 30); sc = np.maximum(sc, s.line([(x, y), (x + l * np.cos(a), y + l * np.sin(a))], .16) * s.rs.uniform(.2, .8))
    s.over(sc * .5, '#8fa39a'); s.h -= sc * .03; s.rgb *= s.cavity(1.1, .5)[..., None]; s.a = s.rect(0, 0, w, h, 6); return s
def front(): return plate('22', loose=True)
def plate21(): return plate('21', w=200, h=110, ppm=3.4, seed=8, old=.72)
def rear():
    """門牌的背面：沒有上漆的鍍鋅鐵皮，正面的字凹過來，有人用白色的漆筆寫了字"""
    w, h = 205, 115; f = front(); s = Sheet(w, h, 5, '#777d7b', .46, 5); s.h = -f.h[:, ::-1] * .62 + .10 * s.noise(20, 2); sp = step(-.35, .75, s.noise(16, 1) + .7 * s.noise(7, 2)); s.rgb = hexc('#6d7472') * (1 + .20 * (sp - .5) + .10 * s.noise(30, 3))[..., None]; s.r += .10 * (sp - .5) + .05 * s.noise(3, 2)      # 鋅的花紋
    s.over(step(.1, 1.2, s.noise(26, 3) + .5 * (s.y / h)) * .42, '#a9aca5', 1, .78); s.stain(.62, 44, .9, (.42, .38, .32)); rim = np.minimum(np.minimum(s.x, w - s.x), np.minimum(s.y, h - s.y)); ru = step(.35, .9, np.exp(-rim / 7) * .95 + .42 * s.noise(9, 3) + .25 * s.noise(1.6, 3)); s.over(ru, mix(hexc('#4b2410'), hexc('#8a4a1f'), step(-.7, .8, s.noise(1.3, 3))[..., None]), .92, .88); s.h -= ru * .08; s.over(s.pull(ru * .6, 16) * .32, '#7b431c', 1, .75)
    T = TXT()['back']; a = s.text('pen', T[0], w / 2 - 3, 37, 84, 400, 3, jig=.5, rot=-3); b = s.text('pen', T[1], w / 2 + 3, 83, 47, 400, 5, jig=.5, rot=-2); ink = np.maximum(s.edge(s.dist(s.warp(a, .5, 14)) + 1.15, .12), s.edge(s.dist(s.warp(b, .35, 10)) + .72, .10)); dry = np.clip(1.05 - .75 * step(.25, 1.0, s.noise(3.2, 3, (2.5, .6)) + .25 * s.noise(.8, 2)), 0, 1); s.h += ink * .10 + ink * .03 * s.noise(1.1, 2, (3, .5)); s.over(ink * dry, '#e9e6d8', .95, .38)
    for x, y in [(18, 18), (w - 18, 18), (18, h - 18), (w - 18, h - 18)]: m = s.disc(x, y, 2.4); s.over(s.disc(x, y, 5.5, 1.6) * .7, '#4a2611', 1, .85); s.over(m, '#060505', 1, .9); s.h += s.ring(x, y, 3.0, 1.2, .3) * .3
    s.rgb *= s.cavity(1.4, .7)[..., None]; s.a = s.rect(0, 0, w, h, 6); return s


# ---------- 公用電話：漆在鐵上的字、會亮的螢幕、印在按鍵上的數字、貼上去的說明 ----------
def scuff(s, k=.5, seedy=9):
    """常常被摸的東西：角落先磨掉，中間是一絲一絲的刮痕"""
    rim = np.minimum(np.minimum(s.x, s.w - s.x), np.minimum(s.y, s.h_ - s.y)); m = step(0, .10, k * .5 + .34 * s.noise(seedy, 3) + .40 * s.noise(1.1, 3) + .60 * np.exp(-rim / 1.5) - .84)
    for _ in range(int(30 * k)): x, y, a, l = s.rs.uniform(0, s.w), s.rs.uniform(0, s.h_), s.rs.normal(-.3, .7), s.rs.uniform(3, 26); m = np.maximum(m, s.line([(x, y), (x + l * np.cos(a), y + l * np.sin(a))], .13) * s.rs.uniform(.2, .75))
    return m
def handset(s, x, y, r, w=.0):
    """話筒的圖示"""
    a = np.arctan2(s.y - y, s.x - x); d = np.hypot(s.x - x, s.y - y); arc = s.edge(r * .20 - np.abs(np.hypot(s.x - x - r * .55, s.y - y + r * .55) - r * 1.15)) * (s.x < x + r * .45) * (s.y > y - r * .45); u = lambda cx, cy: s.rect(cx - r * .34, cy - r * .34, cx + r * .34, cy + r * .34, r * .16); return np.clip(arc + u(x - r * .52, y - r * .52) + u(x + r * .52, y + r * .52), 0, 1)
def phname():
    """公用電話那一條：藍綠色的漆，白字是網印"""
    w, h = 190, 47; s = Sheet(w, h, 5.2, '#176a70', .34, 21); s.rgb *= (1 + .10 * s.noise(40, 3) + .05 * s.noise(3, 2))[..., None]; s.h = .10 * step(0, .8, s.dist(s.rect(0, 0, w, h, 3))); t = s.text('round', TXT()['phone'][0], w / 2 + 12, h / 2, 27, 700, 2.6); ic = handset(s, 25, h / 2, 9.5); m = np.maximum(t, ic); s.over(m * np.clip(1.02 - .10 * step(.2, .9, s.noise(2, 3)), 0, 1), '#eceee6', 1, .40); s.h += m * .035
    sc = scuff(s, .34); s.over(sc, mix(hexc('#7f8787'), hexc('#4a5254'), step(-.5, .8, s.noise(3, 2))[..., None]), 1, .42); s.h -= sc * .07; s.over(step(0, 1.3, s.noise(24, 3) + .5) * .16, '#1a1712', 1, .6); s.a = s.edge(s.dist(s.rect(.4, .4, w - .4, h - .4, 3)) + .15 * s.noise(1.2, 2), .12); s.rgb *= s.cavity(.6, .4)[..., None]; return s
def hood():
    """電話亭頂上那一條燈片：壓克力，裡面有燈管，字是貼上去的"""
    w, h = 264, 65; s = Sheet(w, h, 3.6, '#ffffff', .3, 22); g = .60 + .40 * np.exp(-((s.y - h * .47) / 17) ** 2) - .16 * step(w * .38, w * .5, np.abs(s.x - w / 2)); s.rgb = hexc('#bfe6e2') * g[..., None]; t = np.maximum(s.text('round', TXT()['phone'][0], w / 2 + 16, h / 2, 37, 700, 5), handset(s, 38, h / 2, 13)); s.over(s.blur(t, .25), '#0d5560', .94); s.rgb *= (1 - .32 * step(.2, 1.4, s.noise(26, 3) + .9 * (s.y / h) ** 3))[..., None]
    for _ in range(9): s.over(s.disc(s.rs.uniform(10, w - 10), h - s.rs.uniform(3, 9), s.rs.uniform(.4, 1.1), .25), '#1a2622', .75)       # 飛進去出不來的小蟲
    s.rgb *= s.rect(1, 1, w - 1, h - 1, 3, .8)[..., None] * .8 + .2; return s
def lcd():
    """液晶：背光是黃綠色的，字是黑的，沒亮的那幾劃也隱約看得到"""
    w, h = 154, 44; s = Sheet(w, h, 3.6, '#9fb062', .2, 23); s.rgb *= (.72 + .34 * np.exp(-((s.x - w * .30) / 70) ** 2) + .05 * s.noise(30, 2))[..., None]; al = dict(size=25, weight=400); a, b = s.text('seg', '88:88', w / 2, h / 2 + 1.6, 25, 400, 1.2, slant=5), s.text('seg', TXT()['phone'][1], w / 2, h / 2 + 1.6, 25, 400, 1.2, slant=5); s.over(a, '#33401b', .10); sh = np.roll(np.roll(s.blur(b, .5), 3, 0), 3, 1); s.over(sh, '#4b5a24', .30); s.over(b, '#10160a', .95)
    u = np.abs(((s.x * 1.6) % 1) - .5); s.rgb *= (1 - .06 * step(.36, .5, u))[..., None]; e = s.rect(2.6, 2.6, w - 2.6, h - 2.6, 1.6, 1.2); s.rgb *= (e * .93 + .07)[..., None]; return s
KEYS = ['1', '2 ABC', '3 DEF', '4 GHI', '5 JKL', '6 MNO', '7 PQRS', '8 TUV', '9 WXYZ', '*', '0', '#']
def key(i):
    """按鍵：字是刻進去再填黑漆的，常按的那幾顆磨淡了"""
    w, h = 29.6, 24.8; s = Sheet(w, h, 6.5, '#a3a7a6', .36, 40 + i); s.rgb *= (1 + .05 * s.noise(9, 2) + .05 * s.noise(.7, 2, (9, .4)))[..., None]; n, *ab = KEYS[i].split(' '); m = s.text('round', n, w / 2 - (4.6 if ab else 0), h / 2 + (2.6 if n == '*' else 0), 17 if n != '*' else 22, 600)
    if ab: m = np.maximum(m, s.text('sans', ab[0], w / 2 + 6.4, h / 2 + 1.4, 5.2, 700, .1))
    wear = {4: .75, 1: .55, 0: .45, 6: .5, 10: .6}.get(i, .2); fill = np.clip(1.05 - wear * step(-.3, .8, s.noise(3.4, 3)) , .12, 1); s.h -= m * .28; s.over(m * fill, '#15181a', .95, .6); d = np.hypot((s.x - w / 2) / w, (s.y - h / 2) / h); s.over(step(.30, .62, d + .06 * s.noise(4, 2)) * .5, '#2b2c29', 1, .7); s.a = s.rect(.3, .3, w - .3, h - .3, 2.4, .25); s.rgb *= s.cavity(.5, .7)[..., None]; return s
def phline():
    """說明牌：鋁片蝕刻，邊角翹起來一點"""
    w, h = 238, 62; s = Sheet(w, h, 4.3, '#d5d6cf', .42, 24); s.rgb *= (1 + .035 * s.noise(.6, 2, (40, .5)) + .06 * s.noise(50, 2))[..., None]; S = TXT()['phone']; s.h = .14 * step(0, 1.2, s.dist(s.rect(0, 0, w, h, 4))); bk = np.maximum(s.frame(4, 4, w - 4, h - 4, .8, 3), s.text('round', S[2], w / 2, 21.5, 23, 700, 1.4)); st = S[3]; q = (w - 24) / 3
    red = np.zeros_like(s.h)
    for i, t in enumerate(st): x = 12 + q * i + (q - 53) / 2; red = np.maximum(red, s.disc(x + 7.5, 46, 5.4)); bk = np.maximum(bk, s.text('sans', t, x + 15.5, 46, 8.4, 500, .8, 'l'))
    num = np.maximum.reduce([s.text('sans', str(i + 1), 12 + q * i + (q - 53) / 2 + 7.5, 46.4, 8.4, 700) for i in range(3)]); f = np.clip(1.03 - .30 * step(.1, .9, s.noise(5, 3) + .4 * s.noise(.9, 2)), 0, 1); s.over(bk * f, '#17191a', .95, .55); s.over(red * f, '#a02a20', .95, .5); s.over(num, '#e6e4da', .95); s.h -= np.maximum(bk, red) * .03
    sc = scuff(s, .26, 14); s.over(sc, '#8b8f8d', .8, .38); s.over(step(.1, 1.3, s.noise(34, 3) + .35) * .30, '#4b4436', 1, .7); s.over(step(3.2, 0, np.minimum(np.minimum(s.x, w - s.x), np.minimum(s.y, h - s.y))) * .35, '#1c1a16', 1, .7)
    for x in (9, w - 9): m = s.disc(x, 9 + 0 * x, 2.0); s.over(s.ring(x, 9, 2.4, .8, .3) * .6, '#1c1a16'); s.over(m, '#8d918f', 1, .4); s.h += m * .5
    s.a = s.rect(0, 0, w, h, 4); s.rgb *= s.cavity(.7, .4)[..., None]; return s
def phnum():
    """機身上那張小貼紙：這支電話的號碼，打字機打的"""
    w, h = 62, 24; s = Sheet(w, h, 5, '#e2dcc4', .55, 25); s.paper(.5, .8, .7); s.mul(s.text('sans', TXT()['phone'][4], 5, 7.4, 5.6, 500, .8, 'l'), '#2b2a28', .9); t = s.text('type', TXT()['phone'][5], w / 2, 16.2, 8.6, 400, .5, jig=.12); s.mul(t * np.clip(.86 + .3 * s.noise(1.6, 2), 0, 1), '#1c1b1c', .95); rim = s.dist(s.rect(0, 0, w, h, 1.2)) + .8 * s.noise(3, 3) - .1; s.over(step(1.2, 0, rim) * .5, '#6b5f49'); s.h += .10; s.a = s.edge(rim, .1); return s

# ---------- 包裹單：郵局的三聯單，手寫的名字，蓋了章 ----------
def handpen(s, t, x, y, size, col='#1a2340', fat=.32, jig=.8, rot=0, al='l', track=0, sx=1):
    """原子筆寫的字：壓出淺淺的溝，起筆和轉折的地方墨比較多。sx：這個字型左右兩半離得開，收窄一點、字和字之間拉開，才不會把「你」看成兩個字"""
    m = s.text('pen', t, x, y, size, 400, track, al, jig=jig, rot=rot, sx=sx); m = s.warp(m, size * .012, size * .8); d = s.dist(m); k = np.clip(.93 + .14 * s.noise(size * .35, 2) + .06 * s.noise(.6, 2), 0, 1); m = s.edge(d + fat, .12); s.mul(m * k, col, .97); s.h -= s.blur(m, .18) * .045; s.r = mix(s.r, .45, m * .6); return m
def stamp(s, m, col, k=.85, size=26, wet=.3, up=.35):
    """橡皮章：沾墨不均，一邊壓得重、一邊壓得輕，邊緣墨比較多"""
    d = s.dist(m); g = step(-.75, .35, s.noise(size, 2) + up) * np.clip(.80 + .5 * s.noise(1.3, 3) - .25 * step(.15, .9, d) * (1 - wet), 0, 1); s.mul(s.warp(m, .16, 1.6) * g, col, k)
def parcel():
    w, h = 220, 155; s = Sheet(w, h, 4.65, '#efece1', .62, 31); P = TXT()['parcel']; F = TXT()['form']; s.paper(.35, .8); g = '#2c5a4e'; bx = np.maximum.reduce([s.frame(8, 8, w - 8, h - 8, .9), s.rect(8, 27, w - 8, 27.7), s.rect(8, 87, w - 8, 87.7), s.rect(20, 27, 20.6, h - 8)]); G = [s.text('sans', F['head'], 13, 17.8, 8.8, 700, 2.2, 'l')]
    for y0, a in ((27, P[0]), (87, P[2])):
        G += [s.text('sans', a, 14.2, y0 + 30, 6.2, 500, 5.5, down=True)]; G += [s.line([(26, y0 + d), (w - 14, y0 + d)], .30) for d in (34, 46)]; G += [s.text('sans', F['lines'][0], 26, y0 + 41.4, 4.4, 400, .8, 'l'), s.text('sans', F['lines'][1], 26, y0 + 53, 4.4, 400, .8, 'l')]
    ink = np.maximum.reduce([bx] + G); s.mul(ink * np.clip(.95 + .10 * s.noise(3, 2), 0, 1), g, .92); s.mul(s.rect(8, 8, w - 8, 27) * .10, g)
    # 條碼、單號（熱感印的，褪了色）
    x = 138; r = np.random.RandomState(4); bars = np.zeros_like(s.h)
    while x < 204: b = r.choice([.45, .45, .9, 1.35]); bars = np.maximum(bars, s.rect(x, 11.5, x + b, 20.4)); x += b + r.choice([.45, .9, 1.35])
    s.mul(np.maximum(bars, s.text('sans', F['no'], 171, 23.7, 3.6, 500, 1.0)) * np.clip(.80 + .3 * s.noise(14, 2, (.4, 3)), 0, 1), '#26282b', .9)
    handpen(s, P[1], 40, 45, 26, fat=.44, track=5, rot=-1.2, sx=.78); handpen(s, P[3], 42, 105, 26, fat=.44, track=5, rot=-.6, sx=.78); [handpen(s, F['fill'][i], 47, y, 10.8, fat=.22, jig=.7, track=1.7, sx=.84) for i, y in enumerate((67.2, 127.2, 139.2))]
    # 郵戳
    cx, cy = 178, 52; pm = np.maximum.reduce([s.ring(cx, cy, 17.5, .8), s.ring(cx, cy, 11.6, .5)] + [s.text('sans', c, cx + 14.5 * np.sin(a), cy - 14.5 * np.cos(a), 4.6, 700, rot=np.degrees(a)) for c, a in zip(F['post'], (-.62, 0, .62))] + [s.text('sans', F['date'][0], cx, cy - 3.6, 5.2, 700, .4), s.text('sans', F['date'][1], cx, cy + 4, 5.2, 700, .4)] + [s.text('sans', '★', cx, cy + 14.3, 4, 700)] + [s.line([(cx - 56 + i * 2, cy - 11 + k * 5.6 + 1.5 * np.sin(i / 2.6)) for i in range(19)], .75) for k in range(5)]); stamp(s, s.warp(pm, .3, 40), '#23262c', .80, 22)
    # 紅章：小心輕放
    q = s.rs; x0, y0 = 170, 117; t = np.zeros_like(s.h); th = np.radians(-9); u, v = (s.x - x0) * np.cos(th) + (s.y - y0) * np.sin(th), -(s.x - x0) * np.sin(th) + (s.y - y0) * np.cos(th); bd = lambda a, b: s.edge(np.minimum(a - np.abs(u), b - np.abs(v))); t = np.clip(bd(33, 10.5) - bd(31.6, 9.1), 0, 1); t = np.maximum(t, s.text('kai', F['care'], x0, y0, 13.8, 400, 1.6, rot=-9)); t = np.maximum(t, s.edge(s.dist(t) + .34)); stamp(s, t, '#b02a20', .95, 60, up=.75)
    # 貼歪了的透明膠帶、氣泡、髒掉的邊
    c = s.fold(0, 118, 90, 170, .30, 5, .5); s.rgb = mix(s.rgb, hexc('#f4f1e8'), (c * .6)[..., None]); s.h += .05 * s.noise(14, 2) + .12 * step(.7, 1.1, s.noise(13, 2)); s.stain(.95, 60, .6); rim = np.minimum(np.minimum(s.x, w - s.x), np.minimum(s.y, h - s.y)); s.over(step(2.2, 0, rim + 1.4 * s.noise(5, 3)) * .34, '#4a3d2c'); s.over(step(.6, 1.5, s.noise(40, 4)) * .16, '#5a4a36'); s.a = s.edge(s.dist(s.rect(0, 0, w, h, 2.5)) + .3 * np.maximum(0, s.noise(4, 2)) * -1, .15); s.rgb *= s.cavity(1., .6)[..., None]; return s

# ---------- 紙 ----------
PH = os.environ.get('PHOTOS', 'photos') + '/'                                       # 從巷子裡拍的照片：him.png 撐傘的背影、cat.png 貓、rain.png 下雨的巷子（tools/photos.js）
def photo(name, crop, W, H):
    im = cv2.imread(PH + name + '.png')[..., ::-1].astype('f4') / 255; h, w = im.shape[:2]; a, b, c, d = crop; return cv2.resize(im[int(b * h):int(d * h), int(a * w):int(c * w)], (W, H), interpolation=cv2.INTER_AREA)
def place(s, im, x0, y0):
    """把照片放進一張跟紙一樣大的圖，回傳（圖，哪裡有）"""
    o = np.zeros((s.H, s.W, 3), 'f4'); m = np.zeros((s.H, s.W), 'f4'); X, Y = int(x0 * s.k), int(y0 * s.k); o[Y:Y + im.shape[0], X:X + im.shape[1]] = im; m[Y:Y + im.shape[0], X:X + im.shape[1]] = 1; return o, m
def toner(s, m, k=.94, tired=.4):
    """影印機的碳粉：有的地方沒有吃飽，旁邊噴了幾點"""
    f = np.clip(1.04 - tired * step(.15, 1.1, s.noise(26, 2, (2.5, .6)) * .7 + s.noise(.55, 2) * .55), 0, 1); s.mul(s.edge(s.dist(m) + .05 * s.noise(.6, 2), .10) * f, '#131314', k); s.r = mix(s.r, .52, m * .8)
def specks(s, n, r=(.1, .35), c='#1a1a1a', k=.7):
    for _ in range(n): s.mul(s.disc(s.rs.uniform(0, s.w), s.rs.uniform(0, s.h_), s.rs.uniform(*r)), c, k * s.rs.uniform(.4, 1))
def tape(s, x, y, w, h, rot, c='#c9b98c', k=.82):
    """紙膠帶：半透明，兩頭是撕的，一條一條的皺"""
    a = np.radians(rot); u, v = (s.x - x) * np.cos(a) + (s.y - y) * np.sin(a), -(s.x - x) * np.sin(a) + (s.y - y) * np.cos(a); m = s.edge(np.minimum(w / 2 - np.abs(u) + .5 * s.noise(1.6, 2), h / 2 - np.abs(v)), .12); s.over(m, hexc(c) * (1 + .10 * s.noise(3, 2, (.3, 3)))[..., None], k, .5); s.h += m * (.10 + .05 * s.noise(2.4, 2, (.4, 3))); return m
TAB = 70                                                                             # 尋人啟事下面撕下來的那一排，多高
def lost():
    """尋人啟事：影印的，折成四折放在口袋裡過，淋了幾天雨；照片是從背後拍的"""
    w, h = 353, 500; s = Sheet(w, h, 2.9, '#e9e4d6', .78, 51); L = TXT()['lost']; s.paper(.5, 1, 1.4); top = h - TAB
    t = s.text('kai', L[0], w / 2, 56, 69, 400, 5); toner(s, s.edge(s.dist(t) + 1.25), .96, .22)
    im = photo('him', (.20, .20, .74, .98), int(208 * s.k), int(163 * s.k)); g = (im @ [.22, .48, .30]); g = np.clip((g - np.percentile(g, 1)) / (np.percentile(g, 98.5) - np.percentile(g, 1)), 0, 1) ** .72; g = np.clip(g + .9 * (g - cv2.GaussianBlur(g, (0, 0), 9)), 0, 1); G, m = place(s, np.dstack([g] * 3), 72.5, 100); ink = m * step(-.42, .42, (1 - G[..., 0]) - .5 - .20 * s.noise(.7, 1)); s.mul(ink * np.clip(.94 + .10 * s.noise(18, 2, (3, .5)), 0, 1), '#17171a', .95); toner(s, s.frame(71.6, 99.1, 281.4, 263.9, 1.1), .9)
    for i, l in enumerate(L[1:]): toner(s, s.edge(s.dist(s.text('kai', l, w / 2, 291 + i * 35, 26, 400, 1.6)) + .28), .95, .3)
    # 有人用紅色麥克筆畫了重點
    u = s.line([(w / 2 - 16 + i * 6, 307.5 + .9 * np.sin(i * .9)) for i in range(18)], 2.6); mk = u * np.clip(.86 - .25 * step(.2, 1, s.noise(2, 2, (6, .3))), 0, 1); s.mul(mk, '#c0392b', .85)
    n = TXT()['tab']; tw = w / 6; d = np.zeros_like(s.h)
    for i in range(6): d = np.maximum(d, s.text('kai', n, tw * (i + .5), top + TAB / 2 + 1, 15, 400, 2, down=True))
    toner(s, s.edge(s.dist(d) + .14), .92, .3); dash = s.line([(4, top), (w - 4, top)], .5) * (np.sin(s.x * 1.1) > -.2); s.mul(dash, '#222222', .6); specks(s, 60)
    # 折痕、皺、水漬；折的地方碳粉掉了
    wh = np.maximum(s.fold(-5, top / 2, w + 5, top / 2 + 2, .8, 7, .8), s.fold(w / 2 - 2, -5, w / 2 + 1, h + 5, .7, 7, .8)); s.crumple(.62, 46, 75); s.wrinkle_wet(1.5); s.rgb = mix(s.rgb, hexc('#e6e0d0'), (np.clip(wh, 0, 1) * .75)[..., None]); wet = step(.75, 1.05, s.y / h + .10 * s.noise(50, 3)); s.rgb *= 1 - wet[..., None] * np.array([.18, .21, .28], 'f4'); s.r -= wet * .22; s.stain(.55, 90, .9)
    e = np.minimum(np.minimum(s.x, w - s.x), s.y); s.over(step(4, 0, e + 2 * s.noise(9, 3)) * .22, '#5a4a36'); s.a = s.edge(np.minimum(np.minimum(s.x, w - s.x), np.minimum(s.y, h - s.y)) - .5 + .35 * s.noise(3, 3), .15)
    for i in range(1, 6): s.a *= 1 - s.line([(tw * i, top + 1), (tw * i + s.rs.normal(0, .3), h + 2)], .7)
    tear = s.edge(s.y - (top + 5 + 2.4 * s.noise(11, 3) + .5 * s.noise(1.4, 2))) * s.rect(tw * 3, top - 5, tw * 4, h + 5); s.a *= 1 - tear; s.rgb = mix(s.rgb, hexc('#f2eee2'), (np.exp(-np.abs(s.y - (top + 3.6)) / 1.0) * s.rect(tw * 3, top, tw * 4, top + 12) * .7)[..., None]); s.rgb *= s.cavity(2.5, .8)[..., None]; return s
def marker(s, m, c, fat=0, k=.93):
    """麥克筆：一筆一筆的，重疊的地方比較深，邊緣也深"""
    d = s.dist(m) + fat; m = s.edge(d + .10 * s.noise(.8, 2), .16); st = s.along(m, .7, 14, 2.2); f = np.clip(.86 + .14 * st + .12 * np.exp(-(np.maximum(d, 0) / .7) ** 2) + .05 * s.noise(9, 2), 0, 1); s.mul(m * f, c, k); s.r = mix(s.r, .48, m * .7); return m
def flyer():
    """徵人：拆開的紙箱，用麥克筆寫的"""
    w, h = 300, 400; s = Sheet(w, h, 2.3, '#a98356', .86, 52); L = TXT()['flyer']; f = s.noise(1.6, 3, (1, 5)) * .5 + s.noise(.8, 2) * .5; flute = np.sin(s.x * 2 * np.pi / 7.2 + .4 * s.noise(60, 2)); s.rgb *= (1 + .07 * f + .05 * s.noise(60, 3) + .030 * flute)[..., None]; s.h += .055 * flute + .02 * f
    sp = step(.95, 1.35, s.noise(1.0, 2)); s.over(sp * .35, '#5e4426'); s.over(step(1.0, 1.4, s.noise(1.3, 2)) * .30, '#d2b081')
    c = s.fold(-5, 118, w + 5, 121, -.9, 5, .7); s.over(c * .6, '#7a5a36'); s.h -= .5 * np.exp(-((s.y - 119.5) / 1.6) ** 2)
    marker(s, s.text('marker', L[0], w / 2 - 2, 82, 104, 400, 8, jig=.55, rot=-1.5), '#a3231a', 2.0, .95); u = s.line([(38 + i * 9, 146 + 1.6 * np.sin(i * .7) - i * .22) for i in range(25)], 3.4); marker(s, u, '#a3231a', 0, .9)
    for i, l in enumerate(L[1:]): marker(s, s.text('marker', l, w / 2 + (-4, 5, -1)[i], 196 + i * 62, 43, 400, 3.5, jig=.6, rot=(-1, .4, -.6)[i]), '#17161a', .35, .95)
    s.crumple(.30, 20, 120); s.stain(.7, 100, 1.1, (.62, .55, .46)); wet = step(.80, 1.05, s.y / h + .10 * s.noise(60, 3)); s.rgb *= 1 - wet[..., None] * .34; s.r -= wet * .25; e = np.minimum(np.minimum(s.x, w - s.x), np.minimum(s.y, h - s.y)) + .9 * s.noise(6, 3) + .5 * s.noise(1.6, 2) - 1; s.over(step(2.4, 0, e) * .55, '#6a4d2d'); s.a = s.edge(e, .2)
    for x, y, r in ((34, 9, -8), (w - 36, 10, 6)): m = tape(s, x, y, 52, 24, r, '#a88f62', .72)
    s.a = np.maximum(s.a, 0); s.rgb *= s.cavity(1.5, .7)[..., None]; return s
def cats():
    """尋貓：自己印的，套在塑膠套裡怕淋雨；黑貓在暗的地方拍，只看得到兩顆眼睛"""
    w, h = 300, 400; s = Sheet(w, h, 2.3, '#ebe8de', .7, 53); C = TXT()['cat']; s.paper(.25, .8, 1.2); im = photo('cat', (.17, .17, .69, .69), int(216 * s.k), int(182 * s.k)); H, W = im.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype('f4'); xx /= W; yy /= H; l = im @ [.3, .55, .15]; dark = im * .30 * (1 - .84 * step(.30, .62, l))[..., None] * np.array([.72, .9, 1.2]); ey = np.zeros((H, W), 'f4'); sat = im[..., 1] - im[..., 2]
    for ex in (.418, .596): d = np.hypot((xx - ex) * 1.187, yy - .535); ey = np.maximum(ey, step(.066, .052, d))
    ph = mix(dark, im * 1.15, ey[..., None]); gl = cv2.GaussianBlur(ph * ey[..., None], (0, 0), W * .030); ph = np.clip(ph + gl * .30 + .018, 0, 1); ph = np.clip(ph + s.rs.normal(0, .018, ph.shape), 0, 1); P, m = place(s, ph, 42, 98); s.rgb = mix(s.rgb, s.rgb * (lin(P) * .93 + .035), m[..., None]); s.over(m * step(.86, 1, np.sin(s.y * 2.1 + .3 * s.noise(50, 1)) * .5 + .5) * .05, '#ffffff')           # 噴頭堵住留下的橫紋
    marker(s, s.text('marker', C[0], w / 2, 50, 68, 400, 10, jig=.5, rot=1), '#1b1a1d', 1.0, .95); marker(s, s.text('pen', C[1], w / 2 - 6, 312, 38, 400, 2, jig=.4, rot=-1), '#1b1a1d', .55, .95); marker(s, s.text('pen', C[2], w / 2, 357, 32, 400, 1.2, jig=.4, rot=-.5), '#a8322a', .48, .92)
    # 塑膠套：亮亮的，一道一道的皺，外面有水珠
    s.crumple(.22, 26, 110); s.h += .30 * s.noise(46, 2, (.5, 2)) + .10 * s.noise(14, 2, (.4, 2.4)); s.r[:] = .13 + .05 * s.noise(20, 2); e = np.minimum(np.minimum(s.x, w - s.x), np.minimum(s.y, h - s.y)); weld = s.edge(1.0 - np.abs(e - 4), .3); s.h -= weld * .25; s.rgb *= (1 - .18 * weld - .10 * step(4, 3, e))[..., None]; drops(s, 420, (.5, 2.6)); s.a = s.rect(0, 0, w, h, 3)
    for x in (w / 2 - 105, w / 2 + 105): tape(s, x, 7, 44, 22, s.rs.uniform(-9, 9), '#b9b7a6', .55)
    s.rgb *= s.cavity(2, .5)[..., None]; return s
def drops(s, n, r):
    """水珠：每一顆都鼓起來，底下亮一點"""
    for _ in range(n):
        q = r[0] + (r[1] - r[0]) * s.rs.uniform() ** 4; x, y = s.rs.uniform(0, s.w), s.rs.uniform(0, s.h_); R = int(np.ceil(q * 1.6 * s.k)) + 1; cx, cy = int(x * s.k), int(y * s.k); a, b, c, d = max(0, cx - R), max(0, cy - R), min(s.W, cx + R), min(s.H, cy + R)
        if c <= a or d <= b: continue
        X, Y = (s.x[b:d, a:c] - x) / q, (s.y[b:d, a:c] - y) / (q * s.rs.uniform(1, 1.35)); l = X * X + Y * Y; m = np.clip((1 - l) * q * s.k * .7, 0, 1); s.h[b:d, a:c] += np.sqrt(np.clip(1 - l, 0, 1)) * q * .42; s.r[b:d, a:c] = mix(s.r[b:d, a:c], .05, m); s.rgb[b:d, a:c] *= (1 + m * .20 * Y - .16 * np.exp(-((np.sqrt(l) - 1) / .22) ** 2))[..., None]
def news():
    """巷聞日報：頭版的上半面，新聞紙，油墨印不透"""
    w, h = 360, 240; s = Sheet(w, h, 2.13, '#cfc8b4', .88, 54); N = TXT()['news']; s.paper(.35, 1.2, 1); k = '#26251f'; body = N[4]; ink = np.zeros_like(s.h); add = lambda m, c=1: np.maximum(ink, m * c, out=ink); add(s.text('kai', N[0], 92, 29, 38, 400, 1.5)); ink[:] = s.edge(s.dist(ink) + .75); add(s.text('sans', N[2], 252, 19, 6.0, 500, .8)); add(s.text('sans', N[3], 252, 32, 6.0, 400, .8)); add(s.rect(10, 48.4, w - 10, 49.6)); add(s.rect(10, 50.8, w - 10, 51.2)); add(s.text('serif', N[1], w / 2, 77, 46, 900, 13)); add(s.rect(10, 104, w - 10, 104.5))
    X0, Y0, PW, PH_ = 196, 110, 154, 92; g = photo('rain', (.12, .24, .88, .85), int(PW * s.k), int(PH_ * s.k)) @ np.array([.3, .55, .15]); g = np.clip(g / np.percentile(g, 99.2), 0, 1) ** .50; G, m = place(s, np.dstack([g] * 3), X0, Y0); add(m * np.clip((1 - G[..., 0]) * 1.05 + .10 * s.noise(.6, 1) * (1 - G[..., 0]), 0, 1), .92)
    r = np.random.RandomState(2); n = 0; cols = [(12 + i * 5.6, 110, 170) for i in range(32)] + [(12 + i * 5.6, 177, 235) for i in range(32)] + [(X0 + i * 5.6, 207, 235) for i in range(27)]
    for x, a, b in cols:
        if r.uniform() < .06: continue
        l = int((b - a) / 4.5) - (r.randint(2, 9) if r.uniform() < .16 else 0); t = ''.join(body[(n + i) % len(body)] for i in range(max(1, l))); n += l; add(s.text('serif', t, x + 2.6, a + (l * 4.5) / 2, 4.2, 600, .3, down=True))
    add(s.rect(10, 173.3, 191, 173.7)); s.mul(ink * np.clip(.88 + .14 * s.noise(9, 3) + .10 * s.noise(.5, 1), 0, 1), k, .93); s.mul(s.blur(ink[:, ::-1], .6) * .10, '#3a372f')      # 背面透過來的字
    s.fold(w / 2, -5, w / 2 + 1, h + 5, -.5, 8, 0); s.crumple(.30, 26, 90); s.wrinkle_wet(1.2); wet = step(.1, 1.1, s.noise(80, 3) + .3 * (s.y / h)); s.rgb *= 1 - wet[..., None] * np.array([.16, .18, .24], 'f4'); s.r -= wet * .30; e = np.minimum(np.minimum(s.x, w - s.x), np.minimum(s.y, h - s.y)); s.over(step(5, 0, e + 3 * s.noise(9, 3)) * .28, '#6b5a40'); s.a = s.edge(e - .5 + .4 * s.noise(3, 3), .2); s.rgb *= s.cavity(2, .7)[..., None]; return s
def stool():
    """椅子上那張紙條：從本子上撕下來的，簽字筆寫的"""
    w, h = 105, 105; s = Sheet(w, h, 4.8, '#efe9d6', .8, 55); s.paper(.3, 1, .8)
    for i in range(9): s.mul(s.line([(0, 20.5 + i * 10), (w, 20.5 + i * 10)], .22), '#7fa3b8', .55)
    s.mul(s.line([(14, 0), (14, h)], .25), '#c98a80', .55); T = TXT()['stool']
    for i, l in enumerate(T): m = s.text('pen', l, w / 2 + (3, -2, 3)[i], 33 + i * 25.5, 24, 400, 3.2, jig=.45, rot=-1.5, sx=.80); m = s.edge(s.dist(s.warp(m, .2, 9)) + .42, .12); s.mul(m * np.clip(.95 + .10 * s.noise(3, 2), 0, 1), '#17181f', .95); s.h -= s.blur(m, .3) * .03
    c = s.fold(-5, 58, w + 5, 55, .5, 6, .5); s.rgb = mix(s.rgb, hexc('#f3efe2'), (c * .5)[..., None]); s.crumple(.22, 18, 34); e = s.y - 4 - 1.1 * s.noise(5, 3) - .5 * s.noise(1.2, 2); s.a = np.minimum(s.edge(e, .1), s.edge(np.minimum(np.minimum(s.x, w - s.x), h - s.y) - .3 + .2 * s.noise(3, 2), .1))
    for i in range(9): s.a *= 1 - s.disc(8 + i * 11.1, 5.2, 2.1, .1)
    for x, y, r in ((82, 86, 3.4), (22, 40, 2.2), (89, 21, 1.8)): d = np.hypot(s.x - x, s.y - y) + .5 * s.noise(3, 2); s.over(step(r + .8, r, d) * .16 + np.exp(-((d - r) / .35) ** 2) * .20, '#5c5748'); s.h += .10 * step(r + 1, r, d) * s.noise(1.6, 2)      # 滴到的雨
    s.rgb *= s.cavity(1, .6)[..., None]; return s
# ---------- 春聯：灑金的紅紙，毛筆寫的；貼了大半年，褪色、翹起來 ----------
def red(s, gold=1):
    s.rgb = hexc('#cf3b2b') * (1 + .10 * s.noise(60, 3) + .05 * s.noise(1.5, 3, (.6, 2)))[..., None]; g = np.zeros_like(s.h)
    for _ in range(int(s.w * s.h_ / 260 * gold)):
        x, y, r, a = s.rs.uniform(0, s.w), s.rs.uniform(0, s.h_), .5 + 2.6 * s.rs.uniform() ** 3, s.rs.uniform(0, 3.14); R = int(r * 2 * s.k) + 2; cx, cy = int(x * s.k), int(y * s.k); p, q, u, v = max(0, cx - R), max(0, cy - R), min(s.W, cx + R), min(s.H, cy + R)
        if u <= p or v <= q: continue
        X, Y = s.x[q:v, p:u] - x, s.y[q:v, p:u] - y; b = s.rs.uniform(.5, 1); d = r - np.maximum(np.abs(X * np.cos(a) + Y * np.sin(a)), np.abs(-X * np.sin(a) + Y * np.cos(a)) / b) ; g[q:v, p:u] = np.maximum(g[q:v, p:u], np.clip(d * s.k + .5, 0, 1) * s.rs.uniform(.5, 1))
    s.over(g, '#c9953e', .85, .36); s.h += g * .02
def brush(s, m, c='#0e0b0a', dry=.5):
    """毛筆：墨濃，乾了有一點亮；收筆的地方墨乾了，看得到紙"""
    m = s.warp(m, .5, 16); d = s.dist(m); w = max(2.5, float(np.percentile(d[d > 0], 90)) * .9); st = s.along(m, .8, 26, w); f = 1 - dry * step(.40, 1.15, .75 * st + .60 * s.noise(34, 2)) * step(0, 1.5, d); m = s.edge(d + .25 * s.noise(1.4, 3) + .2, .2) * f; s.mul(m, c, .97); s.r = mix(s.r, .30, m * .9); s.h += m * .015; return m
def aged(s, seed, along):
    """曬過、淋過：顏色往下流掉一點，邊邊翹起來破了幾角"""
    s.crumple(.55, 34, 70); s.h += .5 * s.noise(34, 2, (3, .45) if along else (.45, 3)); fade = step(-.2, 1.3, s.noise(120, 3) + .4 * (s.y / s.h_)); s.rgb = mix(s.rgb, s.rgb * .74 + hexc('#f0a890') * .30, (fade * .85)[..., None]); s.stain(.75, 80, 1.0, (.70, .62, .60)); e = np.minimum(np.minimum(s.x, s.w - s.x), np.minimum(s.y, s.h_ - s.y)); co = np.minimum(np.minimum(s.x, s.w - s.x), 999) + np.minimum(s.y, s.h_ - s.y); bite = 13 * np.maximum(0, s.noise(40, 2) - .55) * step(60, 0, co); ed = e - .8 - bite + .8 * s.noise(4, 3); s.rgb = mix(s.rgb, hexc('#d9a797'), (step(1.6, 0, ed) * .55)[..., None]); s.a = s.edge(ed, .25); s.rgb *= s.cavity(3, .9)[..., None]
def couplet(i):
    w, h = 140, 900; s = Sheet(w, h, 1.14, '#a51d16', .74, 60 + i); red(s); brush(s, s.edge(s.dist(s.text('boku', TXT()['couplet'][i], w / 2, h / 2, 116, 400, 7, down=True, jig=.12)) + 1.0), dry=.55); aged(s, 0, True); return s
def coupt():
    w, h = 720, 180; s = Sheet(w, h, 1.42, '#a51d16', .74, 63); red(s); brush(s, s.edge(s.dist(s.text('boku', TXT()['couplet'][2], w / 2, h / 2, 134, 400, 34, jig=.12)) + 1.2), dry=.5); aged(s, 0, False); return s
# ---------- 米行：老木頭匾額，字是刻的，貼過金 ----------
def rice():
    w, h = 1690, 470; s = Sheet(w, h, .606, '#1c3a30', .42, 64); gr = s.noise(26, 3, (14, .5)) * .6 + s.noise(7, 2, (18, .6)) * .4; s.rgb = hexc('#1b3a30') * (1 + .16 * gr + .14 * s.noise(300, 2))[..., None]; s.h += .8 * gr; s.r += .12 * gr; R = TXT()['rice']
    t = np.maximum(s.text('boku', R[0], w / 2 - 270, h / 2, 370, 400), s.text('boku', R[1], w / 2 + 270, h / 2, 370, 400)); sm = np.maximum.reduce([s.text('kai', R[2], w - 150, h / 2, 62, 400, 26, down=True), s.text('kai', R[3], 150, h / 2, 62, 400, 14, down=True)]); d = np.maximum(s.dist(t) + 5, s.dist(sm) + 2.6); fr = s.dist(s.frame(42, 42, w - 42, h - 42, 11, 10)); d2 = np.maximum(d, fr); cut = step(-2, 11, d2); s.h -= cut * 7.0 - 1.8 * step(12, 40, d); au = s.edge(d2 + 1.5 * s.noise(9, 2), 1.2); lost_ = step(.44, .78, .34 * s.noise(60, 3) + .42 * s.noise(9, 3) + .20 * gr); s.over(au, mix(hexc('#ecc46c'), hexc('#c08a38'), step(-.5, 1, s.noise(40, 3))[..., None]), 1, .30); s.over(au * lost_, mix(hexc('#5a2418'), hexc('#2a1a12'), step(-.4, .7, s.noise(14, 2))[..., None]), .92, .7)
    sp = step(.72, .98, s.noise(90, 3, (6, .25)) + .25 * gr); s.over(sp * .85, '#3a2a1e', 1, .8); s.h -= sp * 1.6; ck = np.zeros_like(s.h)
    for y in (128, 262, 371): ck = np.maximum(ck, s.line([(s.rs.uniform(-400, 300), y), (s.rs.uniform(900, 2000), y + s.rs.uniform(-5, 5))], 2.4) * step(-.5, .3, s.noise(120, 2)))
    s.over(ck, '#0c0f0c', .8); s.h -= ck * 4; s.over(step(-.1, 1.4, s.noise(160, 3) + .7 * (s.y / h)) * .34, '#4a4638', 1, .72); s.over(np.exp(-np.minimum(s.y, 9e9) / 26) * .5, '#060807'); s.rgb *= s.cavity(16, .9)[..., None]; return s
# ---------- 鐵捲門上的漆字：照著一格一格的波浪上下 ----------
def garage(y0=-.02, y1=.48):
    w, h = 980, 500; s = Sheet(w, h, .95, '#c4442f', .5, 65); t = TXT()['garage'].split('　'); m = np.maximum(s.text('marker', t[0], w / 2, 126, 218, 400, 70, jig=.3), s.text('marker', t[1], w / 2, 372, 218, 400, 12, jig=.3)); d = s.dist(s.warp(m, 1.6, 60)) + 5; run = s.pull(s.edge(d) * step(.55, .8, s.noise(16, 1, (1, 40))), 46, 2.4) * step(.55, .8, s.noise(9, 1, (1, 60))); q = ((y1 * 1000 - s.y) / 78) % 1 - .5; s.h = .55 * 78 / (2 * np.pi) * np.cos(q * 2 * np.pi); ao = .55 + .45 * step(.02, .16, .5 - np.abs(q)); s.rgb = hexc('#c9432e') * (1 + .10 * s.noise(30, 3) + .12 * s.noise(2.2, 2, (6, .5)))[..., None] * ao[..., None]
    wear = step(.42, .90, .30 * s.noise(50, 3) + .36 * s.noise(5, 3) + .24 * np.cos(q * 2 * np.pi)); s.a = np.clip(np.maximum(s.edge(d + 1.2 * s.noise(5, 2), .6), s.edge(run - .5, .1) * .8), 0, 1) * (1 - .80 * wear) * .96; return s
# ---------- 電表、磅秤 ----------
def meter():
    """電表的銘牌：白色琺瑯，字輪在窗子裡，轉盤露出一條邊"""
    w, h = 212, 250; s = Sheet(w, h, 2.42, '#d6d7cc', .34, 66); s.rgb *= (1 + .035 * s.noise(60, 3))[..., None]; M = TXT()['meter']; k = '#1c1f20'; W = [(27 + i * 33, 45, 27 + i * 33 + 26, 84) for i in range(5)]
    for i, (a, b, c, d) in enumerate(W):
        bx = s.rect(a, b, c, d, 1.5); v = (s.y - (b + d) / 2) / ((d - b) / 2); col = hexc('#8f2a1e' if i == 4 else '#17191a') * (.35 + .95 * np.clip(1 - v * v, 0, 1) ** .7)[..., None]; s.over(s.rect(a - 1.6, b - 1.6, c + 1.6, d + 1.6, 2), '#8c8f8a'); s.over(bx, col, 1, .4); off = (0, 0, 0, 1.2, -6)[i]; g = s.text('plate', M[1][i], (a + c) / 2, (b + d) / 2 + off, 31, 400) * bx; s.over(g, '#e8e8df', .95 ); s.h -= bx * 1.2
        if i == 4: s.over(s.text('plate', '8', (a + c) / 2, (b + d) / 2 + off + 33, 31, 400) * bx, '#e8e8df', .8)
    t = [s.text('plate', M[0], w / 2, 22, 21, 400, 4), s.text('plate', M[2], 199, 66, 15, 400)]; sl = s.rect(26, 112, 186, 127, 1.5); s.h -= sl * 1.4; dk = .30 + .75 * np.clip(1 - ((s.y - 119.5) / 8.5) ** 2, 0, 1); s.over(sl, hexc('#9da2a0')[None, None] * dk[..., None], 1, .22); s.over(sl * (np.abs((s.x / 2.6) % 1 - .5) < .16) * (s.y > 121), '#2a2d2d', .7); s.over(s.rect(98, 112, 110, 127), '#a2281c', .92); t += [s.text('sans', '◀', 191, 119.8, 7, 500)]
    t += [s.frame(24, 143, w - 24, 226, .7, 2)] + [s.line([(24, 143 + 16.6 * i), (w - 24, 143 + 16.6 * i)], .4) for i in range(1, 5)] + [s.line([(74, 143), (74, 226)], .4)]
    for i, (a, b) in enumerate(M[3]): t += [s.text('sans', a, 29, 151.6 + i * 16.6, 7.4, 500, .8, 'l'), s.text('sans', b, 80, 151.6 + i * 16.6, 7.8, 500, .5, 'l')]
    m = np.maximum.reduce(t); s.over(m * np.clip(1.02 - .18 * step(.2, 1, s.noise(4, 3)), 0, 1), k, .92); q = np.maximum.reduce([s.ring(180, 24, 11, .9), s.text('kai', M[4][0], 175.6, 24, 7.6, 400), s.text('kai', M[4][1], 184.4, 24, 7.6, 400)]); s.over(q * np.clip(.8 + .4 * s.noise(3, 2), 0, 1), '#a3342a', .8)
    s.over(step(.0, 1.4, s.noise(70, 3) + .5 * (s.y / h) ** 2) * .30, '#6d6244', 1, .55); e = np.minimum(np.minimum(s.x, w - s.x), np.minimum(s.y, h - s.y)); s.over(step(.55, 1.2, np.exp(-np.maximum(e, 0) / 5) + .42 * s.noise(7, 3) + .28 * s.noise(1.4, 2)) * .9, mix(hexc('#3b1f10'), hexc('#7d4520'), step(-.6, .8, s.noise(1.5, 2))[..., None]), 1, .85); s.rgb *= s.cavity(2.2, .8)[..., None]; return s
def dial():
    """磅秤的刻度：半徑 108 公釐"""
    w = h = 220; s = Sheet(w, h, 2.33, '#e2dcc6', .28, 67); D = TXT()['dial']; c = w / 2; s.rgb *= (1 + .03 * s.noise(50, 3))[..., None]; x, y = s.x - c, s.y - c; r = np.hypot(x, y); a = np.degrees(np.arctan2(x, -y)) % 360; ph = lambda n: np.abs(((a / 360 * n + .5) % 1) - .5) * (2 * np.pi * r / n); m = np.maximum.reduce([s.edge(.95 - ph(8)) * s.edge(np.minimum(r - 78, 101 - r)), s.edge(.55 - ph(16)) * s.edge(np.minimum(r - 85, 101 - r)), s.edge(.42 - ph(80)) * s.edge(np.minimum(r - 90, 101 - r)), s.edge(.24 - ph(400)) * s.edge(np.minimum(r - 95.5, 101 - r)), s.ring(c, c, 101, .6), s.ring(c, c, 94.6, .25)])
    for i in range(8): t = np.radians(i * 45); m = np.maximum(m, s.text('plate', str(i), c + 66 * np.sin(t), c - 66 * np.cos(t), 21, 400))
    m = np.maximum.reduce([m, s.text('plate', D[1], c, c - 34, 11.5, 400, 3), s.text('sans', D[2], c, c + 45.5, 5.6, 500, .5)]); s.over(m * np.clip(1.02 - .22 * step(.2, 1, s.noise(5, 3)), 0, 1), '#1f1c19', .94); s.over(s.text('plate', D[0], c, c + 28, 23, 400, 4), '#a3271c', .94); s.over(step(.1, 1.4, s.noise(46, 3) + .8 * (r / 108) ** 6) * .34, '#7b6238', 1, .5); s.over(step(.62, 1.15, .40 * s.noise(9, 3) + .22 * s.noise(1.6, 2) + np.minimum(1, r / 108) ** 14) * .85, mix(hexc('#3b1f10'), hexc('#7d4520'), step(-.6, .8, s.noise(1.5, 2))[..., None]), 1, .85); s.r += .04 * s.noise(8, 2); s.a = s.disc(c, c, 108, .3); return s
def sack():
    """米袋上的印：著色器只看紅的有多紅，拿來當墨（所以底是中性的）"""
    w, h = 300, 300; s = Sheet(w, h, 512 / 300, '#b9b9b9', .8, 68); K = TXT()['sack']; m = np.maximum.reduce([s.edge(s.dist(s.text('boku', K[0], 150, 138, 136, 400)) + 4.2), s.ring(150, 138, 97, 8), s.ring(150, 138, 87, 2.2), s.text('kai', K[1], 150, 262, 34, 400, 5)]); f = np.clip(1.02 + .22 * s.noise(34, 2) - .30 * step(.35, 1, s.noise(5, 3)), 0, 1); s.rgb = mix(hexc('#b9b9b9'), hexc('#8f2a1c'), (s.edge(s.dist(m) + .8 + .9 * s.noise(3.4, 2), .6) * f)[..., None]); return s

# ---------- 書店的燈箱、布告欄、翻開的手冊 ----------
def sign():
    """燈箱：米白的壓克力，裡面兩支燈管，字是割好的貼膠；邊角有灰，有飛進去的小蟲"""
    w, h = 1640, 340; s = Sheet(w, h, .624, '#ffffff', .3, 70); S = TXT()['sign']; tb = np.exp(-((s.y - 105) / 78) ** 2) + np.exp(-((s.y - 238) / 78) ** 2); end = step(-10, 150, np.minimum(s.x, w - s.x)); g = (.50 + .42 * tb) * (.52 + .48 * end) * (1 + .03 * s.noise(200, 2)); s.rgb = mix(hexc('#e0a861'), hexc('#fff0d2'), np.clip(g, 0, 1)[..., None]) * (.55 + .55 * g)[..., None]
    t = np.maximum.reduce([s.text('serif', c, w / 2 + (i - 1.5) * 262, 138, 188, 700) for i, c in enumerate(S[0])] + [s.text('serif', S[1], w / 2, 270, 42, 600, 27)]); d = s.dist(t) + .22 * s.noise(9, 2); m = s.edge(d, .7); s.over(s.blur(m, 5) * .22, '#5a2a18'); s.over(m, hexc('#5b1f19') * (.8 + .5 * g)[..., None], .965); s.over(m * step(2.6, 0, d) * .4, '#a8583a')      # 光從字的邊邊漏出來
    s.rgb *= (1 - .30 * step(.1, 1.5, s.noise(210, 3) + 1.5 * (s.y / h) ** 4))[..., None]
    for _ in range(26): x, y = s.rs.uniform(20, w - 20), h - abs(s.rs.normal(0, 15)) - 4; s.over(s.disc(x, y, s.rs.uniform(1.1, 2.6), 1.2), '#1c120b', .8)
    seam = np.exp(-np.abs(s.x - w * .5) / 1.4); s.rgb *= (1 - .22 * seam)[..., None]; e = np.minimum(np.minimum(s.x, w - s.x), np.minimum(s.y, h - s.y)); s.rgb *= (.30 + .70 * step(0, 13, e))[..., None]; return s
def pinhole(s, x, y): s.over(s.disc(x, y, 1.0, .3), '#3a3028', .8); s.h += s.ring(x, y, 1.8, 1.4, .5) * .12
def about():
    """布告欄上菲菲寫的那一張：厚的棉紙，毛筆寫標題，鋼筆寫字"""
    w, h = 385, 590; s = Sheet(w, h, 1.8, '#f0e8d6', .84, 71); A = TXT()['about']; s.paper(.38, 1.5, 1.6); s.over(step(1.0, 1.35, s.noise(1.6, 2, (3, .6))) * .20, '#b9a27c')
    m = s.edge(s.dist(s.text('boku', A[0], w / 2, 88, 62, 400, 5, jig=.15)) + .6); st = s.along(m, .6, 16, 5); s.mul(m * np.clip(1.02 - .5 * step(.5, 1.2, .8 * st + .4 * s.noise(20, 2)), 0, 1), '#8c2a1e', .95)
    for i, l in enumerate(A[1:5]): m = s.text('iansui', l, w / 2 - 128 + (0, 3, -2, 1)[i], 192 + i * 61, 36, 400, 1.6, 'l', jig=.32); m = s.edge(s.dist(s.warp(m, .25, 14)) + .10, .14); s.mul(m * np.clip(.95 + .12 * s.noise(4, 2), 0, 1), '#241c19', .95); s.h -= s.blur(m, .3) * .03
    m = s.line([(w / 2 - 128 + i * 9.2, 452 + .8 * np.sin(i * .6) - i * .05) for i in range(29)], .9); s.mul(m * np.clip(.8 + .4 * s.noise(12, 2), 0, 1), '#241c19', .85); m = s.text('pen', A[5], w - 112, 508, 54, 400, 1, jig=.4, rot=-5); s.mul(s.edge(s.dist(s.warp(m, .3, 14)) + .34, .14), '#241c19', .95)
    c = s.fold(-5, h * .5, w + 5, h * .5 + 2, .7, 9, .35); s.rgb = mix(s.rgb, hexc('#f6f0e2'), (c * .5)[..., None]); s.crumple(.30, 24, 130); s.stain(1.0, 120, .7); e = np.minimum(np.minimum(s.x, w - s.x), np.minimum(s.y, h - s.y)); de = e - 1.8 + 1.3 * s.noise(9, 3) + .4 * s.noise(1.8, 2); s.rgb = mix(s.rgb, hexc('#f7f1e4'), (step(2.4, 0, de) * .5)[..., None]); s.a = s.edge(de, .3); pinhole(s, w / 2, 17); s.rgb *= s.cavity(3, .7)[..., None]; return s
def door(i):
    """三張路標：三種紙，同一個人寫的"""
    w, h = 215, 166; s = Sheet(w, h, 1.9, ['#dfe5e2', '#ecd9a6', '#e7cbbd'][i], .82, 72 + i); A = TXT()['doors'][i]; s.paper(.32, 1.2, 1.2)
    if i == 0: [s.mul(s.line([(0, 34 + k * 13), (w, 34 + k * 13)], .3), '#8fa9b4', .5) for k in range(10)]
    m = s.text('iansui', A[0], w / 2, 72, 48 if len(A[0]) < 4 else 42, 400, 2.5, jig=.4, rot=(-1.2, .8, -.5)[i]); s.mul(s.edge(s.dist(s.warp(m, .3, 14)) + .24, .16), '#1f1a1a', .95); x = w / 2 + (13, 0, -13)[i]; m = s.text('iansui', A[1], x, 122, 28, 400, 1.5, jig=.4)
    if i != 1: d = -1 if i == 0 else 1; q = x + d * 58; m = np.maximum(m, s.line([(q - d * 22, 122.6), (q, 122), (q - d * 9, 116.4)], 1.7)); m = np.maximum(m, s.line([(q, 122), (q - d * 8.4, 128)], 1.7))
    s.mul(s.edge(s.dist(s.warp(m, .3, 10)) + .16, .16), '#9a3226', .92); s.crumple(.26, 16, 70); e = np.minimum(np.minimum(s.x, w - s.x), np.minimum(s.y, h - s.y)); s.a = s.edge(e - .5 + .3 * s.noise(3, 3), .2)
    if i == 1: s.a = np.minimum(s.a, s.edge(h - s.y - 3 - 2.0 * s.noise(9, 3) - .6 * s.noise(1.6, 2), .2))
    pinhole(s, w / 2, 14); s.rgb *= s.cavity(2, .7)[..., None]; return s
def book():
    """櫥窗裡翻開的手冊：左邊書名，右邊六樣材料"""
    w, h = 680, 460; s = Sheet(w, h, 1.505, '#efe4cb', .8, 75); B = TXT()['book']; s.paper(.30, 1.2, 1.8); k = '#4a2a22'; m = np.maximum.reduce([s.text('serif', B[0], 170, 128, 47, 700, 9), s.text('serif', B[1], 170, 186, 29, 500, 7)]); s.mul(m * np.clip(1.02 - .15 * step(.1, 1, s.noise(3, 2)), 0, 1), k, .94); s.h -= m * .05
    a = np.degrees(np.arctan2(s.y - 306, s.x - 170)); r = np.hypot(s.x - 170, s.y - 306) + 1.0 * s.noise(30, 2); sw = step(-35, 270, (a + 35) % 360); w_ = 2.4 + 4.2 * np.maximum(0, np.sin(np.pi * np.clip(((a + 35) % 360) / 322, 0, 1))) ** .7; g = s.edge(np.nan_to_num(w_) - np.abs(r - 58), .3) * (((a + 35) % 360) < 322); st = s.noise(1.0, 2, (4, 4)); s.mul(g * np.clip(1.05 - .8 * step(.45, 1.1, .5 * s.noise(1.1, 2) + sw * .9), 0, 1), '#96382b', .92); s.mul(s.text('sans', B[2], 170, 408, 12, 400, 2), k, .8)
    A_, B_ = (cv2.imread(PH + f'food_{q}.png')[..., ::-1].astype('f4') / 255 for q in ('on', 'off')); FD = [(6, '#d5b3a3'), (12, '#d9c39a'), (10, '#cfa9a0'), (11, '#c3cbae'), (20, '#c0c6cc'), (19, '#dcc58c')]
    for i, (n, tint) in enumerate(FD):
        x0, y0 = 392 + (i % 3) * 82, 52 + (i // 3) * 158; bd = s.frame(x0, y0, x0 + 70, y0 + 132, 1.1, 3); pl = s.rect(x0 + 5, y0 + 5, x0 + 65, y0 + 108, 2); s.mul(pl * np.clip(.92 + .12 * s.noise(6, 2), 0, 1), tint, .9); s.mul(bd, k, .85); s.mul(s.text('serif', str(n), x0 + 35, y0 + 120, 11.5, 600, .5), k, .9)
        H, W2 = A_.shape[:2]; cx, cy = [(.17, .27), (.50, .27), (.83, .27), (.17, .755), (.50, .755), (.83, .755)][i]; q = (slice(int(max(0, cy - .23) * H), int((cy + .23) * H)), slice(int(max(0, cx - .15) * W2), int((cx + .15) * W2))); c, df = A_[q], np.abs(A_[q] - B_[q]).max(2); m = cv2.morphologyEx((cv2.GaussianBlur(df, (0, 0), 1.5) > .06).astype('u1'), cv2.MORPH_CLOSE, np.ones((13, 13), 'u1')); nb, lb, st, _ = cv2.connectedComponentsWithStats(m); m = (lb == 1 + np.argmax(st[1:, 4])).astype('u1') if nb > 1 else m
        yy, xx = np.nonzero(m); sl = (slice(yy.min(), yy.max() + 1), slice(xx.min(), xx.max() + 1)); al = cv2.GaussianBlur(m[sl].astype('f4'), (0, 0), 1.2); c = c[sl]; c = np.clip(c / np.percentile(c[al > .5], 98), 0, 1) ** .85; f = min(55 * s.k / c.shape[1], 84 * s.k / c.shape[0]); c, al = (cv2.resize(v, None, fx=f, fy=f, interpolation=cv2.INTER_AREA) for v in (c, al)); X, Y = int((x0 + 35) * s.k - c.shape[1] / 2), int((y0 + 57) * s.k - c.shape[0] / 2); sl = (slice(Y, Y + c.shape[0]), slice(X, X + c.shape[1])); al = al[..., None] * .95; c = np.round(c * 5) / 5 * .45 + c * .55
        s.rgb[sl] = s.rgb[sl] * (1 - al) + lin(np.clip(c, 0, 1)) * hexc('#fff2da') * al                    # 套色印的插圖
    for i in range(3): L = (236, 236, 150)[i]; s.mul(s.line([(392, 382 + i * 17), (392 + L, 382 + i * 17)], .5), k, .45)
    gu = np.abs(s.x - w / 2); s.rgb *= (1 - .55 * np.exp(-gu / 13) - .10 * np.exp(-gu / 60))[..., None]; return s
def slip(i):
    """22 號門板上的紙條：從簿子撕下來，簽字筆寫的，玻璃上的水氣沾濕了一角"""
    w, h = 280, 172; s = Sheet(w, h, 2.28, '#efe6d0', .8, 76 + i); s.paper(.42, 1.2, 1.1); L = TXT()['slips'][i].split('\n')
    for k in range(9): s.mul(s.line([(0, 22 + k * 17.5), (w, 22 + k * 17.5)], .3), '#9db4b4', .45)
    for k, l in enumerate(L): m = s.text('pen', l, w / 2 + (-14, 14)[k], 62 + k * 53, 45, 400, 7 if '你' in l else 2, jig=.45, rot=(-2, -1)[k], sx=.82 if '你' in l else 1); s.mul(s.edge(s.dist(s.warp(m, .3, 14)) + .55, .14) * np.clip(.96 + .1 * s.noise(4, 2), 0, 1), '#1d1b22', .95)
    c = s.fold(w / 2 + 4, -5, w / 2 - 2, h + 5, .6, 7, .5); s.rgb = mix(s.rgb, hexc('#f6efdf'), (c * .6)[..., None]); s.crumple(.4, 20, 70); wet = step(.35, .75, (s.x / w) * .5 + (s.y / h) * .62 - .35 + .16 * s.noise(50, 3)); s.rgb *= 1 - wet[..., None] * np.array([.12, .15, .20], 'f4'); e = np.minimum(np.minimum(s.x, w - s.x), h - s.y); s.a = np.minimum(s.edge(e - .8 + .5 * s.noise(4, 3), .2), s.edge(s.y - 4.5 - 1.6 * s.noise(7, 3) - .7 * s.noise(1.6, 2), .2))
    for x, r in ((w / 2, 3),): tape(s, x, 9, 66, 21, r, '#cdbd92', .78)
    n = s.normal(); s.rgb *= np.clip(n @ (np.array([-.35, -.5, .79])), .3, 1.1)[..., None] / .79 * s.cavity(2, .8)[..., None]; return s          # 這張另外貼，明暗直接印進去
def flatplate(): s = front(); n = s.normal(.8); s.rgb = s.rgb * (np.clip(n @ np.array([-.30, -.62, .72]), .25, 1.35)[..., None] / .72); return s       # 第二夜的門牌：一張圖，凹凸的明暗印進去

# ---------- 心情販賣機的櫥窗：招牌、罐子、價格條，一張發亮的圖。罐子的正面在圖上只有直的一半寬，這裡先用公釐畫好再壓進去 ----------
COLD = [('#7d6a8c', '#574566'), ('#3e5a78', '#263c55'), ('#6f8f54', '#4a6636'), ('#c06a4a', '#8f4229'), ('#b99a4a', '#86692a')]; WARM = [('#efe0c2', '#c9ad7c'), ('#d6604a', '#a33d2b'), ('#f0b3ac', '#cf7f78'), ('#f2b854', '#c98a2e'), ('#a5d0d4', '#639aa3')]
def canwrap(t, col, deep, h):
    s = Sheet(176.7, h, 2.6, col, .4, 80 + len(t)); c = 88.35; s.rgb *= (1.06 - .22 * s.y / h)[..., None]; s.over(s.rect(-1, -1, 178, 14) + s.rect(-1, h - 20, 178, h + 1), deep); s.over(s.rect(-1, 17, 178, 18.6) + s.rect(-1, h - 25, 178, h - 23.4), '#faf4e8', .9); y0, y1 = 28, h - 34; s.over(s.rect(c - 30, y0, c + 30, y1, 30), '#f5ecd9'); s.over(s.frame(c - 26.5, y0 + 3.5, c + 26.5, y1 - 3.5, 1.6, 26.5), deep); s.over(s.frame(c - 23.6, y0 + 6.4, c + 23.6, y1 - 6.4, .5, 23.6), deep, .8)
    n = len(t); st = min(40, (y1 - y0 - 34) / n); f = min(39, st * .97); m = np.maximum.reduce([s.text('serif', q, c, (y0 + y1) / 2 + (i - (n - 1) / 2) * st, f, 700) for i, q in enumerate(t)]); s.over(m, '#241a16'); return s
def vendface():
    """回傳一張 2048×1536 的圖（srgb），對應櫥窗的 900×1100 格"""
    V = TXT(); X, Y = 2048 / 900, 1536 / 1100; o = np.ones((1536, 2048, 3), 'f4') * hexc('#eef3f2'); at = lambda im, x0, y0, x1, y1: o.__setitem__((slice(int(round(y0 * Y)), int(round(y1 * Y))), slice(int(round(x0 * X)), int(round(x1 * X)))), cv2.resize(im, (int(round(x1 * X)) - int(round(x0 * X)), int(round(y1 * Y)) - int(round(y0 * Y))), interpolation=cv2.INTER_AREA))
    # 招牌：860×117 公釐，紅色燈片，字後面透光
    s = Sheet(860, 117, 3.2, '#96281f', .3, 90); g = .72 + .40 * np.exp(-((s.y - 50) / 34) ** 2) - .14 * step(330, 440, np.abs(s.x - 430)); s.rgb *= (g * (1 + .03 * s.noise(90, 2)))[..., None]; t = s.text('round', V['vend'][0], 430, 52, 64, 700, 12); s.over(s.blur(t, 3) * .30, '#ff8a5a'); s.over(t, '#fff4e2'); s.over(s.frame(14, 9, 846, 96, 1.6, 6), '#f3dcc0', .75); s.over(s.rect(-1, 103, 861, 118), '#6d1b15'); s.rgb *= (1 - .20 * step(.3, 1.4, s.noise(110, 3)))[..., None]; at(s.rgb, 0, 0, 900, 150)
    for row, (y0, y1, L, C, hh) in enumerate(((210, 480, V['feel'], COLD, 230.), (628, 878, V['warm'], WARM, 208.))):
        for i, t in enumerate(L): cx = 110 + i * 170; at(canwrap(t, *C[i], hh).rgb, cx - 58, y0, cx + 58, y1)
    for row, y in enumerate((506, 904)):
        s = Sheet(860, 59, 3.2, '#c9d0d0', .4, 91 + row); s.rgb *= (1.10 - .25 * s.y / 59)[..., None]; q = 860 / 900
        for i in range(5):
            cx = (110 + i * 170) * q; s.over(s.rect(cx - 39, 6, cx + 37, 53, 2.5), '#8b9394', .8); s.over(s.rect(cx - 38, 5, cx + 36, 51, 2), '#fbfaf5'); s.over(s.text('round', V['vend'][1], cx - 1, 20, 23, 700, 1.5), '#9c2b20'); s.over(s.rect(cx - 38, 34, cx + 36, 51, 2), ['#2f6596', '#d2572a'][row]); s.over(s.text('round', V['vend'][3 + row], cx - 1, 42.6, 12.6, 600, 2.5), '#ffffff')
        s.rgb *= (1 - .10 * step(.4, 1.4, s.noise(60, 3)))[..., None]; at(s.rgb, 0, y, 900, y + 76)
    s = Sheet(860, 90, 3.2, '#e6ebea', .4, 93); t = s.text('round', V['vend'][2], 430, 42, 31, 500, 3.5); s.over(t, '#3d484b', .95); s.rgb *= (1 - .10 * step(.4, 1.4, s.noise(90, 3)))[..., None]; at(s.rgb, 0, 985, 900, 1100)
    for e in (0, 850):
        for c, y in (('#eef3f2', 168), ('#b7bdbe', 188), ('#c23b2a', 586), ('#6f7678', 606)): at(np.ones((9, 9, 3), 'f4') * hexc(c), e, y, e + 50, y + 18)          # 幾格純色：白板、鐵、按鈕（左右對稱，字反過來的時候才對得上）
    return np.clip(srgb(np.clip(o, 0, 1)), 0, 1)

# ---------- 小東西：軟軟的影子、紙膠帶 ----------
def soft(): s = Sheet(64, 64, 1, '#000000', 1, 99); e = lambda q: step(0, 1, np.clip(np.minimum(q, 64 - q) / 30, 0, 1)); s.a = e(s.x) * e(s.y) * .62; return s
def strip(): s = Sheet(74, 32, 4, '#c9b98c', .5, 98); s.a[:] = 0; k = tape(s, 37, 16, 68, 24, 0, '#c9b98c', 1); s.a = k * .86; return s

ALL = dict(front=front, rear=rear, plate21=plate21, phname=phname, hood=hood, lcd=lcd, phline=phline, phnum=phnum, parcel=parcel, lost=lost, flyer=flyer, cats=cats, news=news, stool=stool, coupR=functools.partial(couplet, 0), coupL=functools.partial(couplet, 1), coupT=coupt, rice=rice, garage=garage, meter=meter, dial=dial, sack=sack, sign=sign, about=about, soft=soft, strip=strip, **{f'door{i}': functools.partial(door, i) for i in range(3)}, **{f'key{i}': functools.partial(key, i) for i in range(12)}, book=book, flatplate=flatplate, **{f'slip{i}': functools.partial(slip, i) for i in range(3)})
# 拼版：四張圖，[寬, 高, 凹凸圖縮幾倍, {名字: 縮多少}]。同一張圖裡的東西一起出現：0 門牌，1 我們這一側，2、3 對面和空巷。sack 要在固定的地方（米袋的模型就是照那一格貼的）
SHEETS = [(1040, 1232, 1, ['front', 'rear', 'soft']), (1536, 1280, 2, ['about', 'sign', 'door0', 'door1', 'door2']), (2048, 2048, 2, ['lost', 'parcel', 'phname', 'phline', 'hood', 'phnum', 'lcd', 'stool', 'news'] + [f'key{i}' for i in range(12)]), (2048, 2048, 2, ['sack', 'flyer', 'cats', 'rice', 'garage', 'plate21', 'meter', 'dial', 'coupL', 'coupR', 'coupT', 'strip'])]
SCALE = dict(hood=.8, news=.92, cats=.92, flyer=.92, parcel=.95, plate21=.9, meter=.95); PIN = dict(sack=(1536, 1024)); PAD = 6
def pack(W0, H0, items):
    """最簡單的拼法：把還空著的長方形記下來，大的先放，放在剩下的邊最少的地方"""
    free = [(0, 0, W0, H0)]; out = {}
    def put(x, y, w, h):
        nonlocal free; o = []
        for a, b, c, d in free:
            if x >= a + c or x + w <= a or y >= b + d or y + h <= b: o.append((a, b, c, d)); continue
            if x > a: o.append((a, b, x - a, d))
            if x + w < a + c: o.append((x + w, b, a + c - x - w, d))
            if y > b: o.append((a, b, c, y - b))
            if y + h < b + d: o.append((a, y + h, c, b + d - y - h))
        free = [r for i, r in enumerate(o) if not any(j != i and r[0] >= q[0] and r[1] >= q[1] and r[0] + r[2] <= q[0] + q[2] and r[1] + r[3] <= q[1] + q[3] and (q != r or j < i) for j, q in enumerate(o))]
    for n, w, h in items:
        if n in PIN: out[n] = PIN[n]; put(*PIN[n], w, h)
    for n, w, h in sorted([q for q in items if q[0] not in PIN], key=lambda q: -max(q[1], q[2]) * 4096 - q[1] * q[2]):
        w2, h2 = min(W0, w + PAD), min(H0, h + PAD); c = [(min(r[2] - w2, r[3] - h2), r[1], r[0]) for r in free if r[2] >= w2 and r[3] >= h2]
        if not c: return None
        _, y, x = min(c); out[n] = (x, y); put(x, y, w2, h2)
    return out
def bake(out, only):
    from PIL import Image; os.makedirs(out, exist_ok=True); D = {}
    for i, (W0, H0, half, names) in enumerate(SHEETS):
        if only and str(i) not in only: continue
        raw = {n: [q.astype('f4') for q in ALL[n]().maps()] for n in names}; at, k = None, 1.                 # 放不下就全部一起縮一點點
        while at is None:
            M = {n: [q if n in PIN or k * SCALE.get(n, 1) == 1 else cv2.resize(q, None, fx=k * SCALE.get(n, 1), fy=k * SCALE.get(n, 1), interpolation=cv2.INTER_AREA) for q in v] for n, v in raw.items()}; at = pack(W0, H0, [(n, q[0].shape[1], q[0].shape[0]) for n, q in M.items()]); k -= .02
        A = np.zeros((H0, W0, 4), 'f4'); N = np.zeros((H0, W0, 3), 'f4'); N[:] = (.5, .5, .8); used = 0
        for n, (x, y) in at.items():
            a, nr = M[n]; h, w = a.shape[:2]; e = PAD // 2 if n not in PIN else 0; x0, y0 = min(x + e, W0 - w), min(y + e, H0 - h)      # 四周多鋪一點顏色，縮小的時候才不會吃到旁邊的
            Y, X = np.clip(np.arange(y0 - e, y0 + h + e), 0, H0 - 1), np.clip(np.arange(x0 - e, x0 + w + e), 0, W0 - 1); sy, sx = np.clip(np.arange(-e, h + e), 0, h - 1), np.clip(np.arange(-e, w + e), 0, w - 1); A[np.ix_(Y, X)] = a[np.ix_(sy, sx)]; N[np.ix_(Y, X)] = nr[np.ix_(sy, sx)]; used += w * h
            D[n] = [i] + [round(v, 6) for v in ((x0 + .5) / W0, (y0 + .5) / H0, (x0 + w - .5) / W0, (y0 + h - .5) / H0)]
        if half > 1: N = cv2.resize(N, (W0 // half, H0 // half), interpolation=cv2.INTER_AREA)
        Image.fromarray((A * 255 + .5).astype('u1'), 'RGBA').save(f'{out}/ink{i}_a.webp', quality=86, alpha_quality=90, method=6, exact=True); Image.fromarray((N * 255 + .5).astype('u1')).save(f'{out}/ink{i}_n.jpg', quality=88, subsampling=0, optimize=True); print(f'ink{i}', W0, H0, f'縮 {k + .02:.2f}', '用掉 %.0f%%' % (used / W0 / H0 * 100), os.path.getsize(f'{out}/ink{i}_a.webp') // 1024, os.path.getsize(f'{out}/ink{i}_n.jpg') // 1024, 'KB', flush=True)
        json.dump({k: v for k, v in D.items() if v[0] == i}, open(f'{out}/ink{i}.json', 'w'))
def single(out):
    """不拼版的：販賣機的櫥窗、翻開的手冊、門上的紙條、第二夜的門牌"""
    from PIL import Image; sv = lambda im, n, q=88: (Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype('u1'), 'RGBA' if im.shape[2] == 4 else 'RGB').save(f'{out}/{n}.webp', quality=q, alpha_quality=90, method=6, exact=True), print(n, os.path.getsize(f'{out}/{n}.webp') // 1024, 'KB', flush=True))
    sv(vendface(), 'vendface'); sv(book().maps()[0][..., :3], 'book'); [sv(slip(i).maps()[0], f'slip{i}') for i in (0, 1)]; sv(flatplate().maps()[0], 'plate22')
if __name__ == '__main__':
    if sys.argv[1] == 'look':
        for n in sys.argv[2].split(','): s = ALL[n](); cv2.imwrite((sys.argv[3] if len(sys.argv) > 3 else '.') + f'/{n}.jpg', s.look()[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90]); print(n, s.W, s.H)
    elif sys.argv[1] == 'bake': bake(sys.argv[2], sys.argv[3:])                       # 後面可以只寫哪幾張：0 1 2 3
    elif sys.argv[1] == 'single': single(sys.argv[2])
    elif sys.argv[1] == 'map':                                                       # 四張都印好以後，寫出每一樣在哪裡
        D = {}; [D.update(json.load(open(f'{sys.argv[2]}/ink{i}.json'))) for i in range(len(SHEETS))]
        open(HERE + '/../kitchen/js/lane/inkmap.js', 'w', encoding='utf-8').write('/* models/signs.py 寫出來的：每一樣在哪一張圖（ink0 到 ink3）的哪裡 [第幾張, 左, 上, 右, 下] */\nexport const INK = {\n' + ''.join(f"  {k}: [{', '.join(map(str, v))}],\n" for k, v in D.items()) + '};\n')
