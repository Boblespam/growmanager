import sys
sys.path.insert(0, "/home/claude/vid")
import lib_story
from lib_story import *

D = "/home/claude/vid/histo"
load_shots(D, ["h_0", "wh_0", "wh_right", "hd_0", "hd_2", "w_top", "w_rend", "cmpv_5"])
for _k, _v in SHOTS.items():
    if _v.shape[:2] != (2532, 1170): SHOTS[_k] = cv2.resize(_v, (1170, 2532), interpolation=cv2.INTER_CUBIC)
N = lambda *v: tuple(int(round(x * 3)) for x in v)
def pulse(t, o=0): return .75 + .25 * math.sin(t * 7 + o)
def g(sc, box, t, t0, o=0): glow_box(sc, *N(*box), eo3(prog(t, t0, .35)) * pulse(t, o))

def seq(t, parts, fade=.35):
    imgs = []
    for ts, name, gl in parts:
        sc = SHOTS[name].copy()
        for j, (box, t0) in enumerate(gl): g(sc, box, t, t0, j)
        imgs.append((ts, sc))
    cur = imgs[0][1]
    for ts, sc in imgs[1:]:
        k = prog(t, ts, fade)
        if k <= 0: break
        cur = sc if k >= 1 else cv2.addWeighted(sc, eio(k), cur, 1 - eio(k), 0)
    return cur

lib_story.TAG = text_rgba([("Chaque culture améliore la suivante.", (200, 220, 210))], font(F_MED, 48))

T0 = Title([[("Depuis 2015,", WHITE)], [("tout est ", WHITE), ("là.", GREEN)]], y=1010, size=100, t0=.45)
T1 = Title([[("Ton historique", WHITE)], [("complet.", GREEN)]],
           "Toutes tes cultures, même les plus anciennes.", y=250)
T2 = Title([[("Chaque culture,", WHITE)], [("ses ", WHITE), ("chiffres.", GREEN)]],
           "Durée, lampe, substrat, récolte, g/W, coût au gramme.", y=250)
T3 = Title([[("Le bilan", WHITE)], [("de chaque ", WHITE), ("run.", GREEN)]],
           "Plants, récolte, g/W, €/g : tout est calculé.", y=250)
T4 = Title([[("Ta meilleure", WHITE)], [("plante, ", WHITE), ("repérée.", GREEN)]],
           "Détail plante par plante, et l'écart entre elles.", y=250)
T5 = Title([[("Compare", WHITE)], [("tes ", WHITE), ("cultures.", GREEN)]],
           "Aptus ou sol vivant, 550 W ou 245 W : qui gagne ?", y=250)
T6 = Title([[("Visualise", WHITE)], [("l'", WHITE), ("écart.", GREEN)]],
           "Arrosages et coûts, courbe contre courbe.", y=250)

def S1(fr, t):
    sc = SHOTS["h_0"].copy()
    g(sc, (16, 235, 186, 312), t, 1.1); g(sc, (203, 235, 373, 312), t, 1.3, 1)
    g(sc, (16, 329, 186, 406), t, 1.5, 2); g(sc, (203, 329, 373, 406), t, 1.7, 3); g(sc, (16, 423, 186, 500), t, 1.9, 4)
    u = eo3(prog(t, .05, .9))
    if t < 1.0:
        draw_phone(fr, sc, .5, 540, 1235 + (1 - u) * 1100, ang=-9 * (1 - u))
    else:
        zoom_phone(fr, sc, t, 1.0, .8, .78, N(195, 370), 1220)
    scrim(fr); T1.draw(fr, t)
    chips_pop(fr, t, [(26, " cultures", 760, 1600), ("7,4", " kg récoltés", 330, 1800)], start=2.2, step=.3)

def S2(fr, t):
    sc = seq(t, [(0, "wh_0", [((8, 362, 382, 396), .9)]),
                 (1.5, "wh_right", [((218, 342, 340, 792), 1.9), ((8, 362, 382, 396), 1.9)])], fade=.5)
    zoom_phone(fr, sc, t, .2, 1.0, 1.15, N(265, 470), 1300)
    scrim(fr); T2.draw(fr, t)

def S3(fr, t):
    sc = SHOTS["hd_0"].copy()
    g(sc, (40, 415, 352, 590), t, 1.1)
    ripple(sc, *N(268, 270), prog(t, .5, .5))
    zoom_phone(fr, sc, t, .2, 1.0, .82, N(195, 420), 1300)
    scrim(fr); T3.draw(fr, t)

def S4(fr, t):
    sc = SHOTS["hd_2"].copy()
    g(sc, (40, 634, 352, 726), t, 1.0)
    zoom_phone(fr, sc, t, .1, 1.0, .82, N(195, 560), 1250)
    scrim(fr); T4.draw(fr, t)
    chips_pop(fr, t, [("59", " g · Lemon Tree 2.0", 540, 1830)], start=1.6)

def S5(fr, t):
    sc = seq(t, [(0, "w_top", [((28, 218, 362, 246), .8), ((28, 485, 362, 556), 1.3)]),
                 (1.9, "w_rend", [((35, 276, 363, 350), 2.2), ((35, 455, 363, 520), 2.6)])], fade=.4)
    z = eio(prog(t, .2, 1.0)); k = eio(prog(t, 1.9, .4))
    draw_phone(fr, sc, lerp(.5, 1.0, z), 540, lerp(1235, 1300, z),
               anchor=(lerp(SW / 2, 585, z), lerp(SHh / 2, lerp(1150, 1200, k), z)))
    scrim(fr); T5.draw(fr, t)

def S6(fr, t):
    sc = SHOTS["cmpv_5"].copy()
    # courbes qui se dessinent : masque gauche -> droite sur la zone du graphe
    u = eo3(prog(t, .4, 1.6))
    x0, y0, x1, y1 = N(93, 420, 312, 612)
    cut = int(lerp(x0, x1, u))
    if cut < x1:
        reg = sc[y0:y1, cut:x1]
        hsv = cv2.cvtColor(reg, cv2.COLOR_RGB2HSV)
        m = (hsv[..., 1] > 90) & (hsv[..., 2] > 80)
        reg[m] = sc[N(0, 380)[1], N(60, 0)[0]]
    g(sc, (40, 335, 350, 715), t, 2.1)
    zoom_phone(fr, sc, t, .1, .8, .82, N(195, 520), 1260)
    scrim(fr); T6.draw(fr, t)

SCENES = [(S_intro(T0), 2.6), (S1, 3.6), (S2, 3.6), (S3, 3.1), (S4, 3.0), (S5, 3.9), (S6, 3.2), (S_outro, 3.0)]
if __name__ == "__main__":
    run(SCENES, D, sys.argv)
