"""Episode 6: Shapes Hunt (scene file for engine/build.py). Scenes are written against section start/length so they sync to any song."""
import cairocffi as cairo, numpy as np, math
import pipkit
from pipkit import *

FPS = 30
MOUTH = None  # set when a song is synced (array, 30 fps)
def mo(f):
    return float(MOUTH[min(f, len(MOUTH) - 1)]) if MOUTH is not None else 0.0

WALL_T, WALL_B = hexc("#FFE7B8"), hexc("#FFF6E2")
RED = hexc("#FF4D5E"); GOLD = hexc("#FFC531"); PINK = hexc("#FF5C8A"); BLUE = hexc("#3388FF")
GREEN = hexc("#2DCC5E"); PURPLE = hexc("#9A6BFF"); ORANGE = hexc("#FF8A3D"); TEAL = hexc("#1FB5A8")
FLOOR_Y = 850
SHAPE_COL = {"circle": RED, "square": BLUE, "triangle": GREEN, "star": GOLD}
SHAPE_N = {"circle": 0, "square": 4, "triangle": 3, "star": 5}

# where the house objects are
WIN = (330, 360, 150)       # window centre + half size
CLOCK = (1345, 300, 80)
FRAME = (1590, 360, 120)
BALL = (300, 985, 62)
TABLE_X = 1560
BOWL = (1320, 1010)

# ---------------- shapes ----------------
def shape_path(c, kind, r):
    if kind == "circle":
        circle(c, 0, 0, r)
    elif kind == "square":
        rrect(c, -r * 0.86, -r * 0.86, r * 1.72, r * 1.72, r * 0.12)
    elif kind == "triangle":
        pts = [(-math.pi / 2 + k * TAU / 3) for k in range(3)]
        rr = r * 1.12
        c.move_to(rr * math.cos(pts[0]), rr * math.sin(pts[0]) + r * 0.18)
        for a in pts[1:]: c.line_to(rr * math.cos(a), rr * math.sin(a) + r * 0.18)
        c.close_path()
    elif kind == "star":
        for k in range(10):
            rr = r * 1.1 if k % 2 == 0 else r * 0.5; aa = -math.pi / 2 + k * math.pi / 5
            (c.move_to if k == 0 else c.line_to)(rr * math.cos(aa), rr * math.sin(aa) + r * 0.06)
        c.close_path()

def shape_points(kind, r):
    """side mid-points (square, triangle) or tips (star) for counting numbers"""
    if kind == "square":
        d = r * 0.86 + 52
        return [(0, -d), (d, 0), (0, d), (-d, 0)]
    if kind == "triangle":
        rr = r * 1.12; v = [(rr * math.cos(-math.pi / 2 + k * TAU / 3), rr * math.sin(-math.pi / 2 + k * TAU / 3) + r * 0.18) for k in range(3)]
        out = []
        for i in range(3):
            a, b = v[i], v[(i + 1) % 3]; mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            n = math.hypot(mx, my - r * 0.18) or 1
            out.append((mx + (mx) / n * 60, my + (my - r * 0.18) / n * 60))
        return out
    if kind == "star":
        return [((r * 1.1 + 48) * math.cos(-math.pi / 2 + k * TAU / 5), (r * 1.1 + 48) * math.sin(-math.pi / 2 + k * TAU / 5) + r * 0.06) for k in range(5)]
    return []

def shape_friend(c, kind, x, y, r, t, beat_off=0.0, count=0.0, wave=True):
    """an original smiling shape character; count = how many sides/points are numbered so far"""
    b = (pipkit.BEAT_OVERRIDE[0] or t * 2) + beat_off
    hop = r * 0.18 * bounce(b)
    rgb = SHAPE_COL[kind]
    shadow(c, x, y + r * 1.12, r * 0.8, 0.14)
    c.save(); c.translate(x, y - hop); c.rotate(0.06 * math.sin(math.pi * b))
    if wave:
        for side in (-1, 1):
            a = -0.7 + 0.5 * math.sin(t * 7 + side * 1.3)
            sx = side * r * 0.82
            c.move_to(sx, r * 0.1); c.line_to(sx + side * r * 0.45 * math.cos(a), r * 0.1 + r * 0.45 * math.sin(a))
            c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(max(6, r * 0.13)); c.set_source_rgb(*INK); c.stroke()
    shape_path(c, kind, r); shaded(c, rgb, 0, 0, r * 1.1, max(4, r * 0.06))
    glossy_spot(c, -r * 0.35, -r * 0.35, r * 0.14, r * 0.22, -0.5, 0.6)
    bl = blink(t, beat_off * 0.7)
    ey = -r * 0.08 if kind != "triangle" else r * 0.12
    for ex in (-r * 0.24, r * 0.24):
        ellipse(c, ex, ey, r * 0.085, r * 0.12 * max(0.1, bl)); fill(c, INK)
        if bl > 0.5: circle(c, ex - r * 0.03, ey - r * 0.05, r * 0.035); fill(c, (1, 1, 1))
    for ex in (-r * 0.42, r * 0.42):
        circle(c, ex, ey + r * 0.2, r * 0.08); fill(c, hexc("#FF8FB0"), 0.75)
    my = ey + r * 0.2
    c.move_to(-r * 0.17, my); c.curve_to(-r * 0.1, my + r * 0.22, r * 0.1, my + r * 0.22, r * 0.17, my); c.close_path()
    solid(c, hexc("#6E1A28"), max(3, r * 0.04), INK)
    c.restore()
    n = SHAPE_N[kind]
    if count > 0 and n:
        pts = shape_points(kind, r)
        for i in range(n):
            k = back(count - i)
            if k > 0.01:
                px, py = pts[i]
                circle(c, x + px, y - hop + py, 34 * min(1, k)); solid(c, (1, 1, 1), 4, rgb)
                text(c, str(i + 1), x + px, y - hop + py, 44, shade(rgb, 0.9), k)

def glow_ring(c, kind, x, y, r, t, k=1.0):
    """pulsing dashed outline that says 'found one!'"""
    if k <= 0.01: return
    rgb = SHAPE_COL[kind]; p = 1 + 0.06 * math.sin(t * 8)
    c.save(); c.translate(x, y); c.scale(p * k, p * k)
    shape_path(c, kind, r); c.set_line_width(26); c.set_source_rgba(*rgb, 0.25); c.stroke_preserve()
    c.set_dash([30, 18], -t * 120); c.set_line_width(11); c.set_source_rgba(*rgb, 0.95); c.stroke(); c.set_dash([])
    c.restore()
    for i in range(3):
        a = t * 2 + i * TAU / 3
        sparkle(c, x + math.cos(a) * r * 1.35, y + math.sin(a) * r * 1.35, 16 + 8 * abs(math.sin(t * 5 + i)), hexc("#FFF6B0"))

def magnifier(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(-0.6 + 0.1 * math.sin(t * 3))
    rrect(c, -12, 30, 24, 110, 10); solid(c, hexc("#8A5A3B"), 4)
    circle(c, 0, 0, 52); solid(c, GOLD, 5)
    circle(c, 0, 0, 38); fill(c, hexc("#CFF1FF"), 0.9); c.set_line_width(4); c.set_source_rgb(*INK); c.stroke()
    c.arc(0, 0, 26, -2.6, -1.6); c.set_line_width(7); c.set_source_rgba(1, 1, 1, 0.9); c.stroke()
    c.restore()

# ---------------- the house (Pip's living room) ----------------
def window(c, t, night):
    x, y, h = WIN
    rrect(c, x - h - 16, y - h - 16, 2 * h + 32, 2 * h + 32, 20); solid(c, (1, 1, 1), 8, hexc("#C9A27A"))
    c.save(); rrect(c, x - h, y - h, 2 * h, 2 * h, 10); c.clip()
    mix = lambda a, b: tuple(a[i] * (1 - night) + b[i] * night for i in range(3))
    g = cairo.LinearGradient(0, y - h, 0, y + h)
    g.add_color_stop_rgb(0, *mix(hexc("#6FCBFF"), hexc("#2B2F7A"))); g.add_color_stop_rgb(1, *mix(hexc("#D8F5FF"), hexc("#5A4FA8")))
    c.set_source(g); c.paint()
    if night < 0.9: sun(c, t, x + 60, y - 50 + 120 * night, 46)
    cloud(c, x - 70 + 20 * math.sin(t * 0.4), y + 40, 0.5)
    if night > 0.05:
        for i in range(7):
            star(c, x - 120 + (i * 53) % 240, y - 120 + (i * 41) % 200, 8 + 3 * math.sin(t * 4 + i), hexc("#FFF2A8"), t * 0.5, night)
    c.move_to(x - h, y + h - 30); c.curve_to(x - 60, y + h - 70, x + 60, y + h - 40, x + h, y + h - 60); c.line_to(x + h, y + h); c.line_to(x - h, y + h); c.close_path()
    fill(c, hexc("#7FD07A"))
    c.restore()
    c.move_to(x, y - h); c.line_to(x, y + h); c.move_to(x - h, y); c.line_to(x + h, y); c.set_line_width(12); c.set_source_rgb(1, 1, 1); c.stroke()
    # curtains
    for side in (-1, 1):
        cx = x + side * (h + 40)
        c.move_to(cx - 40, y - h - 40); c.curve_to(cx - 60, y, cx - 20, y + h, cx - 50, y + h + 50); c.line_to(cx + 40, y + h + 50)
        c.curve_to(cx + 20, y, cx + 50, y - h, cx + 40, y - h - 40); c.close_path(); shaded(c, hexc("#FF8FB0"), cx, y, 120, 5)
    rrect(c, x - h - 110, y - h - 52, 2 * h + 220, 20, 10); solid(c, hexc("#C9A27A"), 4)

def clock(c, t):
    x, y, r = CLOCK
    circle(c, x, y, r + 10); shaded(c, ORANGE, x, y, r + 10, 6)
    circle(c, x, y, r - 8); solid(c, (1, 1, 1), 4)
    for k in range(12):
        a = k * TAU / 12; c.move_to(x + math.cos(a) * (r - 22), y + math.sin(a) * (r - 22)); c.line_to(x + math.cos(a) * (r - 34), y + math.sin(a) * (r - 34))
    c.set_line_width(5); c.set_source_rgb(*INK); c.stroke()
    tick = math.floor(t * 2) / 2
    for ang, ln, w in ((tick * 0.5 - math.pi / 2, r - 40, 7), (tick * TAU / 12 - math.pi / 2, r - 28, 5)):
        c.move_to(x, y); c.line_to(x + math.cos(ang) * ln, y + math.sin(ang) * ln); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*INK); c.stroke()
    circle(c, x, y, 9); fill(c, PINK)

def frame(c, t):
    x, y, h = FRAME
    rrect(c, x - h, y - h, 2 * h, 2 * h, 10); shaded(c, PURPLE, x, y, h * 1.3, 6)
    rrect(c, x - h + 22, y - h + 22, 2 * h - 44, 2 * h - 44, 6); fill(c, hexc("#E9FBFF")); c.set_line_width(4); c.set_source_rgb(*INK); c.stroke()
    # a child's crayon drawing of Bo
    c.save(); c.translate(x, y + 12)
    for side in (-1, 1):
        ellipse(c, side * 46, -20, 18, 34, side * 0.3); fill(c, EAR)
    circle(c, 0, 0, 48); solid(c, FUR, 4)
    for ex in (-16, 16): circle(c, ex, -6, 6); fill(c, INK)
    ellipse(c, 0, 14, 10, 7); fill(c, INK)
    c.arc(0, 18, 14, 0.4, math.pi - 0.4); c.set_line_width(3); c.set_source_rgb(*INK); c.stroke()
    c.restore()
    c.move_to(x - 40, y - h); c.line_to(x, y - h - 50); c.line_to(x + 40, y - h); c.set_line_width(4); c.set_source_rgb(*INK); c.stroke()
    circle(c, x, y - h - 50, 8); fill(c, GOLD)

def wall_stars(c, t, glow=0.0):
    for i, (sx, sy, r) in enumerate([(1120, 330, 34), (1050, 280, 22), (1190, 270, 18)]):
        star(c, sx, sy, r * (1 + 0.15 * glow * math.sin(t * 5 + i)), hexc("#FFE45C"), 0.2 * math.sin(t + i))
        if glow > 0: sparkle(c, sx + r, sy - r, 10 + 8 * glow * abs(math.sin(t * 6 + i)), (1, 1, 0.85), glow)

def sofa(c, t):
    # behind the characters, left of centre
    rrect(c, 560, 600, 520, 150, 50); shaded(c, TEAL, 820, 660, 300, 6)
    rrect(c, 520, 700, 600, 170, 40); shaded(c, shade(TEAL, 0.95), 820, 760, 320, 6)
    for px_ in (620, 1020): circle(c, px_, 690, 56); shaded(c, GOLD if px_ < 800 else PINK, px_, 690, 56, 5)

def floor(c, t):
    c.rectangle(-400, FLOOR_Y, W + 800, H - FLOOR_Y + 400); g = cairo.LinearGradient(0, FLOOR_Y, 0, H)
    g.add_color_stop_rgb(0, *hexc("#E0A86E")); g.add_color_stop_rgb(1, *hexc("#C98B52")); c.set_source(g); c.fill()
    for x in range(-400, 2400, 170):
        c.move_to(x, FLOOR_Y); c.line_to(x - 60, H)
    c.set_line_width(3); c.set_source_rgba(*shade(hexc("#C98B52"), 0.85), 0.6); c.stroke()
    c.rectangle(-400, FLOOR_Y - 18, W + 800, 22); solid(c, (1, 1, 1), 4, hexc("#C9A27A"))
    ellipse(c, 960, 990, 520, 70); fill(c, hexc("#B9E6FF"))
    ellipse(c, 960, 990, 420, 52); fill(c, hexc("#D9F2FF"))

def table(c, t, toast=True, hat=True, plate=True):
    x = TABLE_X; ty = 820
    for lx in (x - 170, x + 170): rrect(c, lx - 14, ty, 28, 170, 10); solid(c, hexc("#B97A45"), 4)
    rrect(c, x - 230, ty - 30, 460, 40, 16); shaded(c, hexc("#D9965A"), x, ty - 10, 240, 5)
    if plate:
        ellipse(c, x - 80, ty - 38, 90, 22); solid(c, (1, 1, 1), 4); ellipse(c, x - 80, ty - 40, 60, 13); fill(c, hexc("#E8F2FA"))
    if toast: toast_slice(c, x - 80, ty - 46, 1.0, t)
    if hat: party_hat(c, x + 120, ty - 32, 0.9, t)

def toast_slice(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-60, 0); c.line_to(60, 0); c.line_to(0, -100); c.close_path()
    c.set_line_join(cairo.LINE_JOIN_ROUND); shaded(c, hexc("#E7A55C"), 0, -40, 70, 5)
    c.move_to(-38, -10); c.line_to(38, -10); c.line_to(0, -72); c.close_path(); fill(c, hexc("#FFE3A6"))
    for ex in (-12, 12): circle(c, ex, -32, 4.5); fill(c, INK)
    c.arc(0, -26, 8, 0.3, math.pi - 0.3); c.set_line_width(3); c.set_source_rgb(*INK); c.stroke()
    c.restore()

def party_hat(c, x, y, s, t, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.move_to(-55, 0); c.line_to(55, 0); c.line_to(0, -130); c.close_path(); c.set_line_join(cairo.LINE_JOIN_ROUND)
    shaded(c, PURPLE, 0, -50, 80, 5)
    for k, col in enumerate((GOLD, PINK, GOLD)):
        circle(c, -18 + k * 18, -30 - k * 30, 9); fill(c, col)
    circle(c, 0, -134, 16); shaded(c, PINK, 0, -134, 16, 4)
    c.restore()

def ball(c, x, y, r, t, roll=0.0):
    circle(c, x, y, r); shaded(c, RED, x, y, r, 5)
    c.save(); c.translate(x, y); c.rotate(roll)
    c.move_to(-r, 0); c.curve_to(-r * 0.4, -r * 0.4, r * 0.4, -r * 0.4, r, 0); c.set_line_width(10); c.set_source_rgb(1, 1, 1); c.stroke()
    circle(c, 0, r * 0.4, r * 0.16); fill(c, GOLD)
    c.restore()
    glossy_spot(c, x - r * 0.35, y - r * 0.4, r * 0.14, r * 0.22)

def bowl(c, x, y, s, t, full=True):
    c.save(); c.translate(x, y); c.scale(s, s)
    ellipse(c, 0, -10, 110, 34); fill(c, shade(RED, 0.6))
    c.move_to(-110, -10); c.curve_to(-100, 40, 100, 40, 110, -10); c.close_path(); shaded(c, RED, 0, 0, 110, 5)
    ellipse(c, 0, -10, 110, 34); c.set_line_width(5); c.set_source_rgb(*INK); c.stroke()
    if full:
        for i in range(9):
            circle(c, -60 + i * 15, -14 + 5 * math.sin(i * 2), 11); solid(c, hexc("#B97A45"), 2)
    blob(c, [(-28, 8, 10), (28, 8, 10)], (1, 1, 1), 0, 8, 20, 3)
    rrect(c, -26, 3, 52, 10, 5); fill(c, (1, 1, 1))
    c.restore()

def room(c, t, night=0.0, star_glow=0.0, sofa_on=True, table_on=True, **tk):
    g = cairo.LinearGradient(0, 0, 0, FLOOR_Y)
    g.add_color_stop_rgb(0, *WALL_T); g.add_color_stop_rgb(1, *WALL_B); c.set_source(g); c.paint()
    for x in range(-420, 2400, 120):      # soft wallpaper dots
        for y in range(-230, FLOOR_Y - 60, 120):
            circle(c, x + (60 if (y // 120) % 2 else 0), y, 9); fill(c, hexc("#FFD592"), 0.55)
    window(c, t, night); clock(c, t); frame(c, t); wall_stars(c, t, star_glow)
    floor(c, t)
    if sofa_on: sofa(c, t)
    if table_on: table(c, t, **tk)

def night_tint(c, k):
    if k > 0: c.set_source_rgba(*hexc("#2A2A6A"), 0.42 * k); c.paint()

def pip_m(c, x, y, s, t, f, mirror=False, **kw):
    """draw Pip, optionally facing left (pointing pose points left)"""
    if mirror:
        c.save(); c.translate(2 * x, 0); c.scale(-1, 1)
        h = pip(c, x, y, s, t, mouth=mo(f), **kw); c.restore()
        return (2 * x - h[0], h[1]) if h else h
    return pip(c, x, y, s, t, mouth=mo(f), **kw)

def word(c, s, t, t0, rgb, y=120, size=120, x=960):
    if t >= t0: bouncy_word(c, s, x, y, size, rgb, t, t0)

# ---------------- scenes (lt = time into section, dur = section length) ----------------
def sc_intro(c, t, lt, dur, f):
    c.save(); cam(c, 960, 600, 1.02 + 0.05 * ease(lt / dur))
    room(c, t)
    jump = 140 * (1 - ease(lt / 0.5)) if lt < 0.5 else 0
    hand = pip_m(c, 820, 1000, 0.9, t, f, pose="hold" if lt > 0.9 else "cheer", expr="surprise" if lt < 0.7 else "sparkle", jump=jump)
    if lt > 0.9 and hand: magnifier(c, hand[0] + 10, hand[1] - 30, 1.1, t)
    if lt > 1.2:
        kb = back((lt - 1.2) / 0.6)
        bo(c, 1200, 1000, 0.62, t, happy=True, look=(-0.6, 0), jump=40 * bounce(pipkit.BEAT_OVERRIDE[0] or 0))
    c.restore()
    sx = [200, 470, 1450, 1720]
    for i, kind in enumerate(("circle", "square", "triangle", "star")):
        t0 = 1.6 + i * 0.35
        if lt > t0:
            k = min(1.2, back((lt - t0) / 0.5))
            shape_friend(c, kind, sx[i], 700 + (1 - min(1, k)) * 400, 72 * max(0.05, k), t, i * 0.25)
    if lt > 0.6:
        k = back((lt - 0.6) / 0.5)
        c.save(); c.translate(960, 130); c.scale(0.9 * k, 0.9 * k)
        rrect(c, -400, -80, 800, 160, 60); solid(c, (1, 1, 1), 8, ORANGE); text(c, "Shapes Hunt!", 0, 0, 110, ORANGE); c.restore()
    vignette(c)

def badge(c, kind, t, lt, dur, x, y, r, count_t0, count_rate=0.55):
    kb = back((lt - 0.8) / 0.6) if lt > 0.8 else 0
    if kb > 0.01:
        cnt = max(0, (lt - count_t0) / count_rate) if count_t0 is not None else 0
        c.save(); c.translate(x, y); c.scale(kb, kb); c.translate(-x, -y)
        circle(c, x, y, r * 1.75); fill(c, (1, 1, 1), 0.75); c.set_line_width(6); c.set_source_rgba(*SHAPE_COL[kind], 0.8); c.stroke()
        shape_friend(c, kind, x, y, r, t, 0.3, count=cnt)
        c.restore()

def sc_circle(c, t, lt, dur, f):
    half = dur * 0.5
    c.save(); cam(c, 900, 600, 1.0)
    room(c, t)
    roll_in = ease(lt / 1.2)
    bx = -100 + (BALL[0] + 100) * roll_in
    ball(c, bx, BALL[1], BALL[2], t, roll=bx / BALL[2])
    if lt < half:
        pip_m(c, 700, 1000, 0.88, t, f, mirror=True, pose="point" if lt > 0.6 else "think", look=(-0.7, 0.2), expr="sparkle" if lt > half * 0.6 else "normal")
        glow_ring(c, "circle", bx, BALL[1], BALL[2] + 14, t, back((lt - 1.0) / 0.5))
    else:
        pip_m(c, 760, 1000, 0.88, t, f, mirror=False, pose="point", look=(0.4, -0.8), expr="sparkle" if lt > half * 1.5 else "normal")
        glow_ring(c, "circle", CLOCK[0], CLOCK[1], CLOCK[2] + 14, t, back((lt - half - 0.3) / 0.5))
    bo(c, 1150, 1000, 0.6, t, happy=True, look=(-0.8 if lt < half else 0, -0.3 if lt > half else 0), tilt=0.2 * math.sin(t * 2))
    c.restore()
    badge(c, "circle", t, lt, dur, 1580 if lt < half else 420, 560 if lt < half else 520, 120, None)
    word(c, "CIRCLE", t, t - lt + 0.3, RED, 120, 130)
    if lt < half and lt > half * 0.55: bouncy_word(c, "my ball!", 330, 820, 70, ORANGE, t, t - lt + half * 0.55)
    if lt > half * 1.55: bouncy_word(c, "tick tock!", 1345, 445, 64, ORANGE, t, t - lt + half * 1.55)
    if lt > dur * 0.88: stars_pop(c, t, t - lt + dur * 0.88, 420, 520, GOLD, 0.8)
    vignette(c)

def sc_square(c, t, lt, dur, f):
    half = dur * 0.5
    c.save(); cam(c, 960, 600, 1.0)
    room(c, t)
    if lt < half:
        pip_m(c, 1080, 1000, 0.88, t, f, mirror=False, pose="point" if lt > 0.5 else "think", look=(0.7, -0.4), expr="sparkle" if lt > half * 0.6 else "normal")
        glow_ring(c, "square", FRAME[0], FRAME[1], FRAME[2] + 16, t, back((lt - 0.4) / 0.5))
    else:
        pip_m(c, 780, 1000, 0.88, t, f, mirror=True, pose="point", look=(-0.7, -0.4), expr="sparkle" if lt > half * 1.5 else "normal")
        glow_ring(c, "square", WIN[0], WIN[1], WIN[2] + 22, t, back((lt - half - 0.3) / 0.5))
    bo(c, 1300 if lt < half else 1100, 1000, 0.6, t, happy=True, look=(0.6 if lt < half else -0.8, -0.3))
    c.restore()
    bx, by = (560, 470) if lt < half else (1560, 560)
    badge(c, "square", t, lt, dur, bx, by, 110, 0.9, dur * 0.12)
    word(c, "SQUARE", t, t - lt + 0.3, BLUE, 120, 130)
    if lt > dur * 0.88: stars_pop(c, t, t - lt + dur * 0.88, bx, by, GOLD, 0.8)
    vignette(c)

def sc_triangle(c, t, lt, dur, f):
    half = dur * 0.5
    c.save(); cam(c, 1100, 640, 1.08)
    room(c, t, hat=False)
    if lt < half:
        pip_m(c, 1000, 1000, 0.88, t, f, pose="point" if lt > 0.5 else "cheer", look=(0.5, -0.7), expr="sparkle")
        bo(c, 1260, 1000, 0.58, t, happy=True, look=(0.4, -0.5))
    else:
        pip_m(c, 980, 1000, 0.88, t, f, mirror=False, pose="point", look=(0.8, 0), expr="sparkle" if lt > half * 1.4 else "normal")
        glow_ring(c, "triangle", TABLE_X - 80, 820 - 92, 62, t, back((lt - half - 0.3) / 0.5))
        bj = 30 * bounce(pipkit.BEAT_OVERRIDE[0] or 0)
        bo(c, 1290, 1000, 0.58, t, happy=True, look=(-0.6, 0), jump=bj)
        hx, hy = 1290, 1000 - bj - 0.58 * 250
        party_hat(c, hx + 6, hy, 0.6, t, 0.15)
        if lt > half * 1.5: glow_ring(c, "triangle", hx + 6, hy - 40, 50, t, back((lt - half * 1.5) / 0.5))
    c.restore()
    badge(c, "triangle", t, lt, dur, 560 if lt < half else 380, 470, 115, 0.9, dur * 0.12)
    word(c, "TRIANGLE", t, t - lt + 0.3, GREEN, 120, 125)
    if lt > dur * 0.88: stars_pop(c, t, t - lt + dur * 0.88, 380, 470, GOLD, 0.8)
    vignette(c)

def sc_bo(c, t, lt, dur, f):
    c.save(); cam(c, 1150, 760, 1.25)
    room(c, t, table_on=False)
    bowl(c, BOWL[0], BOWL[1] - 10, 0.9, t)
    find = dur * 0.25
    bark = abs(math.sin(t * 9)) if lt > dur * 0.6 else 0
    bj = 50 * abs(math.sin(math.pi * (lt - find) / 0.5)) if find < lt < find + 1.0 else 0
    bo(c, 1050, 1000, 0.72, t, happy=lt > find, bark=bark, jump=bj, look=(0.8, 0.5), tilt=0.15 * math.sin(t * 3))
    pip_m(c, 760, 1000, 0.85, t, f, pose="point" if lt > find else "think", look=(0.8, 0.3), expr="giggle" if lt > dur * 0.6 else "sparkle")
    glow_ring(c, "circle", BOWL[0], BOWL[1] - 18, 125, t, back((lt - find) / 0.5))
    c.restore()
    if lt > dur * 0.6: bouncy_word(c, "WOOF WOOF!", 1300, 200, 140, ORANGE, t, t - lt + dur * 0.6)
    else: bouncy_word(c, "Bo found a circle!", 960, 130, 105, RED, t, t - lt + 0.2)
    if lt > find: hearts(c, t, t - lt + find, 1000, 640, 4)
    vignette(c)

def sc_star(c, t, lt, dur, f):
    night = ease(lt / 1.2)
    half = dur * 0.5
    c.save(); cam(c, 1000, 600, 1.02)
    room(c, t, night=night, star_glow=night, table_on=False)
    night_tint(c, night)
    # night light on the floor
    lx, ly = 1500, 900
    c.save(); g = cairo.RadialGradient(lx, ly - 120, 10, lx, ly - 120, 380); g.add_color_stop_rgba(0, 1, 0.95, 0.6, 0.55 * night); g.add_color_stop_rgba(1, 1, 0.95, 0.6, 0)
    c.set_source(g); c.paint(); c.restore()
    rrect(c, lx - 60, ly - 30, 120, 60, 16); solid(c, PURPLE, 5)
    c.save(); c.translate(lx, ly - 120); shape_path(c, "star", 80); shaded(c, tint(GOLD, 0.3 * night), 0, 0, 90, 5); c.restore()
    hand = pip_m(c, 820, 1000, 0.9, t, f, pose="hold" if lt < half else "point", look=(0.5, -0.4) if lt < half else (0.4, -0.9), expr="sparkle")
    if lt < half:
        glow_ring(c, "star", lx, ly - 120, 82, t, back((lt - 0.8) / 0.5))
    else:
        glow_ring(c, "star", 1120, 330, 56, t, back((lt - half - 0.3) / 0.5))
    bo(c, 1170, 1000, 0.58, t, happy=True, look=(0.6, -0.4))
    c.restore()
    for i in range(10):
        sparkle(c, 120 + (i * 191) % 1700, 80 + (i * 113) % 420, 10 + 8 * abs(math.sin(t * 3 + i)), (1, 1, 0.8), 0.6 * night)
    badge(c, "star", t, lt, dur, 380, 540, 110, 0.9, dur * 0.1)
    word(c, "STAR", t, t - lt + 0.3, GOLD, 120, 140)
    if lt > dur * 0.88: stars_pop(c, t, t - lt + dur * 0.88, 380, 540, GOLD, 0.8)
    vignette(c)

def chorus(c, t, lt, dur, f, seed):
    c.save(); cam(c, 960, 600, 1.0)
    room(c, t)
    sunburst(c, t, 960, 640, (1, 1, 1), 0.22)
    pip_m(c, 760, 1000, 0.85, t, f, pose="dance", expr="sparkle")
    bo(c, 1160, 1000, 0.62, t, happy=True, look=(-0.6, 0), jump=40 * bounce(pipkit.BEAT_OVERRIDE[0] or 0))
    # highlights hop around the room, one per beat-ish
    objs = [("circle", CLOCK[0], CLOCK[1], CLOCK[2] + 14), ("square", WIN[0], WIN[1], WIN[2] + 22),
            ("square", FRAME[0], FRAME[1], FRAME[2] + 16), ("triangle", TABLE_X + 120, 820 - 92, 64), ("star", 1120, 330, 48), ("circle", TABLE_X - 80, 784, 70)]
    step = 1.6; i = int(lt / step) % len(objs); k = back((lt % step) / 0.4)
    kind, ox, oy, orr = objs[(i + seed) % len(objs)]
    glow_ring(c, kind, ox, oy, orr, t, k)
    c.restore()
    for j, kind in enumerate(("circle", "square", "triangle", "star")):   # parade of shape friends
        x = ((lt * 220 + j * 480 + seed * 120) % 2300) - 190
        shape_friend(c, kind, x, 470 if j % 2 == 0 else 430, 60, t, j * 0.5)
    if lt < dur * 0.5: word(c, "Look around!", t, t - lt + 0.15, ORANGE, 120, 115)
    else: word(c, "Shapes everywhere!", t, t - lt + dur * 0.5, PURPLE, 120, 105)
    vignette(c)

def sc_chorus1(c, t, lt, dur, f): chorus(c, t, lt, dur, f, 0)
def sc_chorus2(c, t, lt, dur, f): chorus(c, t, lt, dur, f, 3)

def sc_outro(c, t, lt, dur, f):
    c.save(); cam(c, 960, 600, 1.05)
    room(c, t)
    sunburst(c, t, 960, 620, (1, 1, 1), 0.3)
    j = 60 * abs(math.sin(math.pi * lt / 0.6))
    pip_m(c, 800, 1000, 0.85, t, f, pose="cheer", expr="sparkle", jump=j)
    bo(c, 1150, 1000, 0.62, t, happy=True, jump=j * 0.8, paw_wave=True)
    c.restore()
    xs = [220, 480, 1440, 1700]
    for i, kind in enumerate(("circle", "square", "triangle", "star")):
        t0 = i * dur * 0.11
        if lt > t0:
            k = min(1.2, back((lt - t0) / 0.5))
            shape_friend(c, kind, xs[i], 520, 95 * max(0.05, k), t, i * 0.5)
            if lt < dur * 0.5: text(c, kind.upper(), xs[i], 720, 46, SHAPE_COL[kind], min(1, k))
    confetti(c, t - lt + dur * 0.5, t, 960, 0, 70, 5)
    if lt > dur * 0.5: bouncy_word(c, "Pip-pip hooray!", 960, 140, 115, PINK, t, t - lt + dur * 0.5)
    else: bouncy_word(c, "Shapes!", 960, 140, 120, ORANGE, t, t - lt + 0.2)
    vignette(c)

SCENES = {"intro": sc_intro, "circle": sc_circle, "square": sc_square, "chorus1": sc_chorus1, "triangle": sc_triangle,
          "bo": sc_bo, "star": sc_star, "chorus2": sc_chorus2, "outro": sc_outro}


def thumbnail(surf, c):
    """Draw the 1920x1080 thumbnail art (saved as 1280x720 JPEG by the engine)."""
    t = 3.0
    room(c, t); blur_surface(surf, 8); sunburst(c, t, 560, 620, (1, 1, 1), 0.3)
    c.save(); cam(c, 640, 640, 1.3)
    hand = pip(c, 600, 1000, 0.9, t, pose="hold", expr="sparkle")
    if hand: magnifier(c, hand[0] + 10, hand[1] - 30, 1.2, t)
    bo(c, 330, 1000, 0.6, t, happy=True, look=(0.6, 0))
    c.restore()
    for kind, x, y, r in (("circle", 1230, 250, 95), ("square", 1560, 250, 90), ("triangle", 1250, 800, 95), ("star", 1590, 800, 100)):
        shape_friend(c, kind, x, y, r, t, x * 0.01)
    text(c, "SHAPES!", 1500, 530, 170, ORANGE, 1.0, -0.05)
    vignette(c, 0.25)

VARIANTS = [(1.0, 960, 540), (1.06, 960, 520), (1.0, 960, 540), (1.05, 980, 540)]
