import sys
sys.path.insert(0, "/home/claude/vid")
import lib_story
from lib_story import *

D = "/home/claude/vid/stock"
load_shots(D, ["cult_terminees_0", "stock_0", "o_search2", "o_origine"])
N = lambda *v: tuple(int(round(x * 3)) for x in v)
def pulse(t, o=0): return .75 + .25 * math.sin(t * 7 + o)

lib_story.TAG = text_rgba([("De la graine au bocal.", (200, 220, 210))], font(F_MED, 50))

T0 = Title([[("De la plante", WHITE)], [("au ", WHITE), ("bocal.", GREEN)]], y=1010, size=100, t0=.45)
T1 = Title([[("Récolte ", WHITE), ("terminée ?", GREEN)]],
           "Ta culture se clôture, tes plantes passent au séchage.", y=280)
T2 = Title([[("Tout ", WHITE), ("s'enchaîne.", GREEN)]],
           "Chaque étape est datée et reliée à sa plante.", y=280)
T3 = Title([[("Ton stock,", WHITE)], [("au ", WHITE), ("gramme près.", GREEN)]],
           "Fleur, hash, rosin : tout est pesé et rangé.", y=250)
T4 = Title([[("Chaque bocal", WHITE)], [("sait d'où il ", WHITE), ("vient.", GREEN)]],
           "Plante et culture d'origine, directement dans la liste.", y=250)
T5 = Title([[("Traçabilité", WHITE)], [("de A à ", WHITE), ("Z.", GREEN)]],
           "Culture, plante, récolte, séchage, curing : tout est lié.", y=250)

def S1(fr, t):
    sc = SHOTS["cult_terminees_0"].copy()
    glow_box(sc, *N(30, 520, 360, 552), eo3(prog(t, 1.3, .35)) * pulse(t))
    ripple(sc, *N(195, 440), prog(t, 2.3, .6))
    u = eo3(prog(t, .05, .9))
    if t < 1.0:
        draw_phone(fr, sc, .5, 540, 1235 + (1 - u) * 1100, ang=-9 * (1 - u))
    else:
        zoom_phone(fr, sc, t, 1.0, .8, .78, N(195, 450), 1250)
    scrim(fr); T1.draw(fr, t)

# --- S2 : timeline graphique ---
STEPS = [("Culture", "Multivar x14 · 14 plantes", GREEN),
         ("Récolte", "Starfire OG #2 · 22 avril", (251, 191, 36)),
         ("Séchage", "22 → 30 avril", (96, 165, 250)),
         ("Curing", "30 avril · 29,0 g", (192, 132, 252)),
         ("Bocal", "VioletGlass #21 · en stock", MINT)]
F_ST = font(F_XB, 64); F_SD = font(F_MED, 40)
ST_L = [(text_rgba([(a, WHITE)], F_ST), text_rgba([(b, GREY)], F_SD)) for a, b, _ in STEPS]
Y0, DY, CX = 720, 245, 230
def S2(fr, t):
    T2.draw(fr, t)
    n = len(STEPS)
    for i, (_, _, col) in enumerate(STEPS):
        a0 = .5 + i * .42
        # line to next node
        if i < n - 1:
            lu = eio(prog(t, a0 + .15, .35))
            if lu > 0:
                cv2.line(fr, (CX, Y0 + i * DY + 52), (CX, int(Y0 + i * DY + 52 + lu * (DY - 104))), (70, 90, 85), 8, cv2.LINE_AA)
        k = prog(t, a0, .45)
        if k <= 0: continue
        cy = Y0 + i * DY; r = int(46 * eback(k, 2.0))
        if r > 0:
            R = 140; y0 = cy - R
            ov = np.zeros((2 * R, 2 * R, 3), np.uint8)
            cv2.circle(ov, (R, R), r + 26, col, -1, cv2.LINE_AA)
            ov = cv2.GaussianBlur(ov, (0, 0), 18)
            roi = fr[y0:y0 + 2 * R, CX - R:CX + R]
            roi[:] = cv2.add(roi, (ov * (.45 * clamp(k * 2))).astype(np.uint8))
            cv2.circle(fr, (CX, cy), r, col, -1, cv2.LINE_AA)
            cv2.circle(fr, (CX, cy), max(r - 16, 1), (12, 22, 26), -1, cv2.LINE_AA)
            cv2.circle(fr, (CX, cy), max(r - 30, 1), col, -1, cv2.LINE_AA)
        u = eo3(k)
        a, b = ST_L[i]
        blit(fr, a, 310 + (1 - u) * 60, cy - 70, u)
        blit(fr, b, 312 + (1 - u) * 60, cy + 4, u)

def S3(fr, t):
    sc = SHOTS["stock_0"].copy()
    glow_box(sc, *N(110, 80, 246, 118), eo3(prog(t, 1.1, .35)) * pulse(t))
    for i, box in enumerate([(406, 283, 578, 396), (592, 283, 764, 396), (406, 410, 578, 522)]):
        glow_box(sc, *N(box[0] - 390, box[1], box[2] - 390, box[3]), eo3(prog(t, 1.7 + i * .25, .3)) * pulse(t, i))
    zoom_phone(fr, sc, t, .2, 1.0, .78, N(195, 300), 1200)
    scrim(fr); T3.draw(fr, t)
    chips_pop(fr, t, [("352,8", " g au total", 770, 1530), (28, " lots en stock", 330, 1800)], start=1.4, step=.3)

def S4(fr, t):
    sc = SHOTS["o_search2"].copy()
    glow_box(sc, *N(20, 618, 370, 712), eo3(prog(t, 1.2, .35)) * pulse(t))
    ripple(sc, *N(120, 665), prog(t, 2.3, .6))
    zoom_phone(fr, sc, t, .2, 1.0, .82, N(195, 600), 1320)
    scrim(fr); T4.draw(fr, t)

def S5(fr, t):
    sc = SHOTS["o_origine"].copy()
    u = eo3(prog(t, 0, .55))
    glow_box(sc, *N(20, 332, 370, 557), eo3(prog(t, 1.2, .35)) * pulse(t))
    glow_box(sc, *N(28, 488, 362, 532), eo3(prog(t, 2.0, .35)) * pulse(t, 1))
    zoom_phone(fr, sc, t, .5, 1.0, .82, N(195, 420), 1290, cy0=1235 + (1 - u) * 300)
    scrim(fr); T5.draw(fr, t)
    chips_pop(fr, t, [("29,0", " g récoltés", 290, 1640), ("1", " plante · 1 culture", 720, 1790)], start=1.6, step=.3)

SCENES = [(S_intro(T0), 2.6), (S1, 3.5), (S2, 3.6), (S3, 3.4), (S4, 3.4), (S5, 3.8), (S_outro, 3.0)]
if __name__ == "__main__":
    run(SCENES, D, sys.argv)
