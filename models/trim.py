"""鐵捲門四周的東西：底桿、把手、鎖、兩邊的軌道、上面的箱子"""
from mats import *
GY = -1.02
def make(GAL, ALU, ST, CASE, RUB, BLK, screw):
    def shutter_bar(x0, x1, z, d, L):
        """鐵捲門最底下那一根：鋁條、橡膠、兩個把手、中間的鎖"""
        w = x1 - x0; cx = (x0 + x1) / 2; f = lambda a, b: (min(z + d * a, z + d * b), max(z + d * a, z + d * b)); q0, q1 = f(-.030, -.004); L.append(box('bar', (x0 + .012, GY + .018, q0), (x1 - .012, GY + .092, q1), .0050, 2, ALU)); q0, q1 = f(-.012, .010); L.append(box('lip', (x0 + .012, GY + .058, q0), (x1 - .012, GY + .070, q1), .0035, 2, ALU)); q0, q1 = f(-.030, -.006); L.append(box('rubs', (x0 + .014, GY + .001, q0), (x1 - .014, GY + .020, q1), .004, 1, RUB)); ax = (0, 0, d)
        L.append(lathe('kl', [(0, .0100), (.0120, .0100), (.0150, .0070), (.0225, .0050), (.0240, 0)][::-1], (cx, GY + .125, z - d * .018), 24, ST, ax)); L.append(box('klh', (cx - .0014, GY + .1185, min(z - d * .0084, z - d * .0076)), (cx + .0014, GY + .1315, max(z - d * .0084, z - d * .0076)), 0, 1, BLK))
        for s in (-1, 1): c = cx + s * min(.42, w * .28); L.append(tube('pull', spline([(c - .055, GY + .038, z - d * .006), (c - .052, GY + .038, z + d * .018), (c - .036, GY + .038, z + d * .028), (c + .036, GY + .038, z + d * .028), (c + .052, GY + .038, z + d * .018), (c + .055, GY + .038, z - d * .006)], 20), .0055, 8, ST))
    def shutter_rail(x0, x1, y1, z, d, L):
        for s, x in ((-1, x0), (1, x1)):
            a, b_ = sorted((x - s * .022, x + s * .034)); q0, q1 = sorted((z - d * .050, z + d * .016)); g = box('guide', (a, GY, q0), (b_, y1 + .012, q1), .004, 1, GAL); a, b_ = sorted((x - s * .030, x + s * .004)); q0, q1 = sorted((z - d * .034, z - d * .012)); cut(g, box('h', (a, GY - .1, q0), (b_, y1 + .1, q1), 0, 1, GAL)); L.append(g); [L.append(screw(x + s * .008, y, z + d * .016, (0, 0, d), 1.3)) for y in np.linspace(GY + .12, y1 - .10, 5)]
        q0, q1 = sorted((z, z + d * .165)); L.append(box('hood_', (x0 - .070, y1 - .004, q0), (x1 + .070, y1 + .222, q1), .018, 3, CASE));
        for s, x in ((-1, x0 - .070), (1, x1 + .070)): L.append(box('hcap', (min(x, x + s * .004), y1 + .002, q0 if d > 0 else q0 - .004), (max(x, x + s * .004), y1 + .216, q1 + .004 if d > 0 else q1), .002, 1, GAL)); [L.append(screw(x + s * .004, y1 + yy, z + d * zz, (s, 0, 0), 1.1)) for yy, zz in ((.03, .03), (.03, .13), (.19, .03), (.19, .13))]
        n = max(2, int((x1 - x0) / .55)); [L.append(box('seam', (x0 + (x1 - x0) * i / n - .0012, y1 + .004, (q1 - .001) if d > 0 else q0 - .0012), (x0 + (x1 - x0) * i / n + .0012, y1 + .214, (q1 + .0012) if d > 0 else q0 + .001), 0, 1, BLK)) for i in range(1, n)]
    return shutter_bar, shutter_rail
