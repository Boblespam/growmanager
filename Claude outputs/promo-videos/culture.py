import sys
sys.path.insert(0, "/home/claude/vid")
from lib_story import *

load_shots("/home/claude/vid/culture", ["x_culture_full", "d_0", "d_1", "d_2", "t_Plantes_1", "t_Stats_2", "x_suivi-constantes_full"])
N = lambda *v: tuple(int(round(x * 3)) for x in v)   # css px -> screenshot px

def pulse(t): return .75 + .25 * math.sin(t * 7)

T0 = Title([[("Ta culture,", WHITE)], [("au jour le ", WHITE), ("jour.", GREEN)]], y=1010, size=100, t0=.45)
T1 = Title([[("Chaque culture,", WHITE)], [("d'un ", WHITE), ("coup d'œil.", GREEN)]],
           "Stade, jours, plantes, fenêtre de récolte.", y=250)
T2 = Title([[("Tout est ", WHITE), ("daté.", GREEN)]],
           "Arrosages, engrais, training, photos : au calendrier.", y=280)
T3 = Title([[("Tu sais quand", WHITE)], [("récolter.", GREEN)]],
           "Fenêtre de récolte calculée pour chaque variété.", y=250)
T4 = Title([[("Chaque plante", WHITE)], [("a son ", WHITE), ("histoire.", GREEN)]],
           "Stade, clones, boutures, notes… plante par plante.", y=250)
T5 = Title([[("Les stats", WHITE)], [("qui vont ", WHITE), ("avec.", GREEN)]],
           "Arrosages, engrais, croissance, coûts.", y=250)
T6 = Title([[("Le climat", WHITE)], [("en ", WHITE), ("direct.", GREEN)]],
           "Température, humidité, VPD depuis tes capteurs.", y=250)

def S1(fr, t):
    A = SHOTS["x_culture_full"]; B = SHOTS["d_0"]
    k = prog(t, 1.25, .35)
    if k < 1:
        sc = A.copy(); ripple(sc, *N(183, 430), prog(t, .8, .6))
        if k > 0: sc = cv2.addWeighted(B, k, sc, 1 - k, 0)
    else:
        sc = B.copy()
        glow_box(sc, *N(16, 522, 188, 602), eo3(prog(t, 2.7, .35)) * pulse(t))
    u = eo3(prog(t, .05, .9))
    if t < 1.7:
        draw_phone(fr, sc, .5, 540, 1235 + (1 - u) * 1100, ang=-9 * (1 - u))
    else:
        zoom_phone(fr, sc, t, 1.7, .9, .82, N(195, 500), 1240)
    scrim(fr); T1.draw(fr, t)

def S2(fr, t):
    sc = SHOTS["d_1"].copy()
    glow_box(sc, *N(18, 318, 371, 398), eo3(prog(t, 1.3, .35)) * pulse(t))
    ripple(sc, *N(237, 414), prog(t, 2.1, .6))
    zoom_phone(fr, sc, t, .2, 1.0, .86, N(195, 440), 1250)
    scrim(fr); T2.draw(fr, t)

def S3(fr, t):
    sc = SHOTS["d_2"].copy()
    glow_box(sc, *N(24, 288, 366, 320), eo3(prog(t, 1.2, .3)) * pulse(t))
    glow_box(sc, *N(24, 324, 366, 368), eo3(prog(t, 1.6, .3)) * pulse(t + 1))
    glow_box(sc, *N(24, 376, 366, 404), eo3(prog(t, 2.0, .3)) * pulse(t + 2))
    zoom_phone(fr, sc, t, .2, 1.0, .84, N(195, 420), 1260)
    scrim(fr); T3.draw(fr, t)

def S4(fr, t):
    sc = SHOTS["t_Plantes_1"].copy()
    glow_box(sc, *N(26, 250, 361, 414), eo3(prog(t, 1.2, .35)) * pulse(t))
    glow_box(sc, *N(26, 435, 361, 689), eo3(prog(t, 2.0, .35)) * pulse(t + 1))
    zoom_phone(fr, sc, t, .2, 1.0, .76, N(195, 470), 1270)
    scrim(fr); T4.draw(fr, t)

STATS = SHOTS["t_Stats_2"]
BAR_X0, BAR_X1, BAR_Y0, BAR_Y1 = N(80, 345, 488, 656)
BGCOL = STATS[N(0, 480)[1], N(30, 0)[0]].copy()
def S5(fr, t):
    sc = STATS.copy()
    u = eo3(prog(t, .5, 1.4))
    cut = int(lerp(BAR_Y1, BAR_Y0, u))
    if cut > BAR_Y0:
        region = sc[BAR_Y0:cut, BAR_X0:BAR_X1]
        # hide bar pixels (bright, saturated) above the growing line
        hsv = cv2.cvtColor(region, cv2.COLOR_RGB2HSV)
        m = (hsv[..., 1] > 80) & (hsv[..., 2] > 90)
        region[m] = BGCOL
    zoom_phone(fr, sc, t, .2, .9, .84, N(195, 575), 1310)
    scrim(fr); T5.draw(fr, t)

def S6(fr, t):
    sc = SHOTS["x_suivi-constantes_full"].copy()
    glow_box(sc, *N(15, 260, 371, 392), eo3(prog(t, 1.0, .35)) * pulse(t))
    zoom_phone(fr, sc, t, .2, 1.0, .72, N(195, 380), 1300)
    scrim(fr); T6.draw(fr, t)
    chips_pop(fr, t, [("21,3", " °C", 250, 1560), ("56", " % HR", 820, 1700), ("0,99", " kPa VPD", 330, 1840)], start=1.4, step=.25)

SCENES = [(S_intro(T0), 2.6), (S1, 3.9), (S2, 3.3), (S3, 3.3), (S4, 3.3), (S5, 3.3), (S6, 3.4), (S_outro, 3.0)]
if __name__ == "__main__":
    run(SCENES, "/home/claude/vid/culture", sys.argv)
