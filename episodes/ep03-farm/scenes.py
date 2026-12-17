"""Episode 3: Animal Sounds at the Farm (scene file for engine/build.py)."""
import cairocffi as cairo, math
import pipkit
from pipkit import *

MOUTH = None
SURF = None
def mo(f):
    return float(MOUTH[min(f, len(MOUTH) - 1)]) if MOUTH is not None else 0.0

BARN = hexc("#E2453C"); BARN_D = hexc("#B32F2A"); WOOD = hexc("#C98A4B"); HAY = hexc("#F5C94A")
INKC = INK

# ---------------- world ----------------
def barn(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    # body
    c.move_to(-220, 0); c.line_to(-220, -260); c.line_to(0, -400); c.line_to(220, -260); c.line_to(220, 0); c.close_path()
    shaded(c, BARN, -40, -220, 300, 7)
    # roof trim
    c.move_to(-250, -250); c.line_to(0, -420); c.line_to(250, -250); c.set_line_width(34); c.set_source_rgb(*INKC); c.stroke()
    c.move_to(-250, -250); c.line_to(0, -420); c.line_to(250, -250); c.set_line_width(22); c.set_source_rgb(1, 1, 1); c.stroke()
    # hay loft window
    circle(c, 0, -300, 46); solid(c, HAY, 6)
    # big doors
    rrect(c, -110, -190, 220, 190, 10); solid(c, BARN_D, 6)
    for dx in (-110, 0):
        c.move_to(dx, -190); c.line_to(dx + 110, 0); c.move_to(dx + 110, -190); c.line_to(dx, 0)
    c.set_line_width(14); c.set_source_rgb(1, 1, 1); c.stroke()
    c.move_to(0, -190); c.line_to(0, 0); c.set_line_width(8); c.set_source_rgb(*INKC); c.stroke()
    c.restore()

def fence(c, y, x0=-200, x1=2200, step=150):
    for x in range(x0, x1, step):
        rrect(c, x - 14, y - 120, 28, 130, 8); solid(c, WOOD, 5)
    for yy in (y - 95, y - 45):
        rrect(c, x0, yy - 12, x1 - x0, 24, 8); solid(c, tint(WOOD, 0.15), 5)

def haybale(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -90, -110, 180, 110, 30); shaded(c, HAY, -20, -60, 120, 6)
    for k in (-40, 0, 40):
        c.move_to(k, -104); c.line_to(k + 6, -6)
    c.set_line_width(4); c.set_source_rgba(*shade(HAY, 0.75), 1); c.stroke()
    c.restore()

def farm(c, t, px=0.0, sun_on=True):
    sky(c, hexc("#4FC0FF"), hexc("#DDF6FF"))
    if sun_on: sun(c, t, 1680, 170, 85)
    clouds(c, t, px)
    c.save(); c.translate(-px * 0.25, 0)
    c.move_to(-200, 700); c.curve_to(300, 540, 800, 600, 1100, 660); c.curve_to(1450, 720, 1700, 560, 2200, 620)
    c.line_to(2200, 1200); c.line_to(-200, 1200); c.close_path()
    g = cairo.LinearGradient(0, 560, 0, 900); g.add_color_stop_rgb(0, *hexc("#A6E3A0")); g.add_color_stop_rgb(1, *hexc("#7FD07A")); c.set_source(g); c.fill()
    barn(c, 330, 760, 0.95)
    tree(c, 1580, 700, 0.6, t)
    c.restore()
    c.save(); c.translate(-px * 0.6, 0)
    c.move_to(-300, 800); c.curve_to(400, 760, 1200, 830, 2400, 780); c.line_to(2400, 1500); c.line_to(-300, 1500); c.close_path()
    g = cairo.LinearGradient(0, 760, 0, 1100); g.add_color_stop_rgb(0, *hexc("#6ACB5E")); g.add_color_stop_rgb(1, *hexc("#48B148")); c.set_source(g); c.fill()
    fence(c, 800)
    haybale(c, 1500, 905, 0.9)
    grass_tufts(c, 860, t, 3)
    for i, (fx, fy) in enumerate([(120, 1010), (420, 1050), (1250, 1030), (1760, 1000), (900, 1060)]):
        flower(c, fx, fy, t, i + 2)
    c.restore()

# ---------------- animals ----------------
def cow(c, x, y, s, t, talk=0.0, look=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    b = bounce(pipkit.BEAT_OVERRIDE[0] or 0); c.translate(0, -6 * b)
    shadow(c, 0, 4, 190)
    for lx in (-120, -50, 60, 130):
        rrect(c, lx - 22, -120, 44, 120, 16); solid(c, (1, 1, 1), 6)
        rrect(c, lx - 24, -28, 48, 28, 10); solid(c, hexc("#5A4636"), 5)
    ellipse(c, 0, -190, 200, 115); shaded(c, (1, 1, 1), -40, -210, 200, 7)
    for sx, sy, r in ((-90, -220, 48), (50, -160, 40), (110, -230, 30)):
        ellipse(c, sx, sy, r, r * 0.8); fill(c, hexc("#3B3030"))
    # tail
    c.move_to(-195, -220); c.curve_to(-250, -200 + 20 * math.sin(t * 5), -240, -120, -260, -110); c.set_line_width(10); c.set_source_rgb(*INKC); c.stroke()
    # head
    hx, hy = 210 + look * 10, -300
    for side in (-1, 1):
        ellipse(c, hx + side * 95, hy - 40, 45, 22, side * 0.4); solid(c, (1, 1, 1), 6)
        c.move_to(hx + side * 45, hy - 90); c.curve_to(hx + side * 60, hy - 140, hx + side * 80, hy - 150, hx + side * 85, hy - 150)
        c.set_line_width(20); c.set_source_rgb(*INKC); c.stroke()
        c.move_to(hx + side * 45, hy - 90); c.curve_to(hx + side * 60, hy - 140, hx + side * 80, hy - 150, hx + side * 85, hy - 150)
        c.set_line_width(12); c.set_source_rgb(*hexc("#F7E3B5")); c.stroke()
    ellipse(c, hx, hy, 95, 105); shaded(c, (1, 1, 1), hx - 20, hy - 30, 100, 7)
    ellipse(c, hx, hy + 55, 82, 55 + 20 * talk); shaded(c, hexc("#FFB2C3"), hx, hy + 50, 70, 6)
    for side in (-1, 1):
        ellipse(c, hx + side * 28, hy + 50, 9, 13); fill(c, shade(hexc("#FFB2C3"), 0.6))
    if talk > 0.1:
        ellipse(c, hx, hy + 85, 26, 18 * talk); fill(c, hexc("#7A2E3A"))
    for side in (-1, 1):
        bl = blink(t, side * 0.3)
        eye(c, hx + side * 38, hy - 25, 20, 24, bl, look * 4, 0, hexc("#5A3B2A"), (1, 1, 1))
    c.restore()

def duck_farm(c, x, y, s, t, talk=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    b = bounce(pipkit.BEAT_OVERRIDE[0] or 0); c.translate(0, -8 * b); c.rotate(0.06 * math.sin(t * 6))
    shadow(c, 0, 4, 90)
    for lx in (-25, 25):
        c.move_to(lx, -40); c.line_to(lx, -5); c.set_line_width(10); c.set_source_rgb(*hexc("#FF9A2E")); c.stroke()
        ellipse(c, lx + 12, -4, 22, 8); solid(c, hexc("#FF9A2E"), 4)
    ellipse(c, 0, -95, 95, 70); shaded(c, hexc("#FFE14D"), -20, -110, 90, 6)
    ellipse(c, -30, -95, 45, 30, -0.4); solid(c, shade(hexc("#FFE14D"), 0.9), 4)
    circle(c, 60, -185, 58); shaded(c, hexc("#FFE14D"), 45, -200, 60, 6)
    op = 8 + 22 * talk
    c.move_to(100, -185 - op / 2); c.curve_to(150, -195, 160, -185, 158, -180); c.line_to(105, -180); c.close_path(); solid(c, hexc("#FF9A2E"), 4)
    c.move_to(105, -178); c.line_to(155, -176 + op / 2); c.curve_to(140, -165 + op, 110, -165 + op, 100, -175 + op / 3); c.close_path(); solid(c, hexc("#FF8A1E"), 4)
    eye(c, 70, -205, 13, 16, blink(t, 1.1), 3, 0, hexc("#2B2B2B"), hexc("#FFE14D"))
    c.restore()

def sheep(c, x, y, s, t, talk=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    b = bounce(pipkit.BEAT_OVERRIDE[0] or 0); c.translate(0, -7 * b)
    shadow(c, 0, 4, 150)
    for lx in (-80, -30, 40, 90):
        rrect(c, lx - 15, -90, 30, 90, 12); solid(c, hexc("#3A3434"), 5)
    puffs = [(-110, -160, 60), (-50, -200, 70), (30, -205, 70), (100, -165, 60), (0, -140, 80), (-90, -120, 50), (80, -115, 50)]
    blob(c, puffs, hexc("#FFFFFF"), -20, -180, 150, 7)
    hx, hy = 150, -210
    for side in (-1, 1):
        ellipse(c, hx + side * 58, hy - 15, 34, 15, side * 0.5); solid(c, hexc("#3A3434"), 5)
    ellipse(c, hx, hy, 55, 66); shaded(c, hexc("#4A4242"), hx - 10, hy - 20, 60, 6)
    blob(c, [(hx - 30, hy - 60, 26), (hx, hy - 72, 28), (hx + 30, hy - 60, 26)], hexc("#FFFFFF"), hx, hy - 65, 40, 5)
    for side in (-1, 1):
        eye(c, hx + side * 22, hy - 8, 14, 17, blink(t, side + 2), 2, 0, hexc("#2B2B2B"), hexc("#4A4242"))
    ellipse(c, hx, hy + 38, 14, 6 + 14 * talk); fill(c, hexc("#FF9AB0"))
    c.restore()

def pig(c, x, y, s, t, talk=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    b = bounce(pipkit.BEAT_OVERRIDE[0] or 0); c.translate(0, -7 * b)
    P = hexc("#FFA9C4")
    shadow(c, 0, 4, 150)
    for lx in (-80, -30, 40, 90):
        rrect(c, lx - 18, -80, 36, 80, 12); solid(c, shade(P, 0.92), 5)
    ellipse(c, 0, -140, 150, 95); shaded(c, P, -30, -160, 150, 7)
    c.move_to(-148, -150)
    for k in range(3): c.curve_to(-175 - k * 8, -175 + 25 * math.sin(t * 6), -195, -145, -180 - k * 8, -150 + k * 10)
    c.set_line_width(8); c.set_source_rgb(*INKC); c.stroke()
    hx, hy = 150, -190
    for side in (-1, 1):
        c.move_to(hx + side * 30, hy - 60); c.line_to(hx + side * 75, hy - 110); c.line_to(hx + side * 80, hy - 50); c.close_path(); solid(c, shade(P, 0.9), 5)
    circle(c, hx, hy, 78); shaded(c, P, hx - 15, hy - 20, 75, 6)
    ellipse(c, hx, hy + 20, 38, 28); shaded(c, tint(P, 0.25), hx, hy + 15, 35, 5)
    for side in (-1, 1):
        ellipse(c, hx + side * 13, hy + 20, 7, 11); fill(c, shade(P, 0.55))
        eye(c, hx + side * 30, hy - 25, 13, 16, blink(t, side + 4), 2, 0, hexc("#2B2B2B"), P)
    ellipse(c, hx, hy + 60, 16, 4 + 14 * talk); fill(c, hexc("#B23A5A"))
    c.restore()

def sound_bubble(c, word, x, y, t, t0, rgb, side=1):
    if t < t0: return
    k = back((t - t0) / 0.35)
    fade = 1 - ease((t - t0 - 1.4) / 0.4)
    if fade <= 0: return
    c.save(); c.translate(x, y - 30 * ease((t - t0) / 1.8)); c.scale(k * fade, k * fade); c.rotate(0.08 * side)
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(90)
    w = max(220, c.text_extents(word)[4] + 90)
    rrect(c, -w / 2, -75, w, 150, 70); solid(c, (1, 1, 1), 8, rgb)
    c.move_to(-side * 30, 70); c.line_to(-side * 70, 120); c.line_to(-side * 70 + side * 70, 70); c.close_path(); solid(c, (1, 1, 1), 0)
    text(c, word, 0, 0, 90, rgb)
    c.restore()

ANIMALS = {
    "cow": (cow, "MOO", hexc("#8A5A30"), "COW"),
    "duck": (duck_farm, "QUACK", hexc("#FF9A2E"), "DUCK"),
    "sheep": (sheep, "BAA", hexc("#7A6BD8"), "SHEEP"),
    "pig": (pig, "OINK", hexc("#FF5C8A"), "PIG"),
}
ANIMAL_SIZE = {"cow": 1.15, "duck": 1.5, "sheep": 1.4, "pig": 1.35}

# ---------------- scenes ----------------
def sc_intro(c, t, lt, dur, f):
    farm(c, t, px=lt * 18)
    c.save(); cam(c, 960, 600, 1.0 + 0.05 * ease(lt / dur))
    walk = min(1.0, lt / 2.0)
    px = -200 + 1000 * ease(walk)
    pip(c, px, 940, 0.9, t, mouth=mo(f), pose="wave" if walk >= 1 else "dance", expr="sparkle", look=(0.5, 0))
    bo(c, px - 280, 960, 0.7, t, happy=True, jump=abs(math.sin(t * 6)) * 40 if walk < 1 else 0, look=(0.7, 0))
    c.restore()
    birds_t = t * 90
    for i in range(3): bird(c, (300 + i * 140 + birds_t) % 2200 - 150, 260 + i * 30 + 15 * math.sin(t * 3 + i), 0.7, t + i, hexc("#5C6BFF"))
    if lt > 0.8:
        k = back((lt - 0.8) / 0.5)
        c.save(); c.translate(960, 170); c.scale(0.85 * k, 0.85 * k)
        rrect(c, -360, -85, 720, 170, 70); solid(c, (1, 1, 1), 8, BARN); text(c, "On the Farm!", 0, 0, 105, BARN); c.restore()
    vignette(c)

def animal_scene(kind):
    fn, snd, col, name = ANIMALS[kind]
    def sc(c, t, lt, dur, f):
        farm(c, t, px=40 * math.sin(lt * 0.3))
        enter = back(min(1.0, lt / 0.9))
        ax = 2400 - (2400 - 1230) * min(1.0, enter)
        # animal "talks" on the beat in the second half of the verse (moo moo here, moo moo there)
        beat = pipkit.BEAT_OVERRIDE[0] or 0
        talking = dur * 0.3 < lt < dur * 0.7
        talk = bounce(beat * 2) if talking else 0.0
        c.save(); cam(c, 960, 640, 1.08)
        pip(c, 600, 985, 1.02, t, mouth=mo(f), pose="point" if lt > 1.0 and lt < dur * 0.3 else "dance",
            expr="surprise" if 0.9 < lt < 1.6 else ("giggle" if talking else "normal"), look=(0.8, 0))
        fn(c, ax, 985, ANIMAL_SIZE[kind], t, talk=talk)
        bark = 1.0 if lt > dur * 0.82 and (lt * 4) % 2 < 1 else 0.0
        bo(c, 270, 1005, 0.72, t, happy=True, bark=bark, look=(0.8, 0), tilt=0.15 * math.sin(t * 3))
        c.restore()
        # name of the animal, then its sound in bubbles on "here" and "there"
        if lt > 1.0: bouncy_word(c, name, 960, 150, 140, col, t, t - lt + 1.0)
        if talking:
            k = int((lt - dur * 0.3) / 0.9)
            for j in range(k + 1):
                t0 = t - lt + dur * 0.3 + j * 0.9
                side = 1 if j % 2 == 0 else -1
                sound_bubble(c, snd + "!", 1250 + side * 260, 420 + (j % 3) * 30, t, t0, col, side)
        if lt > dur * 0.82:
            sound_bubble(c, "WOOF!", 210, 420, t, t - lt + dur * 0.82, hexc("#3388FF"), -1)
        vignette(c)
    return sc

def sc_woof(c, t, lt, dur, f):
    farm(c, t)
    c.save(); cam(c, 760, 720, 1.5 + 0.15 * ease(lt / dur))
    jump = 120 * abs(math.sin(lt * 4)) if lt > 1.0 else 0
    bo(c, 760, 960, 0.95, t, happy=True, bark=1.0 if lt > 1.0 else 0.0, jump=jump, look=(0, -0.3))
    pip(c, 1150, 960, 0.8, t, mouth=mo(f), pose="cheer" if lt > 1.0 else "think", expr="sparkle" if lt > 1.0 else "normal", look=(-0.8, 0))
    c.restore()
    if lt > 1.0:
        sound_bubble(c, "WOOF!", 700, 330, t, t - lt + 1.0, hexc("#3388FF"), 1)
        sound_bubble(c, "WOOF!", 1100, 260, t, t - lt + 1.6, hexc("#3388FF"), -1)
        stars_pop(c, t, t - lt + 1.0, 760, 600, hexc("#FFD23F"), 0.9)
    vignette(c)

def sc_outro(c, t, lt, dur, f):
    farm(c, t)
    c.save(); cam(c, 960, 640, 1.0)
    order = ["cow", "duck", "sheep", "pig"]
    xs = [270, 640, 1280, 1660]
    beat = pipkit.BEAT_OVERRIDE[0] or 0
    for i, kind in enumerate(order):
        appear = back((lt - i * 0.45) / 0.5)
        if appear <= 0: continue
        fn = ANIMALS[kind][0]
        c.save(); c.translate(xs[i], 960); c.scale(min(1, appear), min(1, appear)); c.translate(-xs[i], -960)
        fn(c, xs[i], 960, ANIMAL_SIZE[kind] * 0.58, t, talk=bounce(beat) if lt < dur * 0.5 else 0.2)
        c.restore()
    pip(c, 960, 990, 0.8, t, mouth=mo(f), pose="cheer", expr="sparkle", jump=40 * bounce(beat))
    bo(c, 1100, 1010, 0.5, t, happy=True, bark=bounce(beat), look=(-0.5, 0))
    c.restore()
    for i, (kind, x) in enumerate(zip(order, xs)):
        snd, col = ANIMALS[kind][1], ANIMALS[kind][2]
        sound_bubble(c, snd + "!", x, 360, t, t - lt + i * 0.45, col, 1 if i % 2 else -1)
    if lt > dur * 0.5:
        bouncy_word(c, "Pip-pip hooray!", 960, 150, 115, hexc("#FF5C8A"), t, t - lt + dur * 0.5)
        confetti(c, t - lt + dur * 0.5, t, 960, -40, 70, 5)
    vignette(c)

SCENES = {"intro": sc_intro, "cow": animal_scene("cow"), "duck": animal_scene("duck"), "sheep": animal_scene("sheep"),
          "pig": animal_scene("pig"), "woof": sc_woof, "outro": sc_outro}

VARIANTS = [(1.0, 960, 540), (1.25, 1150, 480), (1.0, 960, 540), (1.2, 780, 520)]
SCENE_VARIANTS = {}

def thumbnail(surf, c):
    t = 3.0
    pipkit.BEAT_OVERRIDE[0] = 0.5
    # background on its own layer, blurred, so the characters stay sharp
    bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); bc = cairo.Context(bg)
    farm(bc, t); bg.flush(); blur_surface(bg, 7); bg.mark_dirty()
    c.set_source_surface(bg, 0, 0); c.paint()
    sunburst(c, t, 640, 700, (1, 1, 1), 0.22)
    cow(c, 1330, 1060, 0.95, t, talk=0.9)
    pip(c, 640, 1040, 1.05, t, mouth=0.9, pose="cheer", expr="sparkle", sway=False)
    bo(c, 260, 1050, 0.7, t, happy=True, bark=1.0)
    sound_bubble(c, "MOO!", 1700, 560, 10.0, 9.0, hexc("#8A5A30"), -1)
    text(c, "FARM", 1420, 150, 170, BARN, 1.0, -0.04)
    text(c, "SOUNDS!", 1440, 330, 150, hexc("#2DCC5E"), 1.0, -0.04)
    vignette(c, 0.25)
