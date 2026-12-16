import sys, os, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
SH = "/home/claude/vid/shots"
FD = "/usr/share/fonts/opentype/inter/"
F_BLACK = FD + "InterDisplay-Black.otf"
F_XB = FD + "InterDisplay-ExtraBold.otf"
F_MED = FD + "Inter-Medium.otf"
F_SEMI = FD + "Inter-SemiBold.otf"
WHITE = (255, 255, 255); GREEN = (74, 222, 128); MINT = (220, 247, 233)
DARKG = (14, 61, 40); GREY = (170, 190, 182)

def font(p, s): return ImageFont.truetype(p, s)
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def eo3(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def eback(x, k=1.7):
    x = clamp(x); return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2
def prog(t, a, d): return clamp((t - a) / d)
def lerp(a, b, u): return a + (b - a) * u

# ---------- background ----------
def make_bg():
    y = np.linspace(0, 1, H)[:, None]
    top = np.array([12, 20, 30.]); bot = np.array([10, 38, 28.])
    g = top * (1 - y[..., None]) + bot * y[..., None]
    g = np.broadcast_to(g, (H, W, 3)).copy()
    # soft glows
    yy, xx = np.mgrid[0:H, 0:W]
    for cx, cy, r, col, k in [(200, 500, 700, (40, 160, 100), .35), (950, 1500, 800, (30, 120, 90), .30)]:
        d = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r / 2.2)))
        g += d[..., None] * np.array(col) * k
    return np.clip(g, 0, 255).astype(np.uint8)
BG = make_bg()

# ---------- blit helpers ----------
def blit(dst, rgba, x, y, a=1.0):
    """alpha-composite RGBA uint8 onto dst (RGB uint8) at top-left (x,y)."""
    if a <= 0: return
    x, y = int(round(x)), int(round(y))
    h, w = rgba.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x0 >= x1 or y0 >= y1: return
    s = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    al = s[..., 3:4].astype(np.float32) * (a / 255.)
    d = dst[y0:y1, x0:x1]
    d[:] = (d * (1 - al) + s[..., :3] * al).astype(np.uint8)

def scaled(rgba, s):
    if abs(s - 1) < 1e-3: return rgba
    h, w = rgba.shape[:2]
    return cv2.resize(rgba, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)

def blit_c(dst, rgba, cx, cy, a=1., s=1.):
    r = scaled(rgba, s); blit(dst, r, cx - r.shape[1] / 2, cy - r.shape[0] / 2, a)

# ---------- text ----------
def text_rgba(segs, fnt, spacing=0, shadow=True):
    """segs: list of (text,color). returns RGBA numpy."""
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    widths = [d.textlength(t, font=fnt) + spacing * len(t) for t, _ in segs]
    asc, desc = fnt.getmetrics()
    w = int(sum(widths)) + 40; h = asc + desc + 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    x = 20
    for (t, c), wd in zip(segs, widths):
        if spacing:
            for ch in t:
                dr.text((x, 20), ch, font=fnt, fill=c + (255,)); x += d.textlength(ch, font=fnt) + spacing
        else:
            dr.text((x, 20), t, font=fnt, fill=c + (255,)); x += wd
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        a = im.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .55))
        sh.putalpha(a); sh.alpha_composite(im); im = sh
    return np.array(im)

class Title:
    """Headline lines + subtitle, centered, animated in line by line."""
    def __init__(self, lines, sub=None, y=270, size=96, t0=0.15):
        f = font(F_XB, size)
        self.L = [text_rgba(l, f) for l in lines]
        self.S = text_rgba([(sub, GREY)], font(F_MED, 40)) if sub else None
        self.y = y; self.lh = int(size * 1.08); self.t0 = t0
    def draw(self, fr, t):
        y = self.y
        for i, im in enumerate(self.L):
            u = eo3(prog(t, self.t0 + i * .09, .5))
            blit(fr, im, W / 2 - im.shape[1] / 2, y + (1 - u) * 50, u); y += self.lh
        if self.S is not None:
            u = eo3(prog(t, self.t0 + .3, .5))
            blit(fr, self.S, W / 2 - self.S.shape[1] / 2, y + 14 + (1 - u) * 30, u)

def scrim(fr, h=760, k=.82):
    a = (np.linspace(k, 0, h) ** 1.3)[:, None, None]
    fr[:h] = (fr[:h] * (1 - a) + np.array([8, 16, 22]) * a).astype(np.uint8)

# ---------- phone ----------
SHOTS = {k: cv2.cvtColor(cv2.imread(f"{SH}/{k}.png"), cv2.COLOR_BGR2RGB) for k in
         ["A_top", "B_search", "C_ivory", "D_grape", "E_varietes", "F_form"]}
SW, SHh = 1170, 2532; BZ = 34; PW, PH = SW + 2 * BZ, SHh + 2 * BZ

def rr_mask(w, h, r, ss=2):
    im = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), r * ss, fill=255)
    return np.array(im.resize((w, h), Image.LANCZOS))

BODY_A = rr_mask(PW, PH, 170)
SCR_A = rr_mask(SW, SHh, 138).astype(np.float32)[..., None] / 255.
body = np.zeros((PH, PW, 3), np.uint8); body[:] = (24, 27, 32)
inner = rr_mask(PW - 8, PH - 8, 166)
body[4:-4, 4:-4][inner > 128] = (8, 9, 11)
# small side buttons look + rim highlight
rim = cv2.Canny(BODY_A, 50, 150); body[rim > 0] = (70, 76, 84)
SHADOW = cv2.GaussianBlur(cv2.resize(BODY_A, (PW // 4, PH // 4)), (0, 0), 14)

def phone_rgba(screen):
    p = np.dstack([body.copy(), BODY_A])
    reg = p[BZ:BZ + SHh, BZ:BZ + SW, :3]
    reg[:] = (screen * SCR_A + reg * (1 - SCR_A)).astype(np.uint8)
    # notch / dynamic island
    cv2.ellipse(p, (PW // 2, BZ + 46), (120, 30), 0, 0, 360, (0, 0, 0, 255), -1, cv2.LINE_AA)
    return p

def draw_phone(fr, screen, s, cx, cy, ang=0., anchor=None, a=1.):
    """anchor: point in screenshot coords placed at (cx,cy). default = phone center."""
    p = phone_rgba(screen)
    q = np.array([PW / 2, PH / 2]) if anchor is None else np.array([anchor[0] + BZ, anchor[1] + BZ])
    c, sn = math.cos(math.radians(ang)) * s, math.sin(math.radians(ang)) * s
    M = np.array([[c, -sn, cx - (c * q[0] - sn * q[1])], [sn, c, cy - (sn * q[0] + c * q[1])]])
    # shadow
    Ms = M.copy(); Ms[:, :2] *= 4; Ms[0, 2] += 18 * s / .5; Ms[1, 2] += 40 * s / .5
    sh = cv2.warpAffine(SHADOW, Ms, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255. * .65 * a
    fr[:] = (fr * (1 - sh)).astype(np.uint8)
    wp = cv2.warpAffine(p, M, (W, H), flags=cv2.INTER_LINEAR if s < .9 else cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))
    al = wp[..., 3:4].astype(np.float32) / 255. * a
    fr[:] = (fr * (1 - al) + wp[..., :3] * al).astype(np.uint8)

def glow_box(img, x0, y0, x1, y1, u, col=(74, 222, 128), r=28):
    """animated highlight in screenshot coords; u in [0,1] intensity."""
    if u <= 0: return
    m = 60
    X0, Y0, X1, Y1 = max(x0 - m, 0), max(y0 - m, 0), min(x1 + m, img.shape[1]), min(y1 + m, img.shape[0])
    roi = img[Y0:Y1, X0:X1]
    ov = np.zeros_like(roi)
    cv2.rectangle(ov, (x0 - X0, y0 - Y0), (x1 - X0, y1 - Y0), col, 26, cv2.LINE_AA)
    ov = cv2.GaussianBlur(ov, (0, 0), 14)
    roi[:] = cv2.add(roi, (ov * (.9 * u)).astype(np.uint8))
    tmp = roi.copy(); cv2.rectangle(tmp, (x0 - X0, y0 - Y0), (x1 - X0, y1 - Y0), col, 9, cv2.LINE_AA)
    cv2.addWeighted(tmp, u, roi, 1 - u, 0, roi)

def ripple(img, cx, cy, u):
    if not (0 < u < 1): return
    tmp = img.copy()
    cv2.circle(tmp, (cx, cy), int(40 + 160 * eo3(u)), (255, 255, 255), 10, cv2.LINE_AA)
    cv2.circle(tmp, (cx, cy), int(55 * (1 - u) + 10), (255, 255, 255), -1, cv2.LINE_AA)
    cv2.addWeighted(tmp, .55 * (1 - u), img, 1 - .55 * (1 - u), 0, img)

# ---------- pieces ----------
ICON = np.array(Image.open("/mnt/user-data/uploads/growmanager/IconSeul.png").convert("RGBA"))
GLOW = None
def glow_img(rad=330, col=(74, 222, 128)):
    yy, xx = np.mgrid[-rad:rad, -rad:rad]
    a = np.exp(-(xx ** 2 + yy ** 2) / (2 * (rad / 2.6) ** 2))
    im = np.zeros((2 * rad, 2 * rad, 4), np.uint8); im[..., :3] = col; im[..., 3] = (a * 140).astype(np.uint8)
    return im
GLOW = glow_img()

def chip(txt, scale=1.):
    f = font(F_XB, 50)
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    tw = d.textlength(txt, font=f); w, h = int(tw + 70), 96
    im = Image.new("RGBA", (w + 40, h + 50), (0, 0, 0, 0))
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle((20, 30, 20 + w, 30 + h), 48, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(12))
    base = Image.new("RGBA", im.size, (0, 0, 0, 0)); base.putalpha(sh)
    dr = ImageDraw.Draw(base)
    dr.rounded_rectangle((20, 20, 20 + w, 20 + h), 48, fill=MINT + (255,))
    dr.text((20 + 35, 20 + h / 2), txt, font=f, fill=DARKG + (255,), anchor="lm")
    return np.array(base)

LOGO_TXT = text_rgba([("Grow", WHITE), ("Manager", GREEN)], font(F_BLACK, 120))
TOPLABEL = text_rgba([("GROWMANAGER", (150, 230, 180))], font(F_SEMI, 34), spacing=7, shadow=False)

# ---------- scenes ----------
REST = dict(s=.5, cx=540, cy=1235)

def S1(fr, t):
    u = eback(prog(t, .1, .7))
    blit_c(fr, GLOW, 540, 760, eo3(prog(t, 0, .8)), 1 + .05 * math.sin(t * 3))
    blit_c(fr, ICON, 540, 760 + (1 - eo3(prog(t, .1, .7))) * 60, clamp(u * 1.2), .62 * max(u, .01))
    blit_c(fr, TOPLABEL, 540, 330, eo3(prog(t, .5, .5)))
    T1.draw(fr, t)

def S2(fr, t):
    u = eo3(prog(t, .05, 1.0))
    s = REST["s"] + .015 * eio(prog(t, 1, 2.6))
    draw_phone(fr, SHOTS["A_top"], s, 540, REST["cy"] + (1 - u) * 1100, ang=-9 * (1 - u))
    scrim(fr); T2.draw(fr, t)
    for i, (n, lab, x, y) in enumerate([(126, "packs", 250, 1000), (21, "breeders", 830, 1290), (119, "variétés", 260, 1580)]):
        a0 = 1.0 + i * .28
        k = prog(t, a0, .5)
        if k <= 0: continue
        val = int(round(n * eo3(prog(t, a0, .8))))
        blit_c(fr, chip(f"{val} {lab}"), x, y, clamp(k * 2), eback(k, 2.2))

def screen_typing(t):
    """A with search field typing 'Bubble', then crossfade to B."""
    A = SHOTS["A_top"]; B = SHOTS["B_search"]
    k = prog(t, 2.15, .35)
    if k >= 1: return B.copy()
    sc = A.copy()
    if t > 1.05:
        fy0, fy1, fx0, fx1 = 870, 1000, 90, 1080
        sc[fy0:fy1, fx0:fx1] = B[fy0:fy1, fx0:fx1]
        reveal = prog(t, 1.15, .75)
        tx0, tx1 = 196, 352
        cut = int(lerp(tx0, tx1 + 10, reveal))
        sc[890:982, cut:tx1 + 14] = (255, 255, 255)
        if reveal < 1 or int(t * 4) % 2 == 0:
            cv2.rectangle(sc, (cut + 2, 905), (cut + 7, 968), (30, 30, 30), -1)
    if k > 0: sc = cv2.addWeighted(B, k, sc, 1 - k, 0)
    return sc

def S3(fr, t):
    z = eio(prog(t, .25, .85)); zo = eio(prog(t, 2.25, .8))
    s = lerp(lerp(REST["s"], 1.0, z), .66, zo)
    tgt = (585, 935); tgt2 = (585, 1240)
    anc = (lerp(lerp(SW / 2 - 0, tgt[0], z), tgt2[0], zo), lerp(lerp(SHh / 2, tgt[1], z), tgt2[1], zo))
    cy = lerp(lerp(REST["cy"], 1230, z), 1300, zo)
    draw_phone(fr, screen_typing(t), s, 540, cy, anchor=anc)
    scrim(fr); T3.draw(fr, t)

def S4(fr, t):
    sc = SHOTS["D_grape"].copy()
    ripple(sc, 345, 1160, prog(t, 1.35, .6))
    glow_box(sc, 114, 1104, 574, 1216, eo3(prog(t, 1.45, .35)) * (.75 + .25 * math.sin(t * 7)))
    glow_box(sc, 110, 930, 940, 1030, eo3(prog(t, 2.2, .35)) * (.75 + .25 * math.sin(t * 7 + 1)))
    z = eio(prog(t, .3, 1.0))
    s = lerp(REST["s"], .86, z)
    anc = (lerp(SW / 2, 585, z), lerp(SHh / 2, 1120, z))
    draw_phone(fr, sc, s, 540, lerp(REST["cy"], 1290, z), anchor=anc)
    scrim(fr); T4.draw(fr, t)

def S5(fr, t):
    sc = SHOTS["F_form"].copy()
    ripple(sc, 826, 2215, prog(t, 1.9, .6))
    z = eio(prog(t, .2, 2.2))
    u = eo3(prog(t, 0, .7))
    draw_phone(fr, sc, lerp(.5, .6, z), 540 + (1 - u) * 900, lerp(REST["cy"], 1330, z), ang=7 * (1 - u),
               anchor=(SW / 2, lerp(SHh / 2, 1350, z)))
    scrim(fr); T5.draw(fr, t)

def S6(fr, t):
    blit_c(fr, GLOW, 540, 720, eo3(prog(t, 0, .8)), 1.1 + .05 * math.sin(t * 3))
    u = eback(prog(t, .1, .7))
    blit_c(fr, ICON, 540, 720, clamp(u * 1.3), .7 * max(u, .01))
    k = eo3(prog(t, .45, .6))
    blit_c(fr, LOGO_TXT, 540, 1060 + (1 - k) * 40, k)
    k2 = eo3(prog(t, .8, .6))
    blit_c(fr, TAG, 540, 1185 + (1 - k2) * 30, k2)
    k3 = eback(prog(t, 1.3, .6))
    blit_c(fr, CTA, 540, 1360, clamp(k3 * 1.5), max(k3, .01) * (1 + .03 * math.sin(t * 6)))

T1 = Title([[("Tes graines,", WHITE)], [("enfin bien ", WHITE), ("rangées.", GREEN)]], y=1010, size=100, t0=.45)
T2 = Title([[("Toute ta ", WHITE), ("collection", GREEN)], [("dans ta poche.", WHITE)]],
           "Packs, breeders, variétés : tout au même endroit.", y=250)
T3 = Title([[("Retrouve tout", WHITE)], [("en ", WHITE), ("1 seconde.", GREEN)]],
           "Par breeder, variété ou croisement.", y=250)
T4 = Title([[("Suivi graine", WHITE)], [("par ", WHITE), ("graine.", GREEN)]],
           "Une graine utilisée ? Un clic, le stock suit.", y=250)
T5 = Title([[("Un nouveau pack ?", WHITE)], [("10 ", GREEN), ("secondes.", WHITE)]],
           "Breeder, floraison, prix, fournisseur… c'est noté.", y=250)
TAG = text_rgba([("Ta culture, sous contrôle.", (200, 220, 210))], font(F_MED, 50))
CTA = chip("Lien en bio  →")

SCENES = [(S1, 2.6), (S2, 3.6), (S3, 3.5), (S4, 3.5), (S5, 2.9), (S6, 3.0)]
XF = 8  # crossfade frames at start of each scene (from previous scene's last frame)

def frame(i, t):
    fr = BG.copy(); SCENES[i][0](fr, t); return fr

def render_scene(i, out):
    fn, dur = SCENES[i]; n = int(round(dur * FPS))
    prev = frame(i - 1, SCENES[i - 1][1] - 1 / FPS) if i > 0 else None
    tmp = out[:-4] + ".part.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                          "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(n):
        fr = frame(i, f / FPS)
        if prev is not None and f < XF:
            k = eio((f + 1) / (XF + 1)); fr = cv2.addWeighted(fr, k, prev, 1 - k, 0)
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for a in sys.argv[2:]:
            i, t = a.split(":"); i = int(i); t = float(t)
            cv2.imwrite(f"/home/claude/vid/still_{i}_{t}.jpg", cv2.cvtColor(frame(i, t), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
    else:
        render_scene(int(sys.argv[2]), f"/home/claude/vid/scene{sys.argv[2]}.mp4")
