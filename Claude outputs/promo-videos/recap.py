import sys
sys.path.insert(0, "/home/claude/vid")
import lib_story
from lib_story import *

D = "/home/claude/vid/recap"
load_shots(D, ["dash_0", "dash_1", "dash_2", "g_graines", "g_culture", "g_stock", "g_extr", "g_sols", "g_class"])
N = lambda *v: tuple(int(round(x * 3)) for x in v)

# ---------- dashboard : vrai défilement reconstitué ----------
HD, NAV = 65 * 3, 783 * 3          # header / bottom nav (px)
VIS = NAV - HD
OFFS = [(0, "dash_0"), (650 * 3, "dash_1"), (1056 * 3, "dash_2")]
TALL = np.zeros((1056 * 3 + VIS, SW, 3), np.uint8)
for off, k in OFFS:
    TALL[off:off + VIS] = SHOTS[k][HD:NAV]
def dash_at(s):
    s = int(clamp(s, 0, 1056 * 3))
    sc = SHOTS["dash_0"].copy()
    sc[HD:NAV] = TALL[s:s + VIS]
    return sc

lib_story.TAG = text_rgba([("Bientôt sur le Play Store.", (200, 220, 210))], font(F_MED, 50))
CTA_END = chip("Deviens testeur  →")
lib_story.CTA = CTA_END

T0 = Title([[("Tout ton grow,", WHITE)], [("dans une ", WHITE), ("seule appli.", GREEN)]], y=1010, size=96, t0=.45)
T1 = Title([[("Un tableau de bord", WHITE)], [("pour ", WHITE), ("tout voir.", GREEN)]],
           "Capteurs, cultures, stock, production, graines.", y=250)
T2 = Title([[("Des graines…", WHITE)], [("…jusqu'au ", WHITE), ("bocal.", GREEN)]],
           "Chaque étape suivie, rien ne se perd.", y=250)
T3 = Title([[("Et bien plus", WHITE)], [("encore.", GREEN)]],
           "Extractions, sols vivants, classement des variétés.", y=250)
T4 = Title([[("Tout est ", WHITE), ("là.", GREEN)]], y=280)
T5 = Title([[("On a besoin", WHITE)], [("de ", WHITE), ("toi !", GREEN)]],
           "GrowManager arrive sur le Play Store.", y=250)

def S1(fr, t):
    u = eo3(prog(t, .05, .9))
    s = eio(prog(t, 1.0, 2.6)) * 1056 * 3
    draw_phone(fr, dash_at(s), .5, 540, 1250 + (1 - u) * 1100, ang=-9 * (1 - u))
    scrim(fr); T1.draw(fr, t)

def trio(fr, t, keys, labels):
    pos = [(250, -8, 0), (830, 8, 1), (540, 0, 2)]   # draw order: left, right, center
    for (x, ang, i) in pos:
        a0 = .3 + i * .25
        u = eo3(prog(t, a0, .8))
        if u <= 0: continue
        drift = 6 * math.sin(t * 1.3 + i)
        s = .34 if i == 2 else .3
        draw_phone(fr, SHOTS[keys[i]], s, x, 1180 + (1 - u) * 1200 + drift, ang=ang * u)
    for (x, ang, i) in pos:
        k = prog(t, .9 + i * .25, .45)
        if k > 0: blit_c(fr, LBL[labels[i]], x, 1640 if i != 2 else 1700, clamp(k * 2), eback(k, 2.0))

LBL = {n: chip(n) for n in ["Graines", "Culture", "Stock", "Extractions", "Sols vivants", "Classement"]}
def S2(fr, t):
    trio(fr, t, ["g_graines", "g_stock", "g_culture"], ["Graines", "Stock", "Culture"])
    scrim(fr, h=700); T2.draw(fr, t)

def S3(fr, t):
    trio(fr, t, ["g_extr", "g_class", "g_sols"], ["Extractions", "Classement", "Sols vivants"])
    scrim(fr, h=700); T3.draw(fr, t)

FEATS = ["Capteurs en direct", "Calendrier", "Historique", "Coût au gramme", "Recettes", "Comparaisons",
         "Notes de dégustation", "Traçabilité", "Stats", "Récoltes prévues"]
FEAT_POS = [(x, 560 + i * 118) for i, x in enumerate([300, 780, 330, 760, 290, 800, 390, 770, 300, 740])]
FEAT_IM = [chip(f) for f in FEATS]
def S4(fr, t):
    blit_c(fr, GLOW, 540, 1200, .6, 1.6)
    for i, (im, (x, y)) in enumerate(zip(FEAT_IM, FEAT_POS)):
        k = prog(t, .3 + i * .14, .45)
        if k <= 0: continue
        blit_c(fr, im, x + 8 * math.sin(t * 1.7 + i), y + 6 * math.cos(t * 1.3 + i), clamp(k * 2), .92 * eback(k, 2.2))
    T4.draw(fr, t)

BIG = chip("Deviens testeur Android")
F_ROW = font(F_SEMI, 52)
ROWS = [text_rgba([(s, WHITE)], F_ROW) for s in ["Accès en avant-première", "100 % gratuit", "Ton avis façonne l'appli"]]
def S5(fr, t):
    blit_c(fr, GLOW, 540, 980, eo3(prog(t, .3, .8)), 1.4 + .05 * math.sin(t * 3))
    k = eback(prog(t, .7, .6), 2.0)
    blit_c(fr, BIG, 540, 980, clamp(k * 1.5), max(k, .01) * 1.35 * (1 + .03 * math.sin(t * 6)))
    for i, im in enumerate(ROWS):
        kk = eo3(prog(t, 1.4 + i * .3, .45))
        if kk <= 0: continue
        y = 1260 + i * 150; x0 = 200 + (1 - kk) * 60
        cx, cy = int(x0 + 34), y
        ov = fr.copy()
        cv2.circle(ov, (cx, cy), 34, GREEN, -1, cv2.LINE_AA)
        cv2.polylines(ov, [np.array([[cx - 15, cy + 1], [cx - 4, cy + 12], [cx + 16, cy - 11]], np.int32)], False, (10, 40, 25), 8, cv2.LINE_AA)
        cv2.addWeighted(ov, kk, fr, 1 - kk, 0, fr)
        blit(fr, im, x0 + 90, y - im.shape[0] / 2, kk)
    T5.draw(fr, t)

SCENES = [(S_intro(T0), 2.8), (S1, 3.8), (S2, 3.8), (S3, 3.8), (S4, 3.2), (S5, 4.2), (S_outro, 3.4)]
if __name__ == "__main__":
    run(SCENES, D, sys.argv)
