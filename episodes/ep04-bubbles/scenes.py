"""Episode 4: Bubble Counting 1 to 10 (scene file for engine/build.py)."""
import cairocffi as cairo, math, json, os
import numpy as np
import pipkit
from pipkit import *

MOUTH = None
SURF = None
def mo(f):
    return float(MOUTH[min(f, len(MOUTH) - 1)]) if MOUTH is not None else 0.0

COLS = [hexc(h) for h in ("#FF4D5E", "#FF8A3D", "#F7B500", "#2DBE5A", "#1FB5A8", "#2F80FF", "#7A5CFF", "#C04DE0", "#FF5CA8", "#E2453C")]
SLOTS = [(250 + 355 * (i % 5), 165 if i < 5 else 400) for i in range(10)]
MACH = hexc("#8C6BFF")

# ---------------- timing: when each number is sung ----------------
# measured on the published song (Suno 93a57d76); set to None to estimate from the lyric lines instead
SUNG_UP = [4.4, 5.5, 8.55, 9.76, 12.9, 13.96, 16.75, 17.6, 18.1, 18.56]
SUNG_DOWN = {10: 36.5, 9: 37.4, 8: 38.05, 7: 38.9, 6: 39.62, 5: 41.05, 4: 41.65, 3: 42.2, 2: 43.1, 1: 43.78}
SUNG_STOP = 44.12
_CAPS = None
def line_starts(a, b, n):
    """start times of the n lyric lines of the section a..b (evenly spaced in the preview)"""
    global _CAPS
    if MOUTH is not None:
        if _CAPS is None:
            p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "timing.json")
            _CAPS = [x[0] for x in json.load(open(p))["captions"]]
        s = [x for x in _CAPS if a - 0.05 <= x < b - 0.1]
        if len(s) == n: return s + [b]
    return [a + (b - a) * k / n for k in range(n + 1)]

def count_times(a, b):
    if MOUTH is not None and SUNG_UP: return SUNG_UP
    L = line_starts(a, b, 4); out = []
    for k, fr in enumerate([(0.02, 0.34), (0.02, 0.34), (0.02, 0.34), (0.02, 0.17, 0.32, 0.47)]):
        out += [L[k] + (L[k + 1] - L[k]) * x for x in fr]
    return out                      # index 0 -> number 1

def pop_times(a, b):
    if MOUTH is not None and SUNG_DOWN: return SUNG_DOWN, SUNG_STOP
    L = line_starts(a, b, 4); out = {}
    for k, nums in ((2, (10, 9, 8, 7, 6)), (3, (5, 4, 3, 2, 1))):
        for j, n in enumerate(nums): out[n] = L[k] + (L[k + 1] - L[k]) * (0.03 + 0.14 * j)
    return out, L[3] + (L[4] - L[3]) * 0.76

# ---------------- props ----------------
def bubble(c, x, y, r, rgb, t, num=None, seed=0):
    if r < 1: return
    wob = 0.03 * math.sin(t * 4 + seed)
    c.save(); c.translate(x, y); c.scale(1 + wob, 1 - wob)
    circle(c, 0, 0, r)
    g = cairo.RadialGradient(-r * 0.3, -r * 0.35, r * 0.1, 0, 0, r)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.75); g.add_color_stop_rgba(0.6, *tint(rgb, 0.55), 0.55); g.add_color_stop_rgba(1, *rgb, 0.8)
    c.set_source(g); c.fill_preserve(); c.set_line_width(max(3, r * 0.06)); c.set_source_rgb(*shade(rgb, 0.8)); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.new_sub_path(); c.arc(0, 0, r * 0.78, 0.35, 1.2); c.set_line_width(r * 0.07); c.set_source_rgba(1, 1, 1, 0.6); c.stroke()
    if num is not None: text(c, str(num), 0, 0, r * 1.08, rgb)
    ellipse(c, -r * 0.5, -r * 0.58, r * 0.2, r * 0.1, -0.7); fill(c, (1, 1, 1), 0.95)
    c.restore()

def burst(c, t, t0, x, y, r, rgb, seed=0, word=True):
    d = (t - t0) / 0.55
    if not 0 <= d <= 1: return
    e = 1 - (1 - d) ** 3
    circle(c, x, y, r * (1 + 0.6 * e)); c.set_line_width(16 * (1 - d) + 0.5); c.set_source_rgba(1, 1, 1, 1 - d); c.stroke()
    for k in range(12):
        a = k * TAU / 12 + seed; rr = r * (0.8 + 1.5 * e)
        circle(c, x + rr * math.cos(a), y + rr * math.sin(a) + 90 * d * d, (17 if k % 2 else 11) * (1 - d) + 0.5)
        fill(c, rgb if k % 2 else tint(rgb, 0.6), 1 - d * 0.6)
    if word: text(c, "POP!", x, y, r * 0.85, rgb, back(min(1, d * 2.5)) * (1 - ease((d - 0.7) / 0.3)), 0.1 * math.sin(seed * 3))

def little_bubbles(c, t, n=16, seed=2, a=1.0):
    r = np.random.default_rng(seed)
    for i in range(n):
        sp, ph, x0, rad = r.uniform(45, 95), r.uniform(0, 1200), r.uniform(0, 1920), r.uniform(12, 32)
        x, y = x0 + 35 * math.sin(t * 1.1 + i), 1120 - (t * sp + ph) % 1250
        circle(c, x, y, rad); c.set_source_rgba(1, 1, 1, 0.22 * a); c.fill_preserve()
        c.set_line_width(3); c.set_source_rgba(*tint(COLS[i % 10], 0.45), 0.9 * a); c.stroke()
        c.new_sub_path(); c.arc(x, y, rad * 0.65, -2.5, -1.5); c.set_line_width(4); c.set_source_rgba(1, 1, 1, 0.95 * a); c.stroke()

def machine(c, x, y, s, t):
    """smiley bubble machine"""
    b = bounce(pipkit.BEAT_OVERRIDE[0] or 0)
    shadow(c, x, y + 4, 150 * s)
    c.save(); c.translate(x, y); c.scale(s * (1 + 0.03 * b), s * (1 - 0.04 * b))
    for side in (-1, 1): circle(c, side * 75, -18, 26); solid(c, hexc("#4A3A7A"), 5)
    c.move_to(-28, -200); c.line_to(-62, -290); c.line_to(62, -290); c.line_to(28, -200); c.close_path(); shaded(c, hexc("#FFD23F"), 0, -245, 70, 6)
    ellipse(c, 0, -290, 64, 17); solid(c, hexc("#FFF0A8"), 6, shade(hexc("#FFD23F"), 0.55))
    rrect(c, -120, -210, 240, 185, 45); shaded(c, MACH, 0, -120, 150, 6)
    rrect(c, -88, -178, 176, 118, 32); fill(c, tint(MACH, 0.5), 0.9)
    for side in (-1, 1): eye(c, side * 36, -130, 17, 21, blink(t, 1.7), 0, -0.6, hexc("#3A2A6A"), tint(MACH, 0.5), lash=False)
    c.new_sub_path(); c.arc(0, -105, 24, 0.25, math.pi - 0.25); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*INK); c.stroke()
    c.restore()
    for i in range(7):
        ph = (t * 0.45 + i / 7) % 1.0
        bubble(c, x + 70 * s * math.sin(i * 2.3 + ph * 4) * ph * 1.6, y - 295 * s - ph * 330, (10 + 24 * ph) * s * (1 - ease((ph - 0.85) / 0.15)), COLS[i], t, seed=i)

def hill(c, pts, y0, y1, a, b):
    c.move_to(*pts[0])
    for p in pts[1:]: c.curve_to(*p)
    c.line_to(2300, 1300); c.line_to(-300, 1300); c.close_path()
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgb(0, *hexc(a)); g.add_color_stop_rgb(1, *hexc(b)); c.set_source(g); c.fill()

def park(c, t, mach=True):
    sky(c, hexc("#59B8FF"), hexc("#FFE3F3"))
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    for k, h in enumerate(("#FF7A85", "#FFB15C", "#FFE066", "#7FDB8A", "#6FB8FF", "#B79BFF")):   # rainbow
        c.new_sub_path(); c.arc(960, 1010, 880 - k * 34, math.pi, TAU); c.set_line_width(35); c.set_source_rgba(*hexc(h), 0.5); c.stroke()
    clouds(c, t)
    hill(c, [(-300, 760), (200, 560, 600, 600, 960, 700), (1300, 780, 1700, 560, 2300, 660)], 580, 900, "#A9E8C4", "#7FD6A6")
    tree(c, 130, 730, 0.62, t); tree(c, 1790, 700, 0.62, t + 2); tree(c, 1660, 720, 0.45, t + 1)
    hill(c, [(-300, 850), (300, 760, 900, 850, 1300, 810), (1700, 770, 2000, 800, 2300, 830)], 780, 1100, "#86DB72", "#4DB956")
    # pond
    ellipse(c, 1010, 878, 330, 34); solid(c, hexc("#7FD4F7"), 6, hexc("#E9D3A0"))
    for k in range(3):
        px = 840 + k * 130 + 14 * math.sin(t * 1.5 + k)
        c.move_to(px, 872 + k % 2 * 12); c.line_to(px + 70, 872 + k % 2 * 12)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(5); c.set_source_rgba(1, 1, 1, 0.7); c.stroke()
    grass_tufts(c, 930, t, 5)
    for i, (fx, fy) in enumerate([(90, 1000), (330, 1055), (690, 1065), (1290, 1060), (1840, 1050), (1500, 1070)]): flower(c, fx, fy, t, i + 1)
    if mach: machine(c, 1640, 985, 0.95, t)

def wand(c, hand, s, t, ang=0.45):
    x, y = hand
    c.save(); c.translate(x, y); c.rotate(ang + 0.1 * math.sin(t * 5)); c.scale(s, s); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, col in ((24, shade(hexc("#FF5CA8"), 0.55)), (14, hexc("#FF5CA8"))):
        c.move_to(0, 30); c.line_to(0, -80); c.new_sub_path(); c.arc(0, -122, 42, 0, TAU); c.set_line_width(w); c.set_source_rgb(*col); c.stroke()
    circle(c, 0, -122, 34); fill(c, (0.85, 0.95, 1), 0.55)
    c.restore()

def slot_pos(i, t):
    x, y = SLOTS[i]; return x + 10 * math.sin(t * 1.3 + i * 1.7), y + 12 * math.sin(t * 1.9 + i)

# ---------------- scenes ----------------
def sc_intro(c, t, lt, dur, f):
    park(c, t); little_bubbles(c, t, 14)
    c.save(); cam(c, 960, 600, 1.0 + 0.05 * ease(lt / dur))
    k = ease(lt / 1.2); px = -200 + 960 * k
    hand = pip(c, px, 1000, 0.95, t, mouth=mo(f), pose="hold", expr="sparkle", look=(0.6, -0.3))
    wand(c, hand, 1.0, t)
    bo(c, px - 330, 1020, 0.78, t, happy=True, jump=60 * abs(math.sin(t * 6)) if k < 1 else 0, look=(0.6, -0.4))
    c.restore()
    if lt > 0.5:
        b = back((lt - 0.5) / 0.5)
        c.save(); c.translate(960, 165); c.scale(b, b)
        rrect(c, -500, -90, 1000, 180, 80); solid(c, (1, 1, 1), 9, hexc("#2F80FF")); text(c, "Count the Bubbles!", 0, 0, 96, hexc("#2F80FF")); c.restore()
    vignette(c)

def sc_count(c, t, lt, dur, f):
    a = t - lt; T = count_times(a, a + dur)
    park(c, t)
    n = sum(1 for x in T if t >= x)
    tx, ty = SLOTS[max(0, n - 1)]
    lx = max(-1, min(1, (tx - 960) / 600))
    hand = pip(c, 960, 1020, 0.72, t, mouth=mo(f), pose="hold", expr="sparkle" if n % 3 == 0 and n else "normal", look=(lx, -0.8))
    wand(c, hand, 0.8, t)
    hop = abs(math.sin(math.pi * (pipkit.BEAT_OVERRIDE[0] or 0))) * 70
    bo(c, 560, 1035, 0.72, t, happy=True, jump=hop, look=(lx, -0.8))
    wx, wy = hand[0] + 45, hand[1] - 90
    order = [i for i in range(10) if t >= T[i]]
    for i in order:
        d = t - T[i]; k = ease(d / 0.75); x, y = slot_pos(i, t)
        ky = ease(d / 0.45); x, y = wx + 40 + (x - wx - 40) * ease((d - 0.25) / 0.6), wy + (y - wy) * ky   # up first, then across
        r = 98 * back(min(1, d / 0.35)) * (1 + 0.45 * math.sin(math.pi * min(1, d / 1.0)))
        bubble(c, x, y, r, COLS[i], t, i + 1, i)
        if d < 0.8:
            for j in range(6):
                q = j * TAU / 6 + d; sparkle(c, x + (r + 30) * math.cos(q), y + (r + 30) * math.sin(q), 24 * (1 - d / 0.8))
    vignette(c)

def number_row(c, t, lit, y=130):
    for i in range(10):
        on = i < lit; x = 150 + i * 180
        yy = y + 14 * math.sin(t * 5 - i * 0.6)
        bubble(c, x, yy, 86 if i == lit - 1 else 72, COLS[i] if on else hexc("#B9C6D8"), t, i + 1, i)

def lit_count(t, lt, dur):
    a = t - lt; L = line_starts(a, a + dur, 2)
    return max(0, min(10, 1 + int((t - L[1]) / max(0.4, (L[2] - L[1]) * 0.6) * 10))) if t >= L[1] else 0

def sc_chorus1(c, t, lt, dur, f):
    park(c, t); sunburst(c, t, 960, 620, (1, 1, 1), 0.14); little_bubbles(c, t, 12, 7)
    beat = pipkit.BEAT_OVERRIDE[0] or 0
    pip(c, 860, 1025, 1.0, t, mouth=mo(f), pose="dance", expr="sparkle", look=(0, 0))
    bo(c, 1240, 1035, 0.92, t, happy=True, jump=60 * bounce(beat), look=(-0.4, 0), tilt=0.12 * math.sin(t * 4))
    lit = lit_count(t, lt, dur); number_row(c, t, lit)
    if lit == 0: bouncy_word(c, "Count with me!", 960, 305, 105, hexc("#FF5CA8"), t, t - lt + 0.1)
    vignette(c)

def sc_pop(c, t, lt, dur, f):
    a = t - lt; P, stop = pop_times(a, a + dur)
    park(c, t)
    popped = [n for n in range(1, 11) if t >= P[n]]
    cur = min(popped) if popped else 10
    nxt = max(1, cur - 1) if popped else 10
    # Bo runs to where the next bubble is
    def bx(n): return max(180, min(1370, SLOTS[n - 1][0]))
    if popped:
        k = ease((t - P[cur]) / 0.35); box = bx(cur) + (bx(nxt) - bx(cur)) * k
    else: box = 960 + 480 * math.sin(lt * 1.6)
    lx = max(-1, min(1, (SLOTS[cur - 1][0] - 960) / 600))
    stopped = t >= stop
    pip(c, 960, 1020, 0.72, t, mouth=mo(f), pose="wave2" if stopped else ("point" if (popped and lx > 0) or not popped else "wave"),
        expr="surprise" if stopped and t - stop < 0.8 else ("giggle" if popped and t - P[cur] < 0.25 else "normal"), look=(lx, -0.8))
    if 700 < box < 1220: box = 700 if box < 960 else 1220
    bo(c, box, 1040, 0.72, t, happy=True, jump=110 * abs(math.sin(t * 6)) if not stopped else 0, bark=1.0 if popped else 0.0, look=(0, -0.9))
    for n in range(1, 11):
        x, y = slot_pos(n - 1, t if t < P[n] else P[n])
        if t < P[n]:
            r = 98 * (1 + 0.22 * ease((t - P[n] + 0.25) / 0.25)); bubble(c, x, y, r, COLS[n - 1], t, n, n)
    for n in popped:
        x, y = slot_pos(n - 1, P[n]); burst(c, t, P[n], x, y, 105, COLS[n - 1], n)
    if popped and not stopped and t - P[cur] < 1.2:   # the number being sung, big and readable
        pk = back(min(1, (t - P[cur]) / 0.25)); text(c, str(cur), 1300, 640, 250, COLS[cur - 1], pk)
    if stopped:
        bouncy_word(c, "STOP!", 960, 280, 260, hexc("#FF3B3B"), t, stop); stars_pop(c, t, stop, 960, 300, hexc("#FFD23F"), 0.9)
    vignette(c)

def sc_chorus2(c, t, lt, dur, f):
    """Pip and Bo ride inside one giant bubble"""
    park(c, t, mach=False); little_bubbles(c, t, 18, 9)
    rise = ease(lt / 1.5)
    x, y = 960 + 90 * math.sin(lt * 0.9), 800 - 130 * rise + 22 * math.sin(lt * 2)
    c.save(); c.translate(x, y); c.rotate(0.05 * math.sin(lt * 1.4)); c.translate(-x, -y)
    pip(c, x - 95, y + 260, 0.78, t, mouth=mo(f), pose="wave", expr="sparkle", shadow_on=False)
    bo(c, x + 190, y + 235, 0.68, t, happy=True, look=(-0.3, 0.2))
    R = 385
    circle(c, x, y, R); g = cairo.RadialGradient(x - 100, y - 130, 60, x, y, R)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.05); g.add_color_stop_rgba(0.75, 0.7, 0.9, 1, 0.12); g.add_color_stop_rgba(1, 0.75, 0.55, 1, 0.55)
    c.set_source(g); c.fill_preserve(); c.set_line_width(9); c.set_source_rgba(1, 1, 1, 0.95); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.new_sub_path(); c.arc(x, y, R - 35, -2.75, -2.0); c.set_line_width(24); c.set_source_rgba(1, 1, 1, 0.8); c.stroke()
    c.new_sub_path(); c.arc(x, y, R - 30, 0.4, 1.0); c.set_line_width(12); c.set_source_rgba(1, 0.75, 0.95, 0.7); c.stroke()
    c.restore()
    number_row(c, t, lit_count(t, lt, dur))
    vignette(c)

def sc_outro(c, t, lt, dur, f):
    park(c, t, mach=False); sunburst(c, t, 960, 640, (1, 1, 1), 0.22)
    beat = pipkit.BEAT_OVERRIDE[0] or 0
    a = t - lt; L = line_starts(a, a + dur, 2); hooray = t >= L[1]
    fall = max(0.0, 1 - lt / 0.45) ** 2 * 220
    j = fall + (70 * bounce(beat) if hooray else 0)
    burst(c, t, a, 960, 620, 330, hexc("#C04DE0"), 1, word=False)
    pip(c, 830, 1020, 1.0, t, mouth=mo(f), pose="cheer", expr="sparkle" if hooray else "giggle", jump=j)
    bo(c, 1200, 1030, 0.9, t, happy=True, jump=j * 0.8, bark=bounce(beat) if hooray else 0, look=(-0.4, 0))
    if not hooray: bouncy_word(c, "All popped!", 960, 170, 140, hexc("#2F80FF"), t, a + 0.4)
    else:
        bouncy_word(c, "Pip-pip hooray!", 960, 170, 135, hexc("#FF5C8A"), t, L[1])
        confetti(c, L[1], t, 960, 200, 80, 5); confetti(c, L[1] + 1.2, t, 500, 300, 60, 6); confetti(c, L[1] + 1.8, t, 1420, 300, 60, 7)
    vignette(c)

SCENES = {"intro": sc_intro, "count": sc_count, "chorus1": sc_chorus1, "pop": sc_pop, "chorus2": sc_chorus2, "outro": sc_outro}
VARIANTS = [(1.0, 960, 540)]
SCENE_VARIANTS = {}

def thumbnail(surf, c):
    t = 3.0; pipkit.BEAT_OVERRIDE[0] = 0.5
    bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); bc = cairo.Context(bg)
    park(bc, t, mach=False); bg.flush(); blur_surface(bg, 7); bg.mark_dirty()
    c.set_source_surface(bg, 0, 0); c.paint(); sunburst(c, t, 620, 700, (1, 1, 1), 0.25)
    pip(c, 640, 1060, 1.25, t, mouth=0.9, pose="cheer", expr="sparkle", sway=False)
    bo(c, 1130, 1060, 1.05, t, happy=True, look=(0.5, -0.5))
    for n, x, y, r in ((1, 170, 220, 140), (2, 165, 560, 120), (3, 1420, 800, 145), (10, 1735, 850, 165)): bubble(c, x, y, r, COLS[n - 1], t, n, n)
    text(c, "COUNT", 1440, 170, 215, hexc("#FF4D8D"), 1.0, -0.04)
    text(c, "1 to 10!", 1450, 420, 190, hexc("#2F80FF"), 1.0, -0.04)
    vignette(c, 0.2)
