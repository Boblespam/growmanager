import sys
sys.path.insert(0, "/home/claude/vid")
import lib_story
from lib_story import *

D = "/home/claude/vid/classement"
load_shots(D, ["cl_top", "cl_sort_rendement", "cl_sort_rosin", "cl_sort_hash", "cl_sort_germination", "cl_det_0", "cl_rate_1"])
N = lambda *v: tuple(int(round(x * 3)) for x in v)
def pulse(t, o=0): return .75 + .25 * math.sin(t * 7 + o)
def g(sc, box, t, t0, o=0): glow_box(sc, *N(*box), eo3(prog(t, t0, .35)) * pulse(t, o))

T0 = Title([[("Quelle variété", WHITE)], [("garder ", WHITE), ("?", GREEN)]], y=1010, size=100, t0=.45)
T1 = Title([[("Le classement,", WHITE)], [("calculé ", WHITE), ("pour toi.", GREEN)]],
           "Rendement, rosin, hash, germination, notes.", y=250)
T2 = Title([[("Trie comme", WHITE)], [("tu ", WHITE), ("veux.", GREEN)]],
           "Notes, rendement par pied, rosin, hash, germination.", y=250)
T3 = Title([[("Chaque variété,", WHITE)], [("sa fiche ", WHITE), ("complète.", GREEN)]],
           "Rendement par contenant, rosin, hash, germination.", y=250)
T4 = Title([[("Tes notes de", WHITE)], [("dégustation.", GREEN)]],
           "Goût, odeur, texture, facilité d'extraction.", y=250)
T5 = Title([[("Note en", WHITE)], [("quelques ", WHITE), ("clics.", GREEN)]],
           "Des étoiles, des observations, et c'est classé.", y=250)

def S1(fr, t):
    sc = SHOTS["cl_top"].copy()
    g(sc, (16, 345, 373, 437), t, 1.1); g(sc, (16, 439, 373, 530), t, 1.35, 1); g(sc, (16, 532, 373, 624), t, 1.6, 2)
    u = eo3(prog(t, .05, .9))
    if t < 1.0:
        draw_phone(fr, sc, .5, 540, 1235 + (1 - u) * 1100, ang=-9 * (1 - u))
    else:
        zoom_phone(fr, sc, t, 1.0, .8, .78, N(195, 470), 1270)
    scrim(fr); T1.draw(fr, t)
    chips_pop(fr, t, [(60, " variétés", 290, 1720), (42, " notées", 800, 1840)], start=2.0, step=.3)

SORTS = [("cl_top", "Par note"), ("cl_sort_rendement", "Par rendement / pied"), ("cl_sort_rosin", "Par rendement rosin"),
         ("cl_sort_hash", "Par rendement hash"), ("cl_sort_germination", "Par germination")]
SORT_CHIPS = [chip(lbl) for _, lbl in SORTS]
def S2(fr, t):
    T0s, STEP = .5, .62
    idx = int(clamp((t - T0s) / STEP, 0, len(SORTS) - 1))
    k = prog(t, T0s + idx * STEP, .22)
    cur = SHOTS[SORTS[idx][0]].copy()
    if idx > 0 and k < 1:
        prev = SHOTS[SORTS[idx - 1][0]]
        cur = cv2.addWeighted(cur, eio(k), prev, 1 - eio(k), 0)
    g(cur, (16, 286, 373, 321), t, .2)
    g(cur, (16, 345, 373, 423 if SORTS[idx][0] == 'cl_sort_rendement' else 437), t, .4, 1)
    draw_phone(fr, cur, .78, 540, 1270, anchor=N(195, 420))
    scrim(fr); T2.draw(fr, t)
    if t > T0s - .1:
        c = SORT_CHIPS[idx]; kk = prog(t, T0s + idx * STEP - .05, .3)
        blit_c(fr, c, 540, 1760, clamp(kk * 2), eback(kk, 2.0))

def S3(fr, t):
    sc = SHOTS["cl_det_0"].copy()
    g(sc, (30, 245, 355, 340), t, 1.0); g(sc, (30, 358, 355, 464), t, 1.8, 1)
    zoom_phone(fr, sc, t, .2, 1.0, .82, N(195, 330), 1250)
    scrim(fr); T3.draw(fr, t)

def S4(fr, t):
    sc = SHOTS["cl_det_0"].copy()
    g(sc, (30, 482, 355, 614), t, .7); g(sc, (30, 654, 355, 728), t, 1.6, 1)
    z = eio(prog(t, 0, 1.0))
    draw_phone(fr, sc, .82, 540, lerp(1250, 1300, z), anchor=(585, lerp(990, 1800, z)))
    scrim(fr); T4.draw(fr, t)

# --- S5 : étoiles qui se remplissent ---
RATE = SHOTS["cl_rate_1"]
STAR_X = [77, 115, 153, 191, 229]; STAR_Y = [255, 329, 403, 477]; TARGET = [5, 4, 5, 4]
CARD_BG = tuple(int(v) for v in RATE[N(0, 450)[1], N(300, 0)[0]])
def star_pts(cx, cy, R, r):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = R if i % 2 == 0 else r
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return np.array(pts, np.int32)
F_VAL = font(F_XB, 52)
VALS = {n: np.array(text_rgba([(f"{n},0", (250, 204, 21))], F_VAL, shadow=False)) for n in (4, 5)}
def S5(fr, t):
    sc = RATE.copy()
    for row, (y, n) in enumerate(zip(STAR_Y, TARGET)):
        for j in range(n):
            k = prog(t, .9 + row * .45 + j * .07, .2)
            if k <= 0: continue
            cx, cy = N(STAR_X[j], y)
            s = eback(k, 2.5)
            cv2.fillPoly(sc, [star_pts(cx, cy, 40 * s, 17 * s)], (250, 204, 21), cv2.LINE_AA)
        kv = prog(t, .9 + row * .45 + n * .07, .2)
        if kv > 0:
            x0, y0 = N(255, y - 14); x1, y1 = N(330, y + 14)
            sc[y0:y1, x0:x1] = CARD_BG
            v = VALS[n]; blit_on = sc
            hh, ww = v.shape[:2]; yy = (y0 + y1) // 2 - hh // 2
            a = v[..., 3:4].astype(np.float32) / 255. * kv
            reg = sc[yy:yy + hh, x0:x0 + ww]
            reg[:] = (reg * (1 - a[:reg.shape[0], :reg.shape[1]]) + v[:reg.shape[0], :reg.shape[1], :3] * a[:reg.shape[0], :reg.shape[1]]).astype(np.uint8)
    ripple(sc, *N(1465 - 1170, 768), prog(t, 2.9, .5))
    zoom_phone(fr, sc, t, .1, .7, .8, N(195, 380), 1260)
    scrim(fr); T5.draw(fr, t)

SCENES = [(S_intro(T0), 2.6), (S1, 3.6), (S2, 3.8), (S3, 3.2), (S4, 2.8), (S5, 3.6), (S_outro, 3.0)]
if __name__ == "__main__":
    run(SCENES, D, sys.argv)
