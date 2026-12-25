import sys
sys.path.insert(0, "/home/claude/vid")
import lib_story
from lib_story import *

D = "/home/claude/vid/extr"
load_shots(D, ["extractions_0", "new_1", "det_0", "extractions-hash_0", "statistiques_4", "statistiques_5", "classement-varietes_0"])
N = lambda *v: tuple(int(round(x * 3)) for x in v)
def pulse(t, o=0): return .75 + .25 * math.sin(t * 7 + o)
def g(sc, box, t, t0, o=0): glow_box(sc, *N(*box), eo3(prog(t, t0, .35)) * pulse(t, o))

lib_story.TAG = text_rgba([("De la graine à l'extraction.", (200, 220, 210))], font(F_MED, 50))

T0 = Title([[("Tes extractions,", WHITE)], [("enfin ", WHITE), ("mesurées.", GREEN)]], y=1010, size=100, t0=.45)
T1 = Title([[("Rosin & hash,", WHITE)], [("tout est ", WHITE), ("noté.", GREEN)]],
           "Chaque pressage enregistré, avec son rendement.", y=250)
T2 = Title([[("Chaque pressage", WHITE)], [("en ", WHITE), ("détail.", GREEN)]],
           "Température, maillage, sacs, passes de presse.", y=250)
T3 = Title([[("Le rendement,", WHITE)], [("calculé ", WHITE), ("tout seul.", GREEN)]],
           "Entrée, sortie, rendement : zéro calcul à la main.", y=250)
T4 = Title([[("Le hash ", WHITE), ("aussi.", GREEN)]],
           "Dry sift ou Ice-o-lator, même suivi.", y=280)
T5 = Title([[("Des stats", WHITE)], [("qui ", WHITE), ("parlent.", GREEN)]],
           "Volumes, rendements, meilleure variété.", y=250)
T6 = Title([[("Ton podium", WHITE)], [("de ", WHITE), ("variétés.", GREEN)]],
           "Classées par rendement rosin, hash ou note.", y=250)

def S1(fr, t):
    sc = SHOTS["extractions_0"].copy()
    g(sc, (16, 299, 187, 390), t, 1.2); g(sc, (204, 299, 373, 390), t, 1.45, 1)
    g(sc, (16, 411, 187, 490), t, 1.7, 2); g(sc, (204, 411, 373, 490), t, 1.95, 3)
    u = eo3(prog(t, .05, .9))
    if t < 1.0:
        draw_phone(fr, sc, .5, 540, 1235 + (1 - u) * 1100, ang=-9 * (1 - u))
    else:
        zoom_phone(fr, sc, t, 1.0, .8, .8, N(195, 372), 1180)
    scrim(fr); T1.draw(fr, t)
    chips_pop(fr, t, [(121, " extractions", 300, 1620), ("244,1", " g de rosin", 760, 1780)], start=2.0, step=.3)

def S2(fr, t):
    sc = SHOTS["new_1"].copy()
    g(sc, (30, 175, 358, 236), t, 1.1); g(sc, (30, 335, 358, 492), t, 1.8, 1); g(sc, (30, 518, 358, 628), t, 2.4, 2)
    u = eo3(prog(t, 0, .7))
    draw_phone(fr, sc, lerp(.5, .74, eio(prog(t, .3, 1.0))), 540 + (1 - u) * 900,
               lerp(1235, 1290, eio(prog(t, .3, 1.0))), ang=7 * (1 - u),
               anchor=(lerp(SW / 2, 585, eio(prog(t, .3, 1.0))), lerp(SHh / 2, 1230, eio(prog(t, .3, 1.0)))))
    scrim(fr); T2.draw(fr, t)

def S3(fr, t):
    sc = SHOTS["det_0"].copy()
    g(sc, (36, 145, 353, 224), t, 1.1)
    g(sc, (252, 145, 353, 224), t, 2.0, 1)
    zoom_phone(fr, sc, t, .2, 1.0, .86, N(195, 300), 1250)
    scrim(fr); T3.draw(fr, t)
    chips_pop(fr, t, [("82", " °C", 260, 1700), ("90", " µ", 540, 1820), ("2", " passes", 820, 1700)], start=1.7, step=.22)

def S4(fr, t):
    sc = SHOTS["extractions-hash_0"].copy()
    g(sc, (15, 299, 373, 496), t, 1.0); g(sc, (17, 631, 373, 726), t, 1.9, 1)
    ripple(sc, *N(195, 678), prog(t, 2.4, .6))
    zoom_phone(fr, sc, t, .2, 1.0, .74, N(195, 500), 1300)
    scrim(fr); T4.draw(fr, t)

def S5(fr, t):
    A = SHOTS["statistiques_4"].copy(); B = SHOTS["statistiques_5"].copy()
    g(A, (38, 362, 350, 476), t, 1.0)
    g(B, (38, 112, 350, 202), t, 2.3); g(B, (38, 313, 350, 404), t, 2.8, 1)
    k = prog(t, 1.8, .4)
    sc = A if k <= 0 else (B if k >= 1 else cv2.addWeighted(B, eio(k), A, 1 - eio(k), 0))
    z = eio(prog(t, .2, 1.0))
    ay = lerp(420, 260, eio(k))
    draw_phone(fr, sc, lerp(.5, .82, z), 540, lerp(1235, 1260, z),
               anchor=(lerp(SW / 2, 585, z), lerp(SHh / 2, ay * 3, z)))
    scrim(fr); T5.draw(fr, t)

def S6(fr, t):
    sc = SHOTS["classement-varietes_0"].copy()
    g(sc, (15, 343, 373, 439), t, 1.1)
    ripple(sc, *N(195, 390), prog(t, 2.2, .6))
    zoom_phone(fr, sc, t, .2, 1.0, .78, N(195, 470), 1300)
    scrim(fr); T6.draw(fr, t)

SCENES = [(S_intro(T0), 2.6), (S1, 3.6), (S2, 3.4), (S3, 3.4), (S4, 3.2), (S5, 3.8), (S6, 3.3), (S_outro, 3.0)]
if __name__ == "__main__":
    run(SCENES, D, sys.argv)
