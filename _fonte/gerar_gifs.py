"""
Gera os GIFs animados do site Chá de Bebê do Kalel.
Tudo é desenhado por código (sem imagens externas) com supersampling para bordas suaves.

Uso:  python gerar_gifs.py            -> grava em ../assets/
      python gerar_gifs.py still      -> grava PNGs de teste em ./previa/
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw

S = 3  # supersampling

# ---------- paleta ----------
NAVY = (38, 48, 98)
RED = (226, 48, 63)
RED_D = (176, 28, 50)
BLUE = (42, 112, 214)
BLUE_L = (96, 158, 240)
YEL = (255, 210, 63)
YEL_D = (222, 164, 24)
SKIN = (255, 224, 200)
SKIN_O = (176, 104, 80)
HAIR = (43, 39, 72)
HAIR_L = (104, 100, 156)
PINK = (255, 173, 181)
WHITE = (255, 255, 255)
CLOUD_SH = (200, 224, 247)
CLOUD_SH2 = (176, 206, 238)


# ---------- geometria ----------
class Tf:
    """Transformação (translada, escala, gira) encadeável."""

    def __init__(self, ox=0.0, oy=0.0, sc=1.0, rot=0.0, parent=None):
        self.ox, self.oy, self.sc, self.rot, self.parent = ox, oy, sc, rot, parent
        self.c, self.s = math.cos(rot), math.sin(rot)
        self.scale = sc * (parent.scale if parent else 1.0)

    def pt(self, x, y):
        X = (x * self.c - y * self.s) * self.sc + self.ox
        Y = (x * self.s + y * self.c) * self.sc + self.oy
        return self.parent.pt(X, Y) if self.parent else (X, Y)

    def child(self, ox=0.0, oy=0.0, sc=1.0, rot=0.0):
        return Tf(ox, oy, sc, rot, self)


def catmull(pts, closed=True, n=10):
    P, cnt, out = pts, len(pts), []
    for i in range(cnt if closed else cnt - 1):
        p0 = P[(i - 1) % cnt] if (closed or i > 0) else P[0]
        p1, p2 = P[i], P[(i + 1) % cnt]
        p3 = P[(i + 2) % cnt] if (closed or i + 2 < cnt) else P[-1]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append((
                0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
                0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3),
            ))
    if not closed:
        out.append(P[-1])
    return out


class Cv:
    def __init__(self, base):
        self.img = base.copy()
        self.d = ImageDraw.Draw(self.img)


def shape(cv, tf, pts, fill=None, line=None, w=2.0, smooth=False, closed=True, n=10):
    if smooth:
        pts = catmull(pts, closed, n)
    P = [tf.pt(*p) for p in pts]
    if closed and fill is not None:
        cv.d.polygon(P, fill=fill)
    if line is not None:
        ww = max(1, round(w * tf.scale))
        Q = P + [P[0]] if closed else P
        cv.d.line(Q, fill=line, width=ww, joint="curve")
        r = ww / 2
        for p in (Q[0], Q[-1]):
            cv.d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=line)


def ell(cv, tf, cx, cy, rx, ry, fill=None, line=None, w=2.0, rot=0.0):
    pts = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        x, y = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
    shape(cv, tf, pts, fill, line, w)


def limb(cv, tf, pts, width, fill, ol=NAVY, olw=2.2, smooth=True):
    """Traço grosso com contorno (braços e pernas)."""
    if smooth and len(pts) > 2:
        pts = catmull(pts, closed=False, n=10)
    P = [tf.pt(*p) for p in pts]
    for col, ww in ((ol, width + 2 * olw), (fill, width)):
        wi = max(1, round(ww * tf.scale))
        cv.d.line(P, fill=col, width=wi, joint="curve")
        r = wi / 2
        for p in (P[0], P[-1]):
            cv.d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)


def stroke(cv, tf, pts, color, w, smooth=False):
    if smooth:
        pts = catmull(pts, closed=False, n=10)
    shape(cv, tf, pts, None, color, w, closed=False)


def star4(cv, tf, cx, cy, r, fill):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.3
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    shape(cv, tf, pts, fill)


def heart(cv, tf, cx, cy, r, fill, line=None):
    pts = []
    for i in range(40):
        a = 2 * math.pi * i / 40
        x = 16 * math.sin(a) ** 3
        y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((cx + x * r / 16, cy + y * r / 16))
    shape(cv, tf, pts, fill, line, 1.6)


# ---------- cenário ----------
def sky_base(w, h):
    H, W = h * S, w * S
    y = np.linspace(0, 1, H)[:, None]
    top, mid, bot = np.array([70, 139, 226]), np.array([132, 192, 245]), np.array([213, 238, 253])
    a = np.clip(y / 0.55, 0, 1)
    b = np.clip((y - 0.55) / 0.45, 0, 1)
    col = np.where(y < 0.55, top + (mid - top) * a[..., None] if False else 0, 0)
    c1 = top[None, None, :] + (mid - top)[None, None, :] * a[..., None]
    c2 = mid[None, None, :] + (bot - mid)[None, None, :] * b[..., None]
    arr = np.where((y < 0.55)[..., None], c1, c2) * np.ones((1, W, 1))
    # brilho do sol
    xx = np.linspace(0, 1, W)[None, :]
    yy = np.linspace(0, 1, H)[:, None]
    asp = h / w
    d = np.sqrt((xx - 0.82) ** 2 + ((yy - 0.14) * asp) ** 2)
    glow = np.exp(-(d / 0.34) ** 2 * 2.4)[..., None]
    arr = arr + (np.array([255, 255, 255]) - arr) * glow * 0.42
    img = Image.fromarray(np.clip(arr, 0, 255).astype("uint8"), "RGB").convert("RGBA")
    return img


def cloud(cv, tf, x, y, sc=1.0, face=False):
    t = tf.child(x, y, sc)
    blobs = [(0, -14, 28), (-34, -2, 22), (34, -1, 24), (-62, 6, 15), (62, 7, 16), (-14, -26, 17), (18, -22, 20)]
    for dy, col in ((7, CLOUD_SH2), (3, CLOUD_SH)):
        for bx, by, br in blobs:
            ell(cv, t, bx, by + dy, br, br, col)
        shape(cv, t, [(-62, 4 + dy), (62, 4 + dy), (62, 22 + dy), (-62, 22 + dy)], col)
    for bx, by, br in blobs:
        ell(cv, t, bx, by, br, br, WHITE)
    shape(cv, t, [(-62, 4), (62, 4), (62, 20), (-62, 20)], WHITE)
    ell(cv, t, -62, 12, 8, 8, WHITE)
    ell(cv, t, 62, 12, 8, 8, WHITE)
    if face:
        ell(cv, t, -14, -4, 3, 3.6, NAVY)
        ell(cv, t, 14, -4, 3, 3.6, NAVY)
        ell(cv, t, -24, 4, 6, 3.2, PINK)
        ell(cv, t, 24, 4, 6, 3.2, PINK)
        stroke(cv, t, [(-5, 3), (0, 7), (5, 3)], NAVY, 1.8, smooth=True)


def ground_cloud(cv, tf, w, y, t, amp=0):
    """Banco de nuvens fofas no rodapé, de onde o personagem 'sai'."""
    for i, x in enumerate((20, 120, 230, 340)):
        dy = amp * math.sin(2 * math.pi * (t + i / 4))
        cloud(cv, tf, x, y + dy + (6 if i % 2 else -4), 2.1 - (i % 2) * .25)
    shape(cv, tf, [(-10, y + 22), (w + 10, y + 22), (w + 10, y + 200), (-10, y + 200)], WHITE)


def sparkle_field(cv, tf, items, t):
    for (x, y, r, col, off) in items:
        k = 0.35 + 0.65 * abs(math.sin(math.pi * (t * 2 + off)))
        star4(cv, tf, x, y, r * k, col)


def hearts_rising(cv, tf, items, t, H):
    for (x0, y0, r, col, off) in items:
        ph = (t + off) % 1.0
        sc = math.sin(math.pi * ph)
        sc = min(1, sc * 1.6)
        heart(cv, tf, x0 + 9 * math.sin(2 * math.pi * (ph + off)), y0 - ph * H, r * sc, col)


def drift(items, t, shift, L, margin=140):
    for (x0, *rest) in items:
        x = (x0 - t * shift) % L - margin
        yield (x, *rest)


# ---------- o bebê herói ----------
def cape(cv, tf, t, length=1.0, amp=4.0, phase=0.0):
    hem = -8 + (length - 1) * 90

    def y_at(u):
        return -96 + (hem + 96) * u

    def hw(u):
        return 32 + (34 + 14 * (length - 1)) * (u ** 0.75)

    def w(i, a=1.0):
        return amp * a * math.sin(2 * math.pi * (t + phase) + i * 1.1)

    pts = [(-30, -96), (-hw(.3) - w(0, .3), y_at(.3)), (-hw(.65) - w(1, .6), y_at(.65))]
    for k in range(6):
        x = -hw(1) + 2 * hw(1) * k / 5
        pts.append((x + w(k) * .4, hem + w(k + 2) + (6 if k % 2 else -2)))
    pts += [(hw(.65) + w(7, .6), y_at(.65)), (hw(.3) + w(8, .3), y_at(.3)), (30, -96), (0, -100)]
    shape(cv, tf, pts, RED, NAVY, 2.4, smooth=True, n=10)
    for xs in (-.42, .42):
        stroke(cv, tf, [(xs * 50, -86), (xs * 70 + w(2, .4), (hem + 96) * .45 - 96), (xs * 82 + w(3, .7), hem - 4)], RED_D, 3, smooth=True)


def baby_body(cv, tf, t, arms="hips", legs_kick=0.0, prop=None):
    # pernas
    for sgn in (-1, 1):
        k = legs_kick * sgn
        limb(cv, tf, [(sgn * 13, -44), (sgn * 14 + k * 4, -26), (sgn * 15 + k * 10, -12)], 15, BLUE)
    for sgn in (-1, 1):
        k = legs_kick * sgn
        ell(cv, tf, sgn * 15 + k * 10, -8, 15, 10, RED, NAVY, 2.2)
        ell(cv, tf, sgn * 15 + k * 10 - 3, -12, 6, 2.8, (255, 140, 150))
    # tronco
    torso = [(-26, -92), (0, -96), (26, -92), (31, -70), (28, -50), (18, -38), (0, -35), (-18, -38), (-28, -50), (-31, -70)]
    shape(cv, tf, torso, BLUE, NAVY, 2.4, smooth=True)
    ell(cv, tf, -14, -78, 8, 14, BLUE_L, rot=0.2)
    # sunga + cinto
    shape(cv, tf, [(-29, -50), (0, -45), (29, -50), (27, -42), (18, -34), (0, -31), (-18, -34), (-27, -42)], RED, NAVY, 2.2, smooth=True, n=6)
    limb(cv, tf, [(-29, -50), (0, -44), (29, -50)], 6, YEL, NAVY, 1.8)
    # emblema
    shape(cv, tf, [(-14, -84), (14, -84), (14, -67), (0, -54), (-14, -67)], YEL, RED, 2.6)
    for pts in ([(-5, -79), (-5, -62)], [(6, -79), (-4, -70)], [(-3, -70), (6, -61)]):
        stroke(cv, tf, pts, RED, 3.4)
    # braços
    def fist(x, y):
        ell(cv, tf, x, y, 8.5, 8.5, SKIN, SKIN_O, 2)

    if arms == "hips":
        for sgn in (-1, 1):
            limb(cv, tf, [(sgn * 27, -86), (sgn * 47, -70), (sgn * 31, -55)], 14, BLUE)
            fist(sgn * 31, -54)
    elif arms == "hold":
        for sgn in (-1, 1):
            limb(cv, tf, [(sgn * 27, -86), (sgn * 38, -64), (sgn * 16, -54)], 14, BLUE)
        if prop:
            prop(cv, tf)
        for sgn in (-1, 1):
            fist(sgn * 15, -54)
    elif arms == "wave":
        wv = math.sin(2 * math.pi * t * 2) * 6
        limb(cv, tf, [(-27, -86), (-47, -70), (-31, -55)], 14, BLUE)
        fist(-31, -54)
        limb(cv, tf, [(27, -86), (46, -104), (48 + wv, -126)], 14, BLUE)
        fist(48 + wv, -130)
    elif arms == "fly":
        limb(cv, tf, [(24, -88), (36, -130), (38, -176)], 14, BLUE)
        fist(38, -182)
        limb(cv, tf, [(-22, -86), (-32, -62), (-26, -46)], 14, BLUE)
        fist(-26, -44)


def baby_head(cv, tf, blink=0.0, curl=0.0, mouth="open"):
    """Cabeça centrada em (0,0), raio ~52."""
    ell(cv, tf, -53, 4, 9, 11, SKIN, SKIN_O, 2)
    ell(cv, tf, 53, 4, 9, 11, SKIN, SKIN_O, 2)
    ell(cv, tf, -53, 4, 4, 6, (255, 190, 170))
    ell(cv, tf, 53, 4, 4, 6, (255, 190, 170))
    ell(cv, tf, 0, 0, 55, 50, SKIN, SKIN_O, 2)
    # cabelo
    hair = [(-53, -6), (-54, -30), (-40, -48), (-16, -57), (12, -58), (36, -50), (51, -32), (54, -8),
            (46, -22), (36, -28), (24, -30), (19 + curl, -22), (17 + curl, -12), (9 + curl, -6),
            (2 + curl, -12), (6 + curl, -21), (0, -30), (-14, -32), (-30, -28), (-44, -20)]
    shape(cv, tf, hair, HAIR, NAVY, 1.6, smooth=True, n=8)
    stroke(cv, tf, [(-36, -43), (-22, -50), (-8, -52)], HAIR_L, 3.4, smooth=True)
    ell(cv, tf, -42, -36, 2.4, 2.4, HAIR_L)
    # sobrancelhas
    stroke(cv, tf, [(-29, -13), (-20, -17), (-11, -15)], HAIR, 2.8, smooth=True)
    stroke(cv, tf, [(11, -15), (20, -17), (29, -13)], HAIR, 2.8, smooth=True)
    # olhos
    for sgn in (-1, 1):
        ex, ey = sgn * 19, 5
        if blink > 0.5:
            stroke(cv, tf, [(ex - 8, ey), (ex, ey + 4), (ex + 8, ey)], HAIR, 3, smooth=True)
        else:
            ell(cv, tf, ex, ey, 9.5, 12, HAIR, NAVY, 1.2)
            ell(cv, tf, ex, ey + 3, 7.5, 8.5, (62, 52, 112))
            ell(cv, tf, ex - 3, ey - 4.5, 4.2, 4.2, WHITE)
            ell(cv, tf, ex + 3.5, ey + 5, 2.1, 2.1, WHITE)
    # bochechas, nariz, boca
    ell(cv, tf, -34, 21, 9.5, 6, PINK)
    ell(cv, tf, 34, 21, 9.5, 6, PINK)
    ell(cv, tf, 0, 17, 2.8, 2, (232, 160, 132))
    if mouth == "open":
        shape(cv, tf, [(-9, 25), (9, 25), (7, 33), (0, 38), (-7, 33)], (142, 36, 64), (107, 26, 48), 2, smooth=True, n=6)
        ell(cv, tf, 0, 33.5, 5, 3, (255, 127, 147))
    else:
        stroke(cv, tf, [(-8, 26), (0, 32), (8, 26)], (150, 60, 80), 2.6, smooth=True)


def baby_favicon(path):
    base = Image.new("RGBA", (64 * S, 64 * S), (0, 0, 0, 0))
    cv = Cv(base)
    ell(cv, Tf(0, 0, S), 32, 32, 32, 32, (110, 175, 240))
    baby_head(cv, Tf(32, 36, 0.52, 0, Tf(0, 0, S)), 0, 0)
    cv.img.resize((64, 64), Image.LANCZOS).save(path)


def blink_at(t, centers=(0.0,), width=0.07):
    for c in centers:
        d = abs(((t - c + .5) % 1) - .5)
        if d < width:
            return 1.0
    return 0.0


# ---------- cenas ----------
def scene_hero(t, W=720, H=380):
    cv = Cv(sky_base(W, H))
    root = Tf(0, 0, S)
    L = W + 320
    # nuvens ao fundo (lentas) e à frente (rápidas)
    far = [(40, 70, .55), (40 + L / 2, 90, .5), (300, 300, .6), (300 + L / 2, 280, .55)]
    for x, y, s in drift(far, t, L / 2, L):
        cloud(cv, root, x, y, s)
    near = [(120, 372, 1.0), (520, 392, .8), (800, 378, 1.15)]
    sparkle_field(cv, root, [(90, 60, 9, WHITE, 0), (640, 150, 8, YEL, .3), (210, 330, 7, WHITE, .6), (470, 40, 7, YEL, .8), (680, 300, 9, WHITE, .5)], t)
    # linhas de velocidade
    for i, (y, ln) in enumerate([(150, 90), (200, 130), (255, 80), (130, 60), (285, 110)]):
        x = (-ln + ((t * 1.0 + i * 0.21) % 1.0) * (W + 160) * -1 + W + 100) % (W + 200) - 100
        stroke(cv, root, [(x, y), (x + ln, y)], (255, 255, 255), 3.2)
    # bebê voando
    bob = math.sin(2 * math.pi * t) * 7
    bx, by = 330, 255 + bob
    rot = math.radians(62 + math.sin(2 * math.pi * t) * 3)
    bt = root.child(bx, by, 1.2, rot)
    cape(cv, bt, t, length=1.45, amp=6, phase=0.0)
    baby_body(cv, bt, t, arms="fly", legs_kick=math.sin(2 * math.pi * t * 2))
    hx, hy = bt.pt(0, -124)
    hx, hy = hx / S, hy / S
    ht = root.child(hx, hy, 1.05, math.radians(10 + math.sin(2 * math.pi * t + 1) * 4))
    baby_head(cv, ht, blink_at(t, (0.55,)), curl=math.sin(2 * math.pi * t * 2) * 1.6)
    for x, y, s in drift(near, t, L, L):
        cloud(cv, root, x, y, s)
    return cv.img


def scene_stand(t, W=360, H=520, arms="hips", prop=None, hearts=True):
    cv = Cv(sky_base(W, H))
    root = Tf(0, 0, S)
    L = W + 280
    far = [(30, 70, .55, False), (30 + L / 2, 120, .5, False), (240, 250, .5, False), (240 + L / 2, 215, .55, False)]
    for x, y, s, f in drift(far, t, L / 2, L):
        cloud(cv, root, x, y, s, f)
    sparkle_field(cv, root, [(50, 160, 10, WHITE, 0), (310, 120, 9, YEL, .35), (36, 330, 8, YEL, .6), (320, 300, 10, WHITE, .15), (170, 60, 8, WHITE, .8)], t)
    ground_cloud(cv, root, W, 462, t, amp=3)
    if hearts:
        hearts_rising(cv, root, [(34, 360, 11, (255, 110, 130), 0), (326, 380, 10, (255, 150, 170), .33), (322, 300, 7, (255, 110, 130), .66)], t, 230)
    bob = math.sin(2 * math.pi * t) * 4
    bt = root.child(W / 2, 452 + bob, 1.78)
    cape(cv, bt, t, length=1.0, amp=4.5)
    baby_body(cv, bt, t, arms=arms, prop=prop)
    ht = root.child(*[v / S for v in bt.pt(0, -143)], 1.78, math.radians(math.sin(2 * math.pi * t) * 3))
    baby_head(cv, ht, blink_at(t, (0.2, 0.7)), curl=math.sin(2 * math.pi * t) * 1.4)
    return cv.img


def envelope(cv, tf):
    shape(cv, tf, [(-36, -78), (36, -78), (36, -38), (-36, -38)], (255, 247, 232), NAVY, 2.4)
    shape(cv, tf, [(-36, -78), (0, -54), (36, -78)], (255, 232, 205), NAVY, 2.2)
    heart(cv, tf, 0, -57, 9, (240, 70, 100), NAVY)


def scene_letter(t, W=360, H=520):
    return scene_stand(t, W, H, arms="hold", prop=envelope)


def scene_bottle(t, W=360, H=520):
    cv = Cv(sky_base(W, H))
    root = Tf(0, 0, S)
    L = W + 280
    far = [(30, 70, .55, False), (30 + L / 2, 120, .5, False), (240, 280, .55, False), (240 + L / 2, 235, .5, False)]
    for x, y, s, f in drift(far, t, L / 2, L):
        cloud(cv, root, x, y, s, f)
    sparkle_field(cv, root, [(50, 150, 10, WHITE, 0), (310, 110, 9, YEL, .35), (40, 360, 8, YEL, .6), (320, 330, 10, WHITE, .15), (200, 50, 8, WHITE, .8)], t)
    ground_cloud(cv, root, W, 480, t, amp=3)
    hearts_rising(cv, root, [(34, 380, 10, (255, 110, 130), .1), (328, 400, 9, (255, 150, 170), .45), (326, 330, 7, (255, 110, 130), .75)], t, 200)
    bob = math.sin(2 * math.pi * t) * 9
    bt = root.child(W / 2, 285 + bob, 1.6, math.radians(-5 + math.sin(2 * math.pi * t) * 3))
    # capa
    cape(cv, bt.child(0, 56, 1.12), t, length=1.15, amp=5)
    # bracinhos
    wv = math.sin(2 * math.pi * t * 2) * 5
    limb(cv, bt, [(34, 4), (56, -8), (62 + wv, -34)], 13, BLUE_L, NAVY, 2.2)
    ell(cv, bt, 62 + wv, -38, 8.5, 8.5, SKIN, SKIN_O, 2)
    limb(cv, bt, [(-34, 4), (-54, 14), (-48, 38)], 13, BLUE_L, NAVY, 2.2)
    ell(cv, bt, -48, 41, 8.5, 8.5, SKIN, SKIN_O, 2)
    # bico
    shape(cv, bt, [(-23, -62), (23, -62), (21, -73), (12, -77), (9, -91), (14, -105), (0, -115), (-14, -105), (-9, -91), (-12, -77), (-21, -73)], (255, 216, 182), NAVY, 2.4, smooth=True, n=8)
    ell(cv, bt, -5, -100, 3, 6, (255, 240, 226), rot=.3)
    # anel
    shape(cv, bt, [(-42, -62), (42, -62), (42, -44), (-42, -44)], YEL, NAVY, 2.4)
    shape(cv, bt, [(-42, -62), (42, -62), (42, -57), (-42, -57)], (255, 234, 140))
    shape(cv, bt, [(-42, -62), (42, -62), (42, -44), (-42, -44)], None, NAVY, 2.4)
    # corpo de vidro
    BODY = [(-34, -44), (34, -44), (38, -20), (39, 40), (35, 64), (20, 74), (-20, 74), (-35, 64), (-39, 40), (-38, -20)]
    shape(cv, bt, BODY, (240, 250, 255), NAVY, 2.6, smooth=True, n=8)
    # leite
    top = [(-37, 8 + math.sin(2 * math.pi * (t + k / 6)) * 2.4 + (k % 2) * 1) for k in range(0, 7)]
    top = [(-39 + 78 * k / 6, 8 + math.sin(2 * math.pi * (t + k / 6)) * 2.6) for k in range(7)]
    milk = top + [(39, 40), (35, 63), (20, 73), (-20, 73), (-35, 63), (-39, 40)]
    shape(cv, bt, milk, (255, 242, 214), None, smooth=False)
    shape(cv, bt, BODY, None, NAVY, 2.6, smooth=True, n=8)
    # marcas de medida
    for yy in (-30, -14, 2):
        stroke(cv, bt, [(26, yy), (34, yy)], (140, 180, 225), 2.2)
    stroke(cv, bt, [(-30, -38), (-30, -6)], (255, 255, 255), 3.4)
    # emblema
    shape(cv, bt, [(-11, 38), (11, 38), (11, 52), (0, 63), (-11, 52)], YEL, RED, 2.2)
    for pts in ([(-4, 42), (-4, 54)], [(5, 42), (-3, 48)], [(-2, 48), (5, 55)]):
        stroke(cv, bt, pts, RED, 2.6)
    # rosto
    for sgn in (-1, 1):
        ex, ey = sgn * 17, -14
        if blink_at(t, (0.3, 0.8)) > .5:
            stroke(cv, bt, [(ex - 7, ey), (ex, ey + 4), (ex + 7, ey)], HAIR, 2.8, smooth=True)
        else:
            ell(cv, bt, ex, ey, 8.5, 11, HAIR, NAVY, 1.2)
            ell(cv, bt, ex, ey + 2.5, 6.8, 8, (62, 52, 112))
            ell(cv, bt, ex - 2.6, ey - 4, 3.8, 3.8, WHITE)
            ell(cv, bt, ex + 3, ey + 4.5, 1.9, 1.9, WHITE)
        ell(cv, bt, sgn * 29, 4, 8, 5, PINK)
    shape(cv, bt, [(-8, 6), (8, 6), (6, 13), (0, 18), (-6, 13)], (142, 36, 64), (107, 26, 48), 1.8, smooth=True, n=6)
    ell(cv, bt, 0, 14, 4.2, 2.6, (255, 127, 147))
    stroke(cv, bt, [(-12, -30), (-6, -33), (-1, -31)], HAIR, 2.4, smooth=True)
    stroke(cv, bt, [(1, -31), (6, -33), (12, -30)], HAIR, 2.4, smooth=True)
    return cv.img


# ---------- exportação ----------
SCENES = {
    "hero": (scene_hero, 28, 70, (720, 380)),
    "convite": (scene_stand, 24, 75, (360, 520)),
    "sugestoes": (scene_bottle, 24, 75, (360, 520)),
    "recados": (scene_letter, 24, 75, (360, 520)),
}


def frames_of(name):
    fn, n, dur, (w, h) = SCENES[name]
    return [fn(i / n).resize((w, h), Image.LANCZOS).convert("RGB") for i in range(n)], dur


def save_gif(name, out):
    fr, dur = frames_of(name)
    # paleta global a partir de alguns quadros
    sheet = Image.new("RGB", (fr[0].width, fr[0].height * 4))
    for k in range(4):
        sheet.paste(fr[k * len(fr) // 4], (0, k * fr[0].height))
    pal = sheet.quantize(colors=192, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]
    q[0].save(out, save_all=True, append_images=q[1:], duration=dur, loop=0, optimize=False, disposal=1)
    print(name, os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "still":
        os.makedirs(os.path.join(here, "previa"), exist_ok=True)
        for name, (fn, n, dur, (w, h)) in SCENES.items():
            fn(0.25).resize((w, h), Image.LANCZOS).convert("RGB").save(os.path.join(here, "previa", name + ".png"))
        print("ok")
    else:
        out = os.path.join(here, "..", "assets")
        os.makedirs(out, exist_ok=True)
        for name in SCENES:
            save_gif(name, os.path.join(out, name + ".gif"))
        baby_favicon(os.path.join(out, "favicon.png"))
