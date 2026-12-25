import sys
sys.path.insert(0, "/home/claude/vid")
import lib_story
from lib_story import *

D = "/home/claude/vid/sols"
load_shots(D, ["amendements_0", "recettes_lso_0", "recettes_reamendement_0", "suivi-sols-vivants_0",
               "sol_mod_Reamend", "sol_mod_Arrosages", "sol_mod_Cultures", "sol_exp_1"])
N = lambda *v: tuple(int(round(x * 3)) for x in v)
def pulse(t, o=0): return .75 + .25 * math.sin(t * 7 + o)
def g(sc, box, t, t0, o=0): glow_box(sc, *N(*box), eo3(prog(t, t0, .35)) * pulse(t, o))

def seq(t, parts, fade=.35):
    """parts: list of (t_start, shot_name, glows[(box,t0)]). crossfade between consecutive shots."""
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

lib_story.TAG = text_rgba([("Ton sol vivant, suivi de près.", (200, 220, 210))], font(F_MED, 50))

T0 = Title([[("Ton sol,", WHITE)], [("bien ", WHITE), ("nourri.", GREEN)]], y=1010, size=100, t0=.45)
T1 = Title([[("Tes engrais,", WHITE)], [("toujours en ", WHITE), ("stock.", GREEN)]],
           "Quantités, valeur, péremption, alertes de stock bas.", y=250)
T2 = Title([[("Tes ", WHITE), ("recettes.", GREEN)]],
           "Sol vivant, réamendement, arrosage, TCO.", y=280)
T3 = Title([[("Le suivi de tes", WHITE)], [("sols ", WHITE), ("vivants.", GREEN)]],
           "Chaque pot suivi depuis sa préparation.", y=250)
T4 = Title([[("Chaque apport", WHITE)], [("est ", WHITE), ("noté.", GREEN)]],
           "Réamendements, arrosages, TCO, fermentations.", y=250)
T5 = Title([[("Et les cultures", WHITE)], [("qu'il a ", WHITE), ("portées.", GREEN)]],
           "Ton sol garde la mémoire de chaque culture.", y=250)
T6 = Title([[("Le vrai coût", WHITE)], [("de ton ", WHITE), ("sol.", GREEN)]],
           "Chaque application chiffrée, le total calculé.", y=250)

def S1(fr, t):
    sc = SHOTS["amendements_0"].copy()
    g(sc, (16, 196, 186, 280), t, 1.1); g(sc, (203, 196, 373, 280), t, 1.3, 1)
    g(sc, (16, 298, 186, 382), t, 1.5, 2); g(sc, (203, 298, 373, 382), t, 1.7, 3)
    g(sc, (16, 407, 373, 472), t, 2.3, 4); g(sc, (16, 497, 373, 562), t, 2.6, 5)
    u = eo3(prog(t, .05, .9))
    if t < 1.0:
        draw_phone(fr, sc, .5, 540, 1235 + (1 - u) * 1100, ang=-9 * (1 - u))
    else:
        zoom_phone(fr, sc, t, 1.0, .8, .8, N(195, 380), 1250)
    scrim(fr); T1.draw(fr, t)
    chips_pop(fr, t, [(40, " produits", 270, 1790), ("442", " € de stock", 790, 1700)], start=1.9, step=.3)

def S2(fr, t):
    sc = seq(t, [(0, "recettes_lso_0", [((16, 292, 373, 366), .9)]),
                 (1.5, "recettes_reamendement_0", [((16, 292, 373, 394), 1.9), ((16, 408, 373, 510), 2.15),
                                                   ((16, 524, 373, 626), 2.4), ((16, 640, 373, 714), 2.65)])])
    u = eo3(prog(t, 0, .7))
    z = eio(prog(t, .3, 1.0))
    draw_phone(fr, sc, lerp(.5, .72, z), 540 + (1 - u) * 900, lerp(1235, 1270, z), ang=7 * (1 - u),
               anchor=(lerp(SW / 2, 585, z), lerp(SHh / 2, 1380, z)))
    scrim(fr); T2.draw(fr, t)

def S3(fr, t):
    sc = SHOTS["suivi-sols-vivants_0"].copy()
    g(sc, (16, 208, 188, 318), t, 1.0); g(sc, (202, 208, 373, 318), t, 1.2, 1)
    g(sc, (16, 330, 188, 438), t, 1.4, 2); g(sc, (202, 330, 373, 438), t, 1.6, 3)
    g(sc, (16, 527, 373, 685), t, 2.3, 4)
    zoom_phone(fr, sc, t, .2, 1.0, .74, N(195, 440), 1260)
    scrim(fr); T3.draw(fr, t)

def S4(fr, t):
    sc = seq(t, [(0, "sol_mod_Reamend", [((16, 345, 373, 395), .9)]),
                 (1.6, "sol_mod_Arrosages", [((16, 334, 373, 382), 1.9)])])
    zoom_phone(fr, sc, t, .2, 1.0, .82, N(195, 420), 1260)
    scrim(fr); T4.draw(fr, t)

def S5(fr, t):
    sc = SHOTS["sol_mod_Cultures"].copy()
    g(sc, (230, 345, 373, 395), t, .9)
    g(sc, (16, 552, 130, 598), t, 1.6, 1)
    ripple(sc, *N(195, 509), prog(t, 2.3, .6))
    draw_phone(fr, sc, .82 + .04 * eio(prog(t, 0, 3)), 540, 1260, anchor=N(195, 440))
    scrim(fr); T5.draw(fr, t)

def S6(fr, t):
    sc = SHOTS["sol_exp_1"].copy()
    g(sc, (16, 533, 373, 597), t, 1.1); g(sc, (16, 608, 373, 682), t, 1.8, 1)
    zoom_phone(fr, sc, t, .2, 1.0, .8, N(195, 560), 1280)
    scrim(fr); T6.draw(fr, t)

SCENES = [(S_intro(T0), 2.6), (S1, 3.7), (S2, 3.5), (S3, 3.4), (S4, 3.2), (S5, 3.0), (S6, 3.3), (S_outro, 3.0)]
if __name__ == "__main__":
    run(SCENES, D, sys.argv)
