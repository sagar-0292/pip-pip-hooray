"""Episode 2: Bath Time Song (scene file for engine/build.py). Scenes are written against section start/length so they sync to any song."""
import cairocffi as cairo, numpy as np, math, json, sys, os, subprocess
import pipkit
from pipkit import *

FPS = 30
MOUTH = None  # set when a song is synced (array, 30 fps)
def mo(f):
    return float(MOUTH[min(f, len(MOUTH) - 1)]) if MOUTH is not None else 0.0

WALL_T, WALL_B = hexc("#BFEFEA"), hexc("#E9FBF8")
TUB = hexc("#FFFFFF"); WATER = hexc("#8ED8F8"); GOLD = hexc("#FFC531")

# ---------------- props ----------------
def bathroom(c, t, px=0.0):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *WALL_T); g.add_color_stop_rgb(1, *WALL_B); c.set_source(g); c.paint()
    c.save(); c.translate(-px * 0.3, 0)
    for x in range(-200, 2300, 120):  # tiles
        c.move_to(x, 0); c.line_to(x, 760)
    for y in range(0, 760, 120):
        c.move_to(-200, y); c.line_to(2300, y)
    c.set_line_width(3); c.set_source_rgba(1, 1, 1, 0.7); c.stroke()
    # window
    rrect(c, 140, 110, 360, 300, 30); solid(c, hexc("#FFFFFF"), 8, hexc("#9BCFE0"))
    c.save(); rrect(c, 160, 130, 320, 260, 20); c.clip()
    sky(c, hexc("#6FCBFF"), hexc("#D8F5FF")); sun(c, t, 400, 200, 45); cloud(c, 250 + 20 * math.sin(t * 0.4), 300, 0.6); c.restore()
    c.move_to(320, 120); c.line_to(320, 400); c.move_to(150, 260); c.line_to(490, 260); c.set_line_width(10); c.set_source_rgb(1, 1, 1); c.stroke()
    # shelf with bottles
    rrect(c, 1380, 300, 400, 22, 8); solid(c, hexc("#F2C48D"), 4)
    for i, (bx, h_, col) in enumerate([(1420, 110, "#FF6FB5"), (1500, 150, "#3388FF"), (1590, 90, "#FFD23F"), (1680, 130, "#2DCC5E")]):
        rrect(c, bx - 30, 300 - h_, 60, h_, 18); shaded(c, hexc(col), bx, 300 - h_ / 2, h_, 4)
        rrect(c, bx - 12, 300 - h_ - 22, 24, 26, 6); solid(c, shade(hexc(col), 0.8), 3)
        circle(c, bx, 300 - h_ / 2, 14); fill(c, (1, 1, 1), 0.85)
    # towel rack
    rrect(c, 1560, 470, 260, 14, 7); solid(c, GOLD, 3)
    c.move_to(1580, 478); c.line_to(1800, 478); c.line_to(1790, 700); c.line_to(1590, 700); c.close_path(); shaded(c, hexc("#FFB3C7"), 1690, 590, 130, 4)
    for yy in (640, 665): c.move_to(1592, yy); c.line_to(1790, yy)
    c.set_line_width(8); c.set_source_rgba(1, 1, 1, 0.8); c.stroke()
    c.restore()
    # floor
    c.rectangle(0, 760, W, 400); g = cairo.LinearGradient(0, 760, 0, 1080); g.add_color_stop_rgb(0, *hexc("#FFD9E4")); g.add_color_stop_rgb(1, *hexc("#F7BCCD")); c.set_source(g); c.fill()
    for x in range(-100, 2100, 160):
        c.move_to(x, 760); c.line_to(x - 220, 1080)
    c.set_line_width(3); c.set_source_rgba(1, 1, 1, 0.5); c.stroke()

TX, TY, TW = 960, 700, 1000   # tub centre x, rim y, width
def tub_back(c, t):
    rrect(c, TX - TW / 2 + 20, TY - 30, TW - 40, 60, 30); fill(c, hexc("#DCEFF5"))
    c.rectangle(TX - TW / 2 + 40, TY - 6, TW - 80, 40); fill(c, WATER)

def tub_front(c, t, foam=1.0):
    # foam along the water line, in front of whoever is in the tub
    circles = [(TX - TW / 2 + 60 + i * 52, TY - 6 + 10 * math.sin(i * 1.3 + t * 1.5), 34 + 10 * math.sin(i * 2.1)) for i in range(18)]
    blob(c, circles, (1, 1, 1), TX, TY - 20, 500, 3)
    for i in range(10):
        circle(c, TX - 420 + i * 95, TY - 28 + 8 * math.sin(i + t * 2), 9); fill(c, hexc("#CDEBFF"), 0.9)
    # tub body
    c.move_to(TX - TW / 2, TY); c.line_to(TX + TW / 2, TY); c.curve_to(TX + TW / 2, TY + 230, TX + TW / 2 - 120, TY + 300, TX + TW / 2 - 200, TY + 300)
    c.line_to(TX - TW / 2 + 200, TY + 300); c.curve_to(TX - TW / 2 + 120, TY + 300, TX - TW / 2, TY + 230, TX - TW / 2, TY); c.close_path()
    shaded(c, TUB, TX, TY + 100, 520, 6, hexc("#9BB8C8"))
    rrect(c, TX - TW / 2 - 20, TY - 22, TW + 40, 44, 22); shaded(c, TUB, TX, TY, 520, 5, hexc("#9BB8C8"))
    for fx in (TX - 360, TX + 360):  # golden feet
        c.move_to(fx - 40, TY + 280); c.curve_to(fx - 50, TY + 340, fx + 50, TY + 340, fx + 40, TY + 280); c.close_path(); shaded(c, GOLD, fx, TY + 310, 50, 4)
    c.move_to(TX - 330, TY + 70); c.curve_to(TX - 200, TY + 40, TX + 100, TY + 40, TX + 250, TY + 70)
    c.set_line_width(14); c.set_source_rgba(1, 1, 1, 0.8); c.stroke()

def duck(c, x, y, s, t, quack=0.0):
    c.save(); c.translate(x, y + 6 * math.sin(t * 3)); c.rotate(0.08 * math.sin(t * 2.5)); c.scale(s, s)
    ellipse(c, 0, 0, 70, 46); shaded(c, hexc("#FFD23F"), 0, 0, 70, 4)
    ellipse(c, -40, -12, 30, 16, -0.4); fill(c, hexc("#FFC107"))
    circle(c, 40, -50, 36); shaded(c, hexc("#FFD23F"), 40, -50, 36, 4)
    c.move_to(70, -50); c.line_to(105 + 6 * quack, -58 - 10 * quack); c.line_to(72, -36); c.close_path(); solid(c, hexc("#FF8A3D"), 3)
    circle(c, 50, -60, 7); fill(c, INK); circle(c, 52, -62, 2.5); fill(c, (1, 1, 1))
    c.restore()

def soap_bubbles(c, t, n=14, seed=2, x0=0, x1=1920, ybase=760):
    r = np.random.default_rng(seed)
    for i in range(n):
        sp = r.uniform(40, 90); ph = r.uniform(0, 10)
        y = ybase - ((t * sp + ph * 80) % 900); x = r.uniform(x0, x1) + 30 * math.sin(t * 1.2 + i)
        rad = r.uniform(14, 34)
        circle(c, x, y, rad); c.set_source_rgba(0.85, 0.95, 1, 0.25); c.fill_preserve(); c.set_line_width(2.5); c.set_source_rgba(0.6, 0.8, 1, 0.8); c.stroke()
        c.arc(x, y, rad * 0.7, -2.4, -1.4); c.set_line_width(4); c.set_source_rgba(1, 1, 1, 0.9); c.stroke()
        c.arc(x, y, rad * 0.85, 0.3, 1.1); c.set_line_width(3); c.set_source_rgba(1, 0.6, 0.9, 0.5); c.stroke()

def splash(c, t0, t, x, y, n=40, seed=3, power=1.0):
    if t < t0 or t > t0 + 1.6: return
    r = np.random.default_rng(seed); dt = t - t0
    for i in range(n):
        a = r.uniform(-math.pi * 0.95, -math.pi * 0.05); v = r.uniform(500, 1100) * power
        px = x + math.cos(a) * v * dt; py = y + math.sin(a) * v * dt + 1100 * dt * dt
        rad = r.uniform(8, 20) * (1 - dt / 1.6)
        c.save(); c.translate(px, py); c.rotate(math.atan2(math.sin(a) * v + 2200 * dt, math.cos(a) * v) + math.pi / 2)
        c.move_to(0, -rad * 1.6); c.curve_to(rad, -rad * 0.2, rad, rad, 0, rad); c.curve_to(-rad, rad, -rad, -rad * 0.2, 0, -rad * 1.6)
        fill(c, hexc("#6CC8F5"), 0.9); circle(c, -rad * 0.3, 0, rad * 0.3); fill(c, (1, 1, 1), 0.8); c.restore()

def label(c, word, x, y, t, t0, rgb, tx=None, ty=None):
    """learning label: bouncy word + arrow pointing at the body part"""
    if t < t0: return
    if tx is not None:
        k = ease((t - t0) / 0.4)
        ex, ey = x + (tx - x) * 0.78 * k, y + (ty - y) * 0.78 * k
        c.move_to(x, y + (40 if ty > y else -40)); c.line_to(ex, ey); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*INK); c.stroke()
        c.move_to(x, y + (40 if ty > y else -40)); c.line_to(ex, ey); c.set_line_width(5); c.set_source_rgb(*rgb); c.stroke()
        circle(c, ex, ey, 12 * k); fill(c, rgb)
    bouncy_word(c, word, x, y, 130, rgb, t, t0)

def toes_closeup(c, t, lt, dur):
    """two feet out of the bubbles; toes wiggle and get counted 1 to 10"""
    for side, fx in ((-1, 760), (1, 1160)):
        c.save(); c.translate(fx, 640); c.rotate(side * 0.12 + 0.06 * math.sin(t * 4 + side))
        ellipse(c, 0, 60, 110, 150); shaded(c, SKIN, 0, 60, 140, 5)
        ellipse(c, 0, 70, 80, 110); fill(c, tint(SKIN, 0.18))
        ellipse(c, 0, 130, 55, 38); fill(c, tint(SKIN, 0.28))
        for k in range(5):
            idx = k if side < 0 else 9 - k  # counting order across both feet
            tx_ = -78 + k * 39 if side < 0 else 78 - k * 39
            on = lt > dur * (0.12 + 0.08 * idx)
            wig = 14 * math.sin(t * 16 + idx) if on and lt < dur * (0.12 + 0.08 * idx) + 0.5 else 0
            r_ = [30, 26, 24, 22, 19][k]
            circle(c, tx_, -70 - abs(tx_) * 0.25 - wig, r_); shaded(c, SKIN, tx_, -70, r_, 4)
            ellipse(c, tx_, -70 - abs(tx_) * 0.25 - wig - r_ * 0.35, r_ * 0.5, r_ * 0.35); fill(c, hexc("#FFD6CC"), 0.9)
            if on and lt < dur * (0.12 + 0.08 * idx) + 0.6:
                circle(c, tx_, -70 - abs(tx_) * 0.25 - wig, r_ + 10); c.set_line_width(6); c.set_source_rgba(1, 0.85, 0.2, 0.9); c.stroke()
        c.restore()
    n = sum(1 for idx in range(10) if lt > dur * (0.12 + 0.08 * idx))
    if n:
        k = back((lt - dur * (0.12 + 0.08 * (n - 1))) / 0.35)
        circle(c, 960, 470, 80 * max(0.01, min(1.2, k))); shaded(c, hexc("#FFE0EC"), 960, 470, 80, 6, hexc("#FF5C8A"))
        text(c, str(n), 960, 475, 110, hexc("#FF5C8A"), k)

# ---------------- scenes (lt = time into section, dur = section length) ----------------
def sc_intro(c, t, lt, dur, f):
    bathroom(c, t); tub_back(c, t)
    pk = back((lt - 0.4) / 0.6) if lt > 0.4 else 0
    c.save(); cam(c, 960, 560, 1.0 + 0.04 * ease(lt / dur))
    pip(c, 960, 820 + (1 - pk) * 420, 0.95, t, mouth=mo(f), pose="cheer" if lt < 1.5 else "wave", outfit="bath",
        expr="surprise" if 0.4 < lt < 1.1 else "sparkle", shadow_on=False)
    if lt > 1.0:
        kb = back((lt - 1.0) / 0.6)
        bo(c, 1420, 720 + (1 - min(1, kb)) * 200, 0.75, t, happy=True, look=(-0.6, 0))
    tub_front(c, t); duck(c, 640, 690, 0.8, t)
    c.restore()
    soap_bubbles(c, t, 10)
    splash(c, 0.45, t, 960, 700, 30, 1, 0.8)
    if lt > 1.6:
        k = back((lt - 1.6) / 0.5)
        c.save(); c.translate(960, 120); c.scale(0.8 * k, 0.8 * k)
        rrect(c, -330, -80, 660, 160, 60); solid(c, (1, 1, 1), 8, hexc("#3388FF")); text(c, "Bath Time!", 0, 0, 110, hexc("#3388FF")); c.restore()
    vignette(c)

def sc_hair(c, t, lt, dur, f):
    bathroom(c, t); blur_surface_ok(c)
    c.save(); cam(c, 960, 520, 1.6)
    tub_back(c, t)
    foam = ease(lt / (dur * 0.7))
    pip(c, 960, 830, 1.0, t, mouth=mo(f), pose="scrub_hair", outfit="bath", foam=foam, expr="giggle" if lt > dur * 0.75 else "normal", shadow_on=False)
    tub_front(c, t)
    c.restore()
    soap_bubbles(c, t, 16, 4)
    label(c, "HAIR", 1500, 260, t, t - lt + 0.3, hexc("#8A5A30"), 1150, 200)
    vignette(c)

def sc_face(c, t, lt, dur, f):
    bathroom(c, t)
    c.save(); cam(c, 960, 500, 1.75)
    tub_back(c, t)
    pip(c, 960, 830, 1.0, t, mouth=mo(f), pose="wash_face", outfit="bath", expr="giggle" if (lt % 1.6) > 1.1 else "normal", shadow_on=False)
    tub_front(c, t)
    c.restore()
    for k in range(int(dur / 0.8) + 1):
        splash(c, t - lt + 0.3 + k * 0.8, t, 960, 560, 14, 10 + k, 0.5)
    label(c, "FACE", 1500, 260, t, t - lt + 0.3, hexc("#FF8A3D"), 1180, 420)
    if lt > dur * 0.75: stars_pop(c, t, t - lt + dur * 0.75, 960, 420, hexc("#FFD23F"), 0.8)
    vignette(c)

def sc_tummy(c, t, lt, dur, f):
    bathroom(c, t)
    c.save(); cam(c, 960, 560, 1.45)
    tub_back(c, t)
    pip(c, 960, 770, 1.0, t, mouth=mo(f), pose="rub_tummy", outfit="bath", expr="giggle" if lt > dur * 0.5 else "normal", blush=0.6, shadow_on=False)
    tub_front(c, t)
    duck(c, 700 + 40 * math.sin(t), 690, 0.9, t, quack=abs(math.sin(t * 6)) if lt > dur * 0.6 else 0)
    c.restore()
    soap_bubbles(c, t, 12, 6)
    label(c, "TUMMY", 1500, 260, t, t - lt + 0.3, hexc("#2DCC5E"), 1080, 600)
    vignette(c)

def sc_toes(c, t, lt, dur, f):
    bathroom(c, t)
    c.save(); cam(c, 960, 620, 1.2)
    tub_back(c, t)
    toes_closeup(c, t, lt, dur)
    tub_front(c, t)
    duck(c, 1450, 690, 0.8, t)
    c.restore()
    soap_bubbles(c, t, 10, 8)
    label(c, "TOES", 960, 120, t, t - lt + 0.3, hexc("#B98CFF"))
    vignette(c)

def sc_splash(c, t, lt, dur, f):
    """Bo jumps into the tub: big splash, Pip giggles"""
    bathroom(c, t); tub_back(c, t)
    jump_t = dur * 0.35
    c.save(); cam(c, 960, 560, 1.05)
    hit = lt > jump_t + 0.5
    pip(c, 860, 820, 0.95, t, mouth=mo(f), pose="cheer", outfit="bath", expr="giggle" if hit else "surprise", blush=1.0 if hit else 0, shadow_on=False)
    if lt < jump_t + 0.5:
        p = min(1, max(0, (lt - jump_t) / 0.5))
        bx = 1700 - 520 * p; by = 900 - 420 * math.sin(p * math.pi) - 170 * p
        bo(c, bx, by, 0.75, t, happy=True, jump=0, look=(-1, 0.4))
    else:
        bo(c, 1180, 730, 0.7, t, happy=True, look=(-0.5, 0))
    tub_front(c, t)
    c.restore()
    splash(c, t - lt + jump_t + 0.5, t, 1180, 690, 70, 21, 1.6)
    if hit: bouncy_word(c, "SPLASH!", 960, 150, 150, hexc("#3388FF"), t, t - lt + jump_t + 0.5)
    vignette(c)

def sc_dry(c, t, lt, dur, f):
    bathroom(c, t)
    c.save(); cam(c, 960, 560, 1.25)
    rrect(c, 600, 980, 720, 60, 30); solid(c, hexc("#FFD23F"), 4)
    pip(c, 860, 1000, 0.95, t, mouth=mo(f), pose="rest", outfit="towel", expr="sparkle" if lt > dur * 0.5 else "normal", blush=0.4)
    shk = math.sin(t * 40) * 0.18 if lt < dur * 0.6 else 0
    c.save(); c.translate(1220, 1000); c.rotate(shk); c.translate(-1220, -1000)
    bo(c, 1220, 1000, 0.75, t, happy=lt > dur * 0.6, look=(-0.6, -0.2))
    c.restore()
    c.restore()
    if lt < dur * 0.6:
        for k in range(3): splash(c, t - lt + k * 0.5, t, 1310, 760, 18, 30 + k, 0.7)
    hearts(c, t, t - lt + dur * 0.55, 860, 420)
    label(c, "Cozy!", 1500, 300, t, t - lt + dur * 0.5, hexc("#FF5C8A"))
    vignette(c)

def sc_outro(c, t, lt, dur, f):
    bathroom(c, t)
    sunburst(c, t, 960, 620, (1, 1, 1), 0.25)
    c.save(); cam(c, 960, 600, 1.15)
    j = 60 * abs(math.sin(math.pi * lt / 0.6))
    pip(c, 820, 1010, 0.95, t, mouth=mo(f), pose="cheer", outfit="towel", expr="sparkle", jump=j)
    bo(c, 1150, 1010, 0.75, t, happy=True, jump=j * 0.8, paw_wave=True)
    c.restore()
    for i in range(12): sparkle(c, 300 + (i * 137) % 1300, 150 + (i * 97) % 700, 14 + 10 * abs(math.sin(t * 4 + i)), (1, 1, 0.8))
    if lt < dur * 0.45: bouncy_word(c, "Squeaky clean!", 960, 140, 110, hexc("#3388FF"), t, t - lt + 0.2)
    else: bouncy_word(c, "Pip-pip hooray!", 960, 140, 110, hexc("#FF5C8A"), t, t - lt + dur * 0.45)
    vignette(c)

def blur_surface_ok(c):
    pass  # background blur needs the surface; scenes pass it via SURF when rendering
SCENES = {"intro": sc_intro, "hair": sc_hair, "face": sc_face, "tummy": sc_tummy, "toes": sc_toes,
          "splash": sc_splash, "dry": sc_dry, "outro": sc_outro}


def thumbnail(surf, c):
    """Draw the 1920x1080 thumbnail art (saved as 1280x720 JPEG by the engine)."""
    t = 3.0
    bathroom(c, t); blur_surface(surf, 8); sunburst(c, t, 640, 640, (1, 1, 1), 0.25)
    c.save(); cam(c, 700, 600, 1.45)
    tub_back(c, t)
    pip(c, 700, 830, 1.0, t, mouth=0.9, pose="cheer", outfit="bath", foam=1.0, expr="sparkle", beat=0.5, sway=False, shadow_on=False)
    bo(c, 430, 735, 0.72, t, happy=True, beat=0.5, look=(0.6, 0))
    tub_front(c, t); duck(c, 900, 690, 0.8, t)
    c.restore()
    soap_bubbles(c, t, 16, 3)
    text(c, "BATH", 1530, 640, 190, hexc("#3388FF"), 1.0, -0.05)
    text(c, "TIME!", 1560, 840, 200, hexc("#FF5C8A"), 1.0, -0.05)
    vignette(c, 0.25)

# camera variations inside a long verse: (zoom, focus x, focus y)
VARIANTS = [(1.0, 960, 540), (1.25, 1180, 400), (1.0, 960, 540), (1.15, 1100, 460)]
SCENE_VARIANTS = {"toes": [(1.0, 960, 540), (1.15, 960, 500), (1.0, 960, 540)],
                  "dry": [(1.0, 960, 540), (1.25, 1000, 620), (1.0, 960, 540)]}
