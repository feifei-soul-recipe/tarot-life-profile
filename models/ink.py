"""印東西的工具：一張紙、一塊鐵牌，分成顏色（線性）、高低（公釐）、粗糙、透不透明四層，最後變成網站用的顏色圖和凹凸圖。
單位都是公釐，左上角是 0,0，y 往下。字體放在 FONTS 指到的資料夾（只用開放授權的，沒有收進專案，名單在 README）"""
import glob, json, os, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

B = os.environ.get('FONTS', 'fonts/npm') + '/'
SRC = dict(pen='x_fontpkg_chenyuluoyan', kai='xukai', marker='x_fontsource_lxgw-marker-gothic', plate='x_fontsource_wdxl-lubrifont-tc', round='x_fontsource_chiron-goround-tc', iansui='x_fontsource_iansui', boku='x_fontsource_yuji-boku', serif='x_fontsource_noto-serif-tc', sans='x_fontsource_noto-sans-tc', type='x_fontsource_special-elite', seg='xdseg')

@functools.lru_cache(None)
def _table(name, weight):
    from fontTools.ttLib import TTFont
    key = B + f'_{name}_{weight}.json'
    if os.path.exists(key): return json.load(open(key))
    fs = sorted(sum([glob.glob(B + SRC[name] + '/package/**/*.' + e, recursive=True) for e in ('ttf', 'woff2', 'otf')], [])); t = {}
    for f in [f for f in fs if f'-{weight}-normal' in f] or [f for f in fs if '-400-normal' in f] or fs:
        try: c = TTFont(f, lazy=True).getBestCmap()
        except Exception: continue
        for k in c: t.setdefault(str(k), f)
    json.dump(t, open(key, 'w')); return t
@functools.lru_cache(4000)
def _face(f, px): return ImageFont.truetype(f, px)
@functools.lru_cache(4000)
def glyph(name, c, px, weight):
    """一個字的墨，畫在 2px 見方的格子正中間；回傳（圖，字寬）。中文用字身置中，英文數字的基線在中線下面 .36"""
    if (name, c) == ('kai', '啟'): return _qi(px, weight)
    f = _table(name, weight).get(str(ord(c))); S = int(px * 2); im = Image.new('L', (S, S), 0)
    if not f:
        if c.strip(): raise KeyError(f'{name} 沒有「{c}」')
        return np.zeros((S, S), 'f4'), px * (.5 if ord(c) < 0x2e00 else 1.)
    F = _face(f, px); a, d = F.getmetrics(); w = F.getlength(c); y = S / 2 - (a + d) / 2 if ord(c) > 0x2e00 else S / 2 - a + px * .36
    ImageDraw.Draw(im).text((S / 2 - w / 2, y), c, font=F, fill=255); return np.asarray(im, 'f4') / 255, w

def _qi(px, weight):
    """文鼎中楷的「啟」是舊寫法「啓」，用同一套字的零件拼成現在通行的：左邊是「启」壓窄，直的筆畫補回原本的粗細；右邊借「故」的那一半"""
    a, w = glyph('kai', '启', px, weight); b, _ = glyph('kai', '故', px, weight); S = a.shape[0]; yy, xx = np.nonzero(a > .5); x0, x1, y0, y1 = xx.min(), xx.max() + 1, yy.min(), yy.max() + 1; k = .56; q = cv2.resize(a[y0:y1, x0:x1], (max(2, int((x1 - x0) * k)), int((y1 - y0) * .98)), interpolation=cv2.INTER_AREA); r = max(1, int(round(.026 * px))); q = cv2.dilate(cv2.copyMakeBorder(q, 0, 0, r, r, cv2.BORDER_CONSTANT), np.ones((1, r), 'u1'))
    n, lb, st, ce = cv2.connectedComponentsWithStats((b > .25).astype('u1')); keep = np.isin(lb, [i for i in range(1, n) if ce[i][0] > S * .53]); o = np.where(keep, b, 0); o = np.roll(o, int(.015 * px), 1); X = int(S / 2 - .475 * px); Y = int(S / 2 - .425 * px); h, w2 = q.shape; o[Y:Y + h, X:X + w2] = np.maximum(o[Y:Y + h, X:X + w2], q); return o, w

lin = lambda c: np.where(np.asarray(c, 'f4') <= .04045, np.asarray(c, 'f4') / 12.92, ((np.asarray(c, 'f4') + .055) / 1.055) ** 2.4).astype('f4')
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-8) ** (1 / 2.4) - .055)
hexc = lambda s: lin([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)])
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, t: a + (b - a) * t

class Sheet:
    def __init__(s, w, h, ppm, color='#ffffff', rough=.8, seed=1):
        s.w, s.h_, s.k = w, h, ppm; s.W, s.H = int(round(w * ppm)), int(round(h * ppm)); s.rgb = np.ones((s.H, s.W, 3), 'f4') * hexc(color); s.h = np.zeros((s.H, s.W), 'f4'); s.r = np.full((s.H, s.W), rough, 'f4'); s.a = np.ones((s.H, s.W), 'f4'); s.rs = np.random.RandomState(seed)
        s.y, s.x = np.mgrid[0:s.H, 0:s.W].astype('f4'); s.x = (s.x + .5) / ppm; s.y = (s.y + .5) / ppm
    # ---- 雜訊、模糊、扭 ----
    def noise(s, size, oct=3, stretch=(1, 1), fall=.5):
        """平滑的雜訊，大約 -1 到 1；size 是一團多大（公釐），stretch 往哪一邊拉長"""
        o = np.zeros((s.H, s.W), 'f4'); a = 1; t = 0
        for i in range(oct):
            gw, gh = max(2, int(np.ceil(s.w / (size * stretch[0]))) + 3), max(2, int(np.ceil(s.h_ / (size * stretch[1]))) + 3); g = s.rs.uniform(-1, 1, (gh, gw)).astype('f4'); cw, ch = size * stretch[0] * s.k, size * stretch[1] * s.k; ox, oy = s.rs.uniform(0, 1, 2)
            if cw < 1.2 and ch < 1.2: o += a * s.rs.uniform(-1, 1, (s.H, s.W)).astype('f4') * .8; t += a * a; break
            M = np.array([[cw, 0, -(ox + .5) * cw], [0, ch, -(oy + .5) * ch]], 'f4'); o += a * cv2.warpAffine(g, M, (s.W, s.H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); t += a * a; a *= fall; size /= 2
        return o / np.sqrt(t) * 1.35
    def blur(s, m, mm): r = mm * s.k; return m if r < .25 else cv2.GaussianBlur(m, (0, 0), r, borderType=cv2.BORDER_REPLICATE)
    def warp(s, m, amp, size, oct=2): return cv2.remap(m, (s.x * s.k - .5 + s.noise(size, oct) * amp * s.k).astype('f4'), (s.y * s.k - .5 + s.noise(size, oct) * amp * s.k).astype('f4'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    def dist(s, m):
        """離邊邊多遠（公釐）：裡面是正的"""
        b = (m > .5).astype('u1'); return (cv2.distanceTransform(b, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - b, cv2.DIST_L2, 5) + (m - .5)) / s.k
    # ---- 形狀（回傳 0 到 1 的墨） ----
    def edge(s, d, soft=0): e = max(.5 / s.k, soft); return np.clip(d / (2 * e) + .5, 0, 1)
    def rect(s, x0, y0, x1, y1, r=0, soft=0): qx = np.abs(s.x - (x0 + x1) / 2) - (x1 - x0) / 2 + r; qy = np.abs(s.y - (y0 + y1) / 2) - (y1 - y0) / 2 + r; return s.edge(r - np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) - np.minimum(np.maximum(qx, qy), 0), soft)
    def frame(s, x0, y0, x1, y1, w, r=0): return np.clip(s.rect(x0, y0, x1, y1, r) - s.rect(x0 + w, y0 + w, x1 - w, y1 - w, max(0, r - w)), 0, 1)
    def disc(s, x, y, r, soft=0): return s.edge(r - np.hypot(s.x - x, s.y - y), soft)
    def ring(s, x, y, r, w, soft=0): return s.edge(w / 2 - np.abs(np.hypot(s.x - x, s.y - y) - r), soft)
    def line(s, pts, w, soft=0):
        d = np.full((s.H, s.W), 1e9, 'f4')
        for (ax, ay), (bx, by) in zip(pts, pts[1:]): ux, uy = bx - ax, by - ay; t = np.clip(((s.x - ax) * ux + (s.y - ay) * uy) / max(1e-9, ux * ux + uy * uy), 0, 1); d = np.minimum(d, np.hypot(s.x - ax - t * ux, s.y - ay - t * uy))
        return s.edge(w / 2 - d, soft)
    def text(s, name, t, x, y, size, weight=400, track=0, al='c', down=False, jig=0, rot=0, sx=1, slant=0, up=2):
        """一行字。size 是字身幾公釐；jig 是手寫的不整齊（0 是印刷，1 是隨手寫）；down 是直的；rot 整行轉幾度"""
        px = int(round(size * s.k * up)); px = max(8, min(px, 900)); q = size * s.k / px; G = [glyph(name, c, px, weight) for c in t]; adv = [(size if down else w * q / s.k * sx) + track for _, w in G]; L = sum(adv) - track; p = {'c': -L / 2, 'l': 0, 'r': -L}[al]; o = np.zeros((s.H, s.W), 'f4'); ca, sa = np.cos(np.radians(rot)), np.sin(np.radians(rot)); wav = s.rs.uniform(0, 6.28)
        for i, ((g, w), a) in enumerate(zip(G, adv)):
            m = p + (a - track) / 2; p += a; j = s.rs.normal(0, 1, 6) * jig; gx, gy = (j[0] * .035 * size, m + j[1] * .03 * size) if down else (m + j[0] * .03 * size, j[1] * .035 * size + jig * .035 * size * np.sin(wav + i * .9)); cx, cy = x + gx * ca - gy * sa, y + gx * sa + gy * ca; th = np.radians(rot + j[2] * 2.2); k = q * (1 + j[3] * .045); c, z = np.cos(th) * k, np.sin(th) * k; sh = np.tan(np.radians(slant + j[4] * 1.6)); A = np.array([[c * sx, -z], [z * sx, c]]) @ np.array([[1, -sh], [0, 1]]); h = g.shape[0] / 2; r = int(np.ceil(size * s.k * 1.15 * max(1, sx))); X0, Y0 = int(cx * s.k) - r, int(cy * s.k) - r; x0, y0, x1, y1 = max(0, X0), max(0, Y0), min(s.W, X0 + 2 * r), min(s.H, Y0 + 2 * r)
            if x1 <= x0 or y1 <= y0: continue
            src = g if q > .7 else cv2.GaussianBlur(g, (0, 0), max(.01, .42 / max(q, .05) - .35)) if q < .6 else g; M = np.array([[A[0, 0], A[0, 1], cx * s.k - x0 - A[0, 0] * h - A[0, 1] * h], [A[1, 0], A[1, 1], cy * s.k - y0 - A[1, 0] * h - A[1, 1] * h]], 'f4'); e = cv2.warpAffine(src, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR); o[y0:y1, x0:x1] = np.maximum(o[y0:y1, x0:x1], e)
        return np.clip(o, 0, 1)
    def along(s, m, thin=.5, long=9., wide=4.):
        """順著筆畫走的絲：毛筆、麥克筆的毛一根一根拖過去"""
        g = s.blur(np.asarray(m, 'f4'), wide * .5); gy, gx = np.gradient(g); J = [s.blur(a, wide) for a in (gx * gx - gy * gy, 2 * gx * gy)]; th = .5 * np.arctan2(J[1], J[0]) + np.pi / 2; o = np.zeros_like(g); t = np.zeros_like(g); D = int(np.hypot(s.W, s.H)) + 8
        for i in range(6):
            a = np.pi * i / 6; w = np.maximum(0, np.cos(2 * (th - a))) ** 3 + 1e-5; n = s.rs.uniform(-1, 1, (max(4, int(D / (thin * s.k)) + 3), max(4, int(D / (long * s.k)) + 3))).astype('f4'); n = cv2.resize(n, (D, D), interpolation=cv2.INTER_CUBIC); c, z = np.cos(a), np.sin(a); M = np.array([[c, z, D / 2 - c * s.W / 2 - z * s.H / 2], [-z, c, D / 2 + z * s.W / 2 - c * s.H / 2]], 'f4'); o += w * cv2.warpAffine(n, M, (s.W, s.H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT); t += w
        return o / t * 1.5
    # ---- 上色 ----
    def mul(s, m, c, k=1): s.rgb *= mix(1, hexc(c) if isinstance(c, str) else np.asarray(c, 'f4'), (np.clip(m, 0, 1) * k)[..., None])          # 透明的墨：底下的紙看得到
    def over(s, m, c, k=1, rough=None): t = np.clip(m, 0, 1) * k; s.rgb = mix(s.rgb, (hexc(c) if isinstance(c, str) else np.asarray(c, 'f4')), t[..., None]); s.r = s.r if rough is None else mix(s.r, rough, t)      # 蓋得住的漆
    def paper(s, tone=.5, fibre=1, size=1):
        """紙：纖維、厚薄不均、放久了邊緣黃掉"""
        f = s.noise(.9 * size, 3, (2.6, .8)) * .5 + s.noise(.8 * size, 3, (.8, 2.4)) * .5; cl = s.noise(38 * size, 3); s.rgb *= (1 + .020 * f * fibre + .022 * cl)[..., None]; e = np.minimum(np.minimum(s.x, s.w - s.x), np.minimum(s.y, s.h_ - s.y)); y = step(s.w * .14, 0, e + 6 * size * s.noise(16 * size, 3)) * tone; s.rgb *= 1 - y[..., None] * np.array([.10, .17, .33], 'f4'); s.h += f * .012 * fibre * size; s.r = np.clip(s.r + .05 * f, 0, 1); return f
    def fold(s, x0, y0, x1, y1, amp=.25, w=3., crack=.5):
        """折過又攤開的痕跡：一邊高一邊低，折的那一線紙毛起來"""
        l = np.hypot(x1 - x0, y1 - y0); d = ((s.x - x0) * (y1 - y0) - (s.y - y0) * (x1 - x0)) / l + .5 * s.noise(24, 2); s.h += amp * np.exp(-np.abs(d) / w) ; c = np.exp(-(d / .34) ** 2) * np.clip(.55 + .6 * s.noise(3, 3), 0, 1) * crack; return c
    def crumple(s, amp=.5, n=60, size=60):
        """揉過、淋過雨又乾掉的紙：一片一片的小平面"""
        o = np.zeros((s.H, s.W), 'f4')
        for _ in range(n):
            x, y, a = s.rs.uniform(0, s.w), s.rs.uniform(0, s.h_), s.rs.uniform(0, np.pi); c, z = np.cos(a), np.sin(a); d = (s.x - x) * c + (s.y - y) * z; e = -(s.x - x) * z + (s.y - y) * c; r = size * s.rs.uniform(.5, 1.6); o += s.rs.choice([-1, 1]) * s.rs.uniform(.3, 1) * np.abs(d) * np.exp(-(d * d + e * e * .35) / (r * r))
        o -= s.blur(o, size * .9); o *= amp / (o.std() * 2 + 1e-6); s.h += o; return o
    def stain(s, th=.55, size=40, k=1, col=(.80, .70, .54)):
        """水漬：中間淡，邊緣一圈深"""
        f = s.noise(size, 4) + .3 * s.noise(size * .18, 2); g = np.hypot(*np.gradient(s.blur(f, .4))) * s.k + 1e-4; d = (f - th) / g; ins = step(-.3, .6, d); rim = np.exp(-(np.clip(d, -9, 99) / 1.1) ** 2) * step(-.6, 0, d) + .45 * np.exp(-np.abs(d - 2.2) / 1.6) * ins; t = (ins * .20 + rim * .55) * k; s.rgb *= 1 - t[..., None] * (1 - np.array(col, 'f4')); return ins
    def wrinkle_wet(s, k=1): s.h += .16 * k * s.noise(26, 2, (1, .55))
    def pull(s, m, length=20., wob=1.2):
        """往下流的痕跡：從 m 的每一點往下拖，越遠越淡"""
        a = np.exp(-1 / (length * s.k)); o = np.zeros_like(m); r = np.zeros(s.W, 'f4'); sh = (s.noise(9, 2, (1, 6)) * wob * s.k * .05)
        for y in range(s.H): r = np.maximum(r * a, m[y]); o[y] = r
        return cv2.remap(s.blur(o, .25), (s.x * s.k - .5 + s.noise(5, 2, (1, 5)) * wob * s.k).astype('f4'), (s.y * s.k - .5).astype('f4'), cv2.INTER_LINEAR)
    # ---- 交出去 ----
    def cavity(s, mm=1.2, k=1): d = s.blur(s.h, mm) - s.h; return np.clip(1 - k * np.maximum(d, 0) / mm * 2.2, .25, 1)            # 凹的地方照不太到光
    def normal(s, gain=1): gy, gx = np.gradient(s.h * gain * s.k); n = np.dstack([-gx, -gy, np.ones_like(gx)]); return n / np.linalg.norm(n, axis=2, keepdims=True)
    def maps(s, gain=1):
        n = s.normal(gain); return np.dstack([np.clip(srgb(np.clip(s.rgb, 0, 1)), 0, 1), np.clip(s.a, 0, 1)]), np.dstack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, np.clip(s.r, 0, 1)])
    def look(s, L=(-.45, -.55, .70), gain=1, bg=.10):
        """在桌上看一眼：一盞斜的燈，跟網站裡差不多的反光"""
        n = s.normal(gain); L = np.array(L) / np.linalg.norm(L); H = L + [0, 0, 1]; H /= np.linalg.norm(H); nl = np.clip(n @ L, 0, 1); nh = np.clip(n @ H, 0, 1); a = np.maximum(s.r, .08) ** 2; D = a * a / (np.pi * (nh * nh * (a * a - 1) + 1) ** 2); c = s.rgb * (nl * 1.15 + .22)[..., None] + (D * .035 * nl)[..., None]; c = c * s.a[..., None] + bg * (1 - s.a[..., None]); return (np.clip(srgb(np.clip(c, 0, 1)), 0, 1) * 255).astype('u1')
