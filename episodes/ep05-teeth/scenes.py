"""Episode 5: Brush Your Teeth (scene file for engine/build.py). Scenes are written against section start/length so they sync to any song."""
import cairocffi as cairo, numpy as np, math
import pipkit
from pipkit import *

FPS = 30
MOUTH = None  # set when a song is synced (array, 30 fps)
def mo(f):
    return float(MOUTH[min(f, len(MOUTH) - 1)]) if MOUTH is not None else 0.0

WALL_T, WALL_B = hexc("#C9E7FF"), hexc("#EEF7FF")
GOLD = hexc("#FFC531"); PINK = hexc("#FF5C8A"); BLUE = hexc("#3388FF"); GREEN = hexc("#2DCC5E"); PURPLE = hexc("#9A6BFF")
TOP_Y = 840          # counter top
PX, PY = 960, 1010   # Pip's feet (hidden behind the counter)
SINKX = 560

# ---------------- props ----------------
def window(c, t, night):
    rrect(c, 120, 120, 340, 300, 34); solid(c, (1, 1, 1), 8, hexc("#8DB8D8"))
    c.save(); rrect(c, 138, 138, 304, 264, 22); c.clip()
    day_t, day_b = hexc("#6FCBFF"), hexc("#D8F5FF"); nt, nb = hexc("#2B2F7A"), hexc("#5A4FA8")
    mix = lambda a, b: tuple(a[i] * (1 - night) + b[i] * night for i in range(3))
    g = cairo.LinearGradient(0, 138, 0, 402); g.add_color_stop_rgb(0, *mix(day_t, nt)); g.add_color_stop_rgb(1, *mix(day_b, nb)); c.set_source(g); c.paint()
    if night < 0.95: sun(c, t, 300, 230 + 200 * night, 50)
    if night > 0.05:
        k = night
        c.save(); c.translate(300, 230 + 160 * (1 - k))
        circle(c, 0, 0, 52); shaded(c, hexc("#FFF2A8"), 0, 0, 52, 4); circle(c, 22, -14, 46); fill(c, mix(day_t, nt))
        c.restore()
        for i in range(7):
            star(c, 160 + (i * 53) % 270, 160 + (i * 37) % 200, 8 + 3 * math.sin(t * 4 + i), hexc("#FFF2A8"), t * 0.5, k)
    cloud(c, 210 + 18 * math.sin(t * 0.4), 360, 0.55)
    c.restore()
    c.move_to(290, 128); c.line_to(290, 412); c.move_to(128, 270); c.line_to(452, 270); c.set_line_width(10); c.set_source_rgb(1, 1, 1); c.stroke()

def mirror(c, t):
    ellipse(c, 1560, 330, 190, 230); shaded(c, hexc("#FFD23F"), 1560, 330, 230, 6)
    ellipse(c, 1560, 330, 160, 200); g = cairo.LinearGradient(1400, 130, 1720, 530)
    g.add_color_stop_rgb(0, *hexc("#E8FBFF")); g.add_color_stop_rgb(1, *hexc("#A8DDF2")); c.set_source(g); c.fill_preserve()
    c.set_line_width(5); c.set_source_rgb(*INK); c.stroke()
    for k, (a, b) in enumerate([(1470, 220), (1500, 190)]):
        c.move_to(a, b + 60); c.line_to(a + 70, b); c.set_line_width(18 - k * 8); c.set_source_rgba(1, 1, 1, 0.8); c.stroke()
    sparkle(c, 1660, 230, 16 + 8 * abs(math.sin(t * 3)))

def shelf(c, t):
    rrect(c, 640, 360, 300, 20, 8); solid(c, hexc("#F2C48D"), 4)
    for i, (bx, h_, col) in enumerate([(680, 90, "#FF6FB5"), (750, 120, "#2DCC5E"), (830, 80, "#FFD23F")]):
        rrect(c, bx - 26, 360 - h_, 52, h_, 16); shaded(c, hexc(col), bx, 360 - h_ / 2, h_, 4)
        rrect(c, bx - 10, 360 - h_ - 18, 20, 22, 6); solid(c, shade(hexc(col), 0.8), 3)
    duck_small(c, 900, 335, 0.45, t)

def duck_small(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    ellipse(c, 0, 0, 60, 40); shaded(c, hexc("#FFD23F"), 0, 0, 60, 5)
    circle(c, 34, -42, 32); shaded(c, hexc("#FFD23F"), 34, -42, 32, 5)
    c.move_to(62, -44); c.line_to(92, -50); c.line_to(64, -30); c.close_path(); solid(c, hexc("#FF8A3D"), 4)
    circle(c, 44, -52, 6); fill(c, INK); c.restore()

def bathroom(c, t, night=0.0):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *WALL_T); g.add_color_stop_rgb(1, *WALL_B); c.set_source(g); c.paint()
    for x in range(0, 1960, 110):
        c.move_to(x, 480); c.line_to(x, TOP_Y)
    for y in range(480, TOP_Y, 90):
        c.move_to(0, y); c.line_to(W, y)
    c.set_line_width(3); c.set_source_rgba(1, 1, 1, 0.8); c.stroke()
    c.rectangle(0, 472, W, 16); fill(c, hexc("#8ED0FF"))
    window(c, t, night); mirror(c, t); shelf(c, t)

def counter_back(c, t):
    """faucet and sink bowl, drawn behind whoever stands at the counter"""
    rrect(c, SINKX - 26, TOP_Y - 120, 52, 130, 22); shaded(c, hexc("#D8E4EE"), SINKX, TOP_Y - 60, 70, 5, hexc("#8FA8BC"))
    c.move_to(SINKX, TOP_Y - 104); c.curve_to(SINKX, TOP_Y - 170, SINKX + 110, TOP_Y - 170, SINKX + 110, TOP_Y - 100)
    c.set_line_width(34); c.set_source_rgb(*INK); c.stroke_preserve(); c.set_line_width(24); c.set_source_rgb(*hexc("#D8E4EE")); c.stroke()
    for hx in (SINKX - 70, SINKX + 70):
        circle(c, hx, TOP_Y - 30, 20); shaded(c, hexc("#FF8FB0") if hx < SINKX else hexc("#7CC4FF"), hx, TOP_Y - 30, 20, 4)

def counter_front(c, t):
    c.rectangle(0, TOP_Y + 20, W, H); g = cairo.LinearGradient(0, TOP_Y, 0, H)
    g.add_color_stop_rgb(0, *hexc("#7FD6C6")); g.add_color_stop_rgb(1, *hexc("#55BFAE")); c.set_source(g); c.fill()
    for x0 in (80, 560, 1040, 1520):
        rrect(c, x0, TOP_Y + 70, 400, 240, 26); solid(c, hexc("#92E0D2"), 5, shade(hexc("#55BFAE"), 0.7))
        circle(c, x0 + 200, TOP_Y + 110, 12); shaded(c, GOLD, x0 + 200, TOP_Y + 110, 12, 3)
    rrect(c, -20, TOP_Y - 14, W + 40, 44, 18); shaded(c, (1, 1, 1), 960, TOP_Y, 900, 5, hexc("#9BB8C8"))
    ellipse(c, SINKX, TOP_Y - 2, 150, 20); fill(c, hexc("#C7DCE8"))
    ellipse(c, SINKX, TOP_Y + 2, 120, 13); fill(c, hexc("#A9C6D8"))

def cup(c, x, y, s, t, brushes=True, rgb=PURPLE):
    c.save(); c.translate(x, y); c.scale(s, s)
    if brushes:
        for k, col in enumerate((BLUE, PINK)):
            c.save(); c.translate(-14 + 28 * k, -100); c.rotate(-0.25 + 0.5 * k)
            rrect(c, -9, -110, 18, 130, 9); solid(c, col, 4)
            rrect(c, -12, -150, 24, 44, 8); solid(c, (1, 1, 1), 4)
            for j in range(4): c.move_to(-8 + j * 5.5, -148); c.line_to(-8 + j * 5.5, -128)
            c.set_line_width(3); c.set_source_rgb(*col); c.stroke(); c.restore()
    c.move_to(-60, -120); c.line_to(60, -120); c.line_to(48, 0); c.line_to(-48, 0); c.close_path(); shaded(c, rgb, 0, -60, 70, 5)
    c.move_to(-40, -100); c.line_to(-34, -20); c.set_line_width(10); c.set_source_rgba(1, 1, 1, 0.5); c.stroke()
    c.restore()

def paste_tube(c, x, y, s, t, squeeze=0.0):
    """a friendly toothpaste tube lying on the counter"""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-120, -10); c.line_to(80, -40 + 10 * squeeze); c.line_to(80, 0); c.line_to(-120, 0); c.close_path()
    c.move_to(-130, -55); c.curve_to(-60, -70, 40, -60, 90, -42); c.line_to(90, -2); c.line_to(-130, -2); c.close_path()
    shaded(c, (1, 1, 1), -20, -30, 110, 5, hexc("#9BB8C8"))
    c.move_to(-128, -42); c.curve_to(-60, -54, 20, -48, 86, -32); c.set_line_width(14); c.set_source_rgb(*BLUE); c.stroke()
    rrect(c, 88, -40, 30, 36, 6); solid(c, PINK, 4)
    rrect(c, -150, -60, 26, 62, 6); solid(c, hexc("#DDE8F0"), 4)
    for ex in (-50, -20): circle(c, ex, -18, 5); fill(c, INK)
    c.arc(-35, -14, 10, 0.3, math.pi - 0.3); c.set_line_width(4); c.set_source_rgb(*INK); c.stroke()
    c.restore()

def toothbrush(c, hx, hy, ax, ay, rgb=BLUE, length=200, paste=True):
    """handle held at (hx,hy), bristles pointing at (ax,ay)"""
    d = math.hypot(ax - hx, ay - hy) or 1; ux, uy = (ax - hx) / d, (ay - hy) / d
    ang = math.atan2(uy, ux)
    c.save(); c.translate(hx, hy); c.rotate(ang)
    rrect(c, -70, -13, length + 30, 26, 13); shaded(c, rgb, length / 2 - 30, 0, length / 2, 4)
    rrect(c, length - 50, -16, 70, 30, 10); solid(c, (1, 1, 1), 4)
    for j in range(7): c.move_to(length - 44 + j * 9, -16); c.line_to(length - 44 + j * 9, -40)
    c.set_line_width(5); c.set_source_rgb(*tint(rgb, 0.4)); c.stroke()
    if paste:
        blob(c, [(length - 30, -44, 12), (length - 12, -48, 13), (length + 6, -44, 11)], (1, 1, 1), length - 12, -46, 20, 3)
        c.move_to(length - 34, -46); c.line_to(length + 6, -46); c.set_line_width(5); c.set_source_rgb(*hexc("#7CC4FF")); c.stroke()
    c.move_to(-50, -5); c.line_to(length - 70, -5); c.set_line_width(6); c.set_source_rgba(1, 1, 1, 0.45); c.stroke()
    c.restore()

def foam_dots(c, x, y, s, t, amt, seed=1):
    if amt <= 0.02: return
    r = np.random.default_rng(seed)
    for i in range(int(4 + 10 * amt)):
        a = r.uniform(0, TAU); d = r.uniform(40, 80) * s
        bx = x + math.cos(a) * d * 1.2; by = y + math.sin(a) * d * 0.55 + 6 * math.sin(t * 5 + i)
        rad = r.uniform(7, 15) * s * (0.6 + 0.4 * amt)
        circle(c, bx, by, rad); c.set_source_rgba(1, 1, 1, 0.95); c.fill_preserve(); c.set_line_width(2); c.set_source_rgba(0.55, 0.75, 0.95, 0.9); c.stroke()

def bubbles(c, t, n=12, seed=2, x0=0, x1=1920, ybase=900):
    r = np.random.default_rng(seed)
    for i in range(n):
        sp = r.uniform(40, 90); ph = r.uniform(0, 10)
        y = ybase - ((t * sp + ph * 80) % 900); x = r.uniform(x0, x1) + 30 * math.sin(t * 1.2 + i)
        rad = r.uniform(12, 30)
        circle(c, x, y, rad); c.set_source_rgba(0.85, 0.95, 1, 0.25); c.fill_preserve(); c.set_line_width(2.5); c.set_source_rgba(0.6, 0.8, 1, 0.8); c.stroke()
        c.arc(x, y, rad * 0.7, -2.4, -1.4); c.set_line_width(4); c.set_source_rgba(1, 1, 1, 0.9); c.stroke()

def drops(c, t0, t, x, y, n=30, seed=3, power=1.0, up=True):
    if t < t0 or t > t0 + 1.4: return
    r = np.random.default_rng(seed); dt = t - t0
    for i in range(n):
        a = r.uniform(-math.pi * 0.9, -math.pi * 0.1) if up else r.uniform(0.2, math.pi - 0.2)
        v = r.uniform(400, 900) * power
        px = x + math.cos(a) * v * dt; py = y + math.sin(a) * v * dt + 1100 * dt * dt
        rad = r.uniform(7, 16) * (1 - dt / 1.4)
        c.save(); c.translate(px, py)
        c.move_to(0, -rad * 1.6); c.curve_to(rad, -rad * 0.2, rad, rad, 0, rad); c.curve_to(-rad, rad, -rad, -rad * 0.2, 0, -rad * 1.6)
        fill(c, hexc("#6CC8F5"), 0.9); circle(c, -rad * 0.3, 0, rad * 0.3); fill(c, (1, 1, 1), 0.8); c.restore()

def tooth_path(c):
    c.move_to(-70, -60); c.curve_to(-75, -110, -25, -118, 0, -95); c.curve_to(25, -118, 75, -110, 70, -60)
    c.curve_to(68, 0, 60, 40, 48, 85); c.curve_to(42, 105, 22, 105, 18, 80); c.curve_to(12, 50, -12, 50, -18, 80)
    c.curve_to(-22, 105, -42, 105, -48, 85); c.curve_to(-60, 40, -68, 0, -70, -60); c.close_path()

def tooth_friend(c, x, y, s, t, beat=0.0, shine=1.0):
    """Sparkle the tooth: an original happy tooth character"""
    if BEAT_OVERRIDE[0] is not None: beat = BEAT_OVERRIDE[0]
    hop = 28 * bounce(beat)
    shadow(c, x, y + 100 * s, 90 * s)
    c.save(); c.translate(x, y - hop); c.scale(s, s); c.rotate(0.08 * math.sin(math.pi * beat))
    for side in (-1, 1):   # little arms waving
        a = -0.9 + 0.5 * math.sin(t * 8 + side)
        c.move_to(side * 62, -10); c.line_to(side * (62 + 50 * math.cos(a)), -10 + 50 * math.sin(a) * 1.0)
        c.set_line_width(18); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*INK); c.stroke_preserve()
        c.set_line_width(10); c.set_source_rgb(1, 1, 1); c.stroke()
    tooth_path(c); shaded(c, (1, 1, 1), 0, -20, 110, 6, hexc("#9BB8C8"))
    glossy_spot(c, -38, -70, 16, 26, -0.4, 0.9)
    bl = blink(t, 1.3)
    for ex in (-26, 26):
        ellipse(c, ex, -38, 13, 17 * max(0.1, bl)); fill(c, INK)
        if bl > 0.5: circle(c, ex - 4, -44, 5); fill(c, (1, 1, 1))
    for ex in (-46, 46):
        circle(c, ex, -12, 12); fill(c, hexc("#FF8FB0"), 0.7)
    c.move_to(-22, -12); c.curve_to(-14, 12, 14, 12, 22, -12); c.close_path(); solid(c, hexc("#6E1A28"), 4, INK)
    c.restore()
    if shine > 0:
        for i in range(4):
            a = t * 1.5 + i * TAU / 4
            sparkle(c, x + math.cos(a) * 130 * s, y - hop - 40 * s + math.sin(a) * 120 * s, (14 + 8 * abs(math.sin(t * 5 + i))) * s * shine, hexc("#FFF6B0"))

def smile_chart(c, x, y, r, t, row, prog):
    """learning bubble: a big smile, the row being brushed glows and gets sparkles"""
    circle(c, x, y, r); shaded(c, (1, 1, 1), x, y, r, 7, PINK)
    c.save(); c.translate(x, y); s = r / 230; c.scale(s, s)
    c.move_to(-170, -30); c.curve_to(-120, -110, 120, -110, 170, -30); c.curve_to(150, 120, -150, 120, -170, -30); c.close_path()
    solid(c, hexc("#C2384E"), 6, INK)
    ellipse(c, 0, 50, 90, 30); fill(c, hexc("#FF7286"))
    c.move_to(-160, -36); c.curve_to(-110, -92, 110, -92, 160, -36); c.line_to(150, -20); c.curve_to(100, -66, -100, -66, -150, -20); c.close_path(); fill(c, hexc("#FF9EB0"))
    c.move_to(-150, 50); c.curve_to(-100, 108, 100, 108, 150, 50); c.line_to(140, 34); c.curve_to(100, 80, -100, 80, -140, 34); c.close_path(); fill(c, hexc("#FF9EB0"))
    rows = {"top": [(-112 + i * 45, -50 + 9 * abs(i - 2.5) ** 1.3) for i in range(6)],
            "bottom": [(-112 + i * 45, 62 - 9 * abs(i - 2.5) ** 1.3) for i in range(6)]}
    for name, pts in rows.items():
        on = name == row
        for i, (tx_, ty_) in enumerate(pts):
            clean = on and prog > (i + 0.5) / 6
            h_ = 44
            rrect(c, tx_ - 20, ty_ - (0 if name == "top" else h_), 40, h_, 12)
            col = (1, 1, 1) if (clean or not on) else hexc("#FFF4D6")
            solid(c, col, 4, INK)
            if on and not clean: rrect(c, tx_ - 20, ty_ - (0 if name == "top" else h_), 40, h_, 12); c.set_line_width(5); c.set_source_rgba(1, 0.8, 0.2, 0.9); c.stroke()
            if clean: sparkle(c, tx_ + 8, ty_ + (14 if name == "top" else -30), 9 + 5 * abs(math.sin(t * 6 + i)), hexc("#FFE45C"))
    c.restore()
    if row:
        pts = rows[row]; i = min(5, int(prog * 6)); tx_, ty_ = pts[i]
        bx = x + (tx_ + 18 * math.cos(t * 14)) * r / 230; by = y + (ty_ + (22 if row == "top" else -22) + 14 * math.sin(t * 14)) * r / 230
        toothbrush(c, bx + 95 * r / 230, by + (95 if row == 'top' else 80) * r / 230, bx, by, GREEN, 120 * r / 230, False)

def sky_word(c, word, t, t0, rgb, y=130, size=120):
    if t >= t0: bouncy_word(c, word, 960, y, size, rgb, t, t0)

def pip_at_counter(c, t, f, x=PX, s=1.0, pose="brush", expr="normal", brush=True, foam=0.0, look=(0, 0), blush=0.0, jump=0.0):
    hand = pip(c, x, PY, s, t, mouth=mo(f), pose=pose, expr=expr, shadow_on=False, look=look, blush=blush, jump=jump)
    my = PY - jump - (400 - 112 * 1.07) * s
    if brush and pose in ("brush", "brush_low") and hand:
        mx_ = x + 34 * s; myy = my + (-6 if pose == "brush" else 14) * s
        foam_dots(c, x + 10 * s, my + 8 * s, s, t, foam, 5)
        toothbrush(c, hand[0] + 30 * s, hand[1] + 26 * s, mx_, myy, BLUE, 150 * s)
    return hand, my

# ---------------- scenes (lt = time into section, dur = section length) ----------------
def sc_intro(c, t, lt, dur, f):
    bathroom(c, t); counter_back(c, t)
    pk = back((lt - 0.2) / 0.6) if lt > 0.2 else 0
    c.save(); cam(c, 960, 560, 1.0 + 0.05 * ease(lt / dur))
    hand, my = pip_at_counter(c, t, f, pose="cheer" if lt < 1.4 else "hold", expr="surprise" if 0.2 < lt < 0.8 else "sparkle", brush=False)
    if lt >= 1.4 and hand: toothbrush(c, hand[0] - 10, hand[1] + 40, hand[0] - 10, hand[1] - 200, BLUE, 170)
    if lt > 0.8:
        kb = back((lt - 0.8) / 0.6)
        bo(c, 1500, TOP_Y + (1 - min(1, kb)) * 260, 0.62, t, happy=True, look=(-0.7, 0))
    counter_front(c, t)
    cup(c, 1250, TOP_Y, 0.8, t); paste_tube(c, 760, TOP_Y - 6, 0.9, t)
    c.restore()
    bubbles(c, t, 8)
    if lt > 1.0:
        k = back((lt - 1.0) / 0.5)
        c.save(); c.translate(960, 120); c.scale(0.85 * k, 0.85 * k)
        rrect(c, -380, -80, 760, 160, 60); solid(c, (1, 1, 1), 8, BLUE); text(c, "Brush Time!", 0, 0, 110, BLUE); c.restore()
    vignette(c)

def brushing(c, t, lt, dur, f, row):
    bathroom(c, t); counter_back(c, t)
    c.save(); cam(c, 1060, 600, 1.12)
    foam = ease(lt / (dur * 0.6))
    late = lt > dur * 0.72
    pip_at_counter(c, t, f, x=780, pose="brush" if row == "top" else "brush_low",
                   expr=("sparkle" if late else "normal") if row == "top" else ("giggle" if late else "normal"), foam=foam, look=(0.3, 0))
    bo(c, 1210, TOP_Y, 0.5, t, happy=True, look=(-0.6, -0.2), tilt=0.25 * math.sin(t * 2))
    counter_front(c, t); cup(c, 1100, TOP_Y, 0.7, t, brushes=False, rgb=GREEN)
    c.restore()
    kb = back((lt - 0.3) / 0.5) if lt > 0.3 else 0
    if kb > 0.01:
        c.save(); c.translate(1460, 520); c.scale(kb, kb); c.translate(-1460, -520)
        smile_chart(c, 1460, 520, 250, t, row, min(1, lt / (dur * 0.85)))
        c.restore()
    sky_word(c, "TOP TEETH" if row == "top" else "BOTTOM TEETH", t, t - lt + 0.2, PINK if row == "top" else PURPLE, 110, 110)
    if late: stars_pop(c, t, t - lt + dur * 0.72, 860, 560, hexc("#FFD23F"), 0.8)
    vignette(c)

def sc_top(c, t, lt, dur, f): brushing(c, t, lt, dur, f, "top")
def sc_bottom(c, t, lt, dur, f): brushing(c, t, lt, dur, f, "bottom")

def chorus(c, t, lt, dur, f, n0, n1, seed):
    night = n0 + (n1 - n0) * ease((lt - dur * 0.45) / (dur * 0.25))
    bathroom(c, t, night)
    sunburst(c, t, 960, 620, (1, 1, 1), 0.22)
    c.save(); cam(c, 960, 600, 1.0)
    pip(c, 560, 1000, 0.82, t, mouth=mo(f), pose="dance", expr="sparkle", shadow_on=True)
    bo(c, 1400, 1000, 0.7, t, happy=True, look=(-0.6, 0), jump=40 * bounce(pipkit.BEAT_OVERRIDE[0] or 0))
    tooth_friend(c, 980, 830, 1.35, t)
    c.restore()
    bubbles(c, t, 10, seed)
    if lt < dur * 0.45: sky_word(c, "Brush your teeth!", t, t - lt + 0.15, BLUE, 120, 105)
    else:
        sky_word(c, "Morning and night!" , t, t - lt + dur * 0.45, hexc("#FF8A3D") if n1 < 0.5 else PURPLE, 120, 105)
    vignette(c)

def sc_chorus1(c, t, lt, dur, f): chorus(c, t, lt, dur, f, 0.0, 1.0, 11)
def sc_chorus2(c, t, lt, dur, f): chorus(c, t, lt, dur, f, 1.0, 0.0, 12)

def sc_bo(c, t, lt, dur, f):
    """Bo gets his own doggy toothbrush"""
    bathroom(c, t); counter_back(c, t)
    c.save(); cam(c, 1100, 620, 1.25)
    give = dur * 0.3
    hand = pip(c, 820, PY, 1.0, t, mouth=mo(f), pose="point" if lt < give else "cheer", expr="giggle" if lt > give + 0.6 else "normal", shadow_on=False, look=(0.8, 0))
    bark = abs(math.sin(t * 9)) if lt > dur * 0.7 else 0
    bo(c, 1290, TOP_Y, 0.78, t, happy=lt > give, bark=bark, look=(-0.4, 0), tilt=0.15 * math.sin(t * 3))
    bmx, bmy = 1290, TOP_Y - 140 * 0.78
    if lt < give and hand:
        toothbrush(c, hand[0] - 20, hand[1] + 20, hand[0] + 150, hand[1] + 10, hexc("#FF8A3D"), 150, True)
    elif lt >= give:
        sc_ = 0.78; scrub = 14 * math.sin(t * 14)
        foam_dots(c, bmx, bmy + 6, 0.8, t, ease((lt - give) / 1.0), 9)
        bone_brush(c, bmx + 150 + scrub, bmy + 30, bmx + 30 + scrub, bmy + 2)
    counter_front(c, t); paste_tube(c, 640, TOP_Y - 6, 0.9, t)
    c.restore()
    if lt > give: bubbles(c, t, 10, 7, 1100, 1700)
    if lt > dur * 0.7: bouncy_word(c, "WOOF!", 1500, 180, 150, hexc("#FF8A3D"), t, t - lt + dur * 0.7)
    else: bouncy_word(c, "Bo's turn!", 960, 130, 110, GREEN, t, t - lt + 0.2)
    vignette(c)

def bone_brush(c, hx, hy, ax, ay):
    """doggy toothbrush: orange handle with a bone-shaped end"""
    toothbrush(c, hx, hy, ax, ay, hexc("#FF8A3D"), 130, True)
    d = math.hypot(ax - hx, ay - hy) or 1; ux, uy = (ax - hx) / d, (ay - hy) / d
    ex, ey = hx - ux * 70, hy - uy * 70
    c.save(); c.translate(ex, ey); c.rotate(math.atan2(uy, ux))
    blob(c, [(0, -16, 15), (0, 16, 15), (-10, 0, 14)], (1, 1, 1), 0, 0, 20, 4)
    c.restore()

def sc_rinse(c, t, lt, dur, f):
    bathroom(c, t); counter_back(c, t)
    c.save(); cam(c, 760, 600, 1.15)
    first = lt < dur * 0.45
    hand = pip(c, 820, PY, 1.0, t, mouth=mo(f), pose="hold", expr="giggle" if not first else "normal", shadow_on=False, look=(-0.6, 0.3))
    if hand: cup(c, hand[0] + 10, hand[1] + 70, 0.55, t, brushes=False, rgb=PINK)
    bo(c, 1240, TOP_Y, 0.55, t, happy=True, look=(-0.8, 0))
    # running water
    c.move_to(SINKX + 110, TOP_Y - 92)
    for k in range(12): c.line_to(SINKX + 110 + 5 * math.sin(t * 20 + k), TOP_Y - 92 + k * 8)
    c.set_line_width(14); c.set_source_rgba(0.45, 0.8, 1, 0.85); c.stroke()
    counter_front(c, t)
    c.restore()
    for k in range(int(dur / 0.9) + 1):
        drops(c, t - lt + 0.2 + k * 0.9, t, 640, 830, 16, 40 + k, 0.7)
    bubbles(c, t, 8, 9, 300, 1100)
    if first: bouncy_word(c, "Splish splash!", 960, 130, 110, BLUE, t, t - lt + 0.2)
    else: bouncy_word(c, "SWISH!", 960, 130, 140, hexc("#1FB5A8"), t, t - lt + dur * 0.45)
    if lt > dur * 0.8: stars_pop(c, t, t - lt + dur * 0.8, 960, 480, hexc("#FFD23F"), 0.9)
    vignette(c)

def sc_outro(c, t, lt, dur, f):
    bathroom(c, t)
    sunburst(c, t, 960, 620, (1, 1, 1), 0.28)
    c.save(); cam(c, 960, 600, 1.1)
    j = 60 * abs(math.sin(math.pi * lt / 0.6))
    pip(c, 760, 1010, 0.92, t, mouth=mo(f), pose="cheer", expr="sparkle", jump=j)
    bo(c, 1180, 1010, 0.75, t, happy=True, jump=j * 0.8, paw_wave=True)
    tooth_friend(c, 1480, 760, 0.8, t)
    c.restore()
    for i in range(14): sparkle(c, 200 + (i * 137) % 1500, 150 + (i * 97) % 600, 14 + 10 * abs(math.sin(t * 4 + i)), (1, 1, 0.8))
    confetti(c, t - lt + dur * 0.5, t, 960, 0, 70, 5)
    if lt < dur * 0.45: bouncy_word(c, "Shiny smiles!", 960, 140, 115, BLUE, t, t - lt + 0.2)
    else: bouncy_word(c, "Pip-pip hooray!", 960, 140, 115, PINK, t, t - lt + dur * 0.45)
    vignette(c)

SCENES = {"intro": sc_intro, "top": sc_top, "chorus1": sc_chorus1, "bottom": sc_bottom, "bo": sc_bo,
          "rinse": sc_rinse, "chorus2": sc_chorus2, "outro": sc_outro}


def thumbnail(surf, c):
    """Draw the 1920x1080 thumbnail art (saved as 1280x720 JPEG by the engine)."""
    t = 3.0
    bathroom(c, t); blur_surface(surf, 8); sunburst(c, t, 640, 600, (1, 1, 1), 0.28)
    c.save(); cam(c, 640, 600, 1.35)
    counter_back(c, t)
    pip_at_counter(c, t, 0, x=640, pose="brush", expr="sparkle", foam=1.0)
    bo(c, 290, TOP_Y, 0.55, t, happy=True, look=(0.6, 0))
    counter_front(c, t)
    c.restore()
    tooth_friend(c, 260, 330, 0.75, t)
    text(c, "BRUSH", 1500, 380, 190, BLUE, 1.0, -0.05)
    text(c, "YOUR", 1500, 580, 150, hexc("#FF8A3D"), 1.0, -0.05)
    text(c, "TEETH!", 1520, 790, 200, PINK, 1.0, -0.05)
    vignette(c, 0.25)

VARIANTS = [(1.0, 960, 540), (1.08, 920, 520), (1.0, 960, 540), (1.06, 1000, 520)]
SCENE_VARIANTS = {"top": [(1.0, 960, 540), (1.06, 960, 540), (1.0, 960, 540)],
                  "bottom": [(1.0, 960, 540), (1.06, 960, 540), (1.0, 960, 540)],
                  "chorus1": [(1.0, 960, 540), (1.05, 960, 540)], "chorus2": [(1.0, 960, 540), (1.05, 960, 540)]}
