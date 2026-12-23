"""Pip series visual kit: shaded characters, layered world, camera, effects."""
import cairocffi as cairo, numpy as np, math, cv2

W, H, FPS = 1920, 1080, 30
TAU = math.pi * 2

def hexc(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
def shade(rgb, k): return tuple(max(0, v * k) for v in rgb)
def tint(rgb, k): return tuple(v + (1 - v) * k for v in rgb)
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def back(x):
    x = min(max(x, 0), 1); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def elastic(x):
    x = min(max(x, 0), 1)
    return 1 - math.exp(-6 * x) * math.cos(x * 12) if x < 1 else 1
def bounce(beat): return abs(math.sin(math.pi * beat))

INK = hexc("#3A2A2A")
BEAT_OVERRIDE = [None]  # when set, characters bounce to the real music beat

# ---------------- primitives ----------------
def circle(c, x, y, r): c.new_sub_path(); c.arc(x, y, r, 0, TAU)
def ellipse(c, x, y, rx, ry, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(max(rx, 0.01), max(ry, 0.01)); c.new_sub_path(); c.arc(0, 0, 1, 0, TAU); c.restore()
def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def fill(c, rgb, a=1.0): c.set_source_rgba(*rgb, a); c.fill()
def solid(c, rgb, lw=5, line=None):
    c.set_source_rgb(*rgb); c.fill_preserve(); c.set_line_width(lw); c.set_source_rgb(*(line or shade(rgb, 0.55))); c.stroke()
def shaded(c, rgb, cx, cy, r, lw=5, line=None, light=(-0.35, -0.45)):
    """fill current path with soft 3D shading, then outline in a darker tone"""
    g = cairo.RadialGradient(cx + light[0] * r, cy + light[1] * r, r * 0.05, cx, cy, r * 1.15)
    g.add_color_stop_rgb(0, *tint(rgb, 0.38)); g.add_color_stop_rgb(0.5, *rgb); g.add_color_stop_rgb(1, *shade(rgb, 0.78))
    c.set_source(g); c.fill_preserve(); c.set_line_width(lw); c.set_source_rgb(*(line or shade(rgb, 0.5))); c.stroke()
def blob(c, circles, rgb, cx, cy, r, lw=5):
    """several circles merged into one soft shape with a single outer outline"""
    for x, y, rr in circles: circle(c, x, y, rr)
    c.set_line_width(lw * 2); c.set_source_rgb(*shade(rgb, 0.5)); c.stroke()
    for x, y, rr in circles: circle(c, x, y, rr)
    g = cairo.RadialGradient(cx - 0.35 * r, cy - 0.45 * r, r * 0.05, cx, cy, r * 1.15)
    g.add_color_stop_rgb(0, *tint(rgb, 0.38)); g.add_color_stop_rgb(0.5, *rgb); g.add_color_stop_rgb(1, *shade(rgb, 0.78))
    c.set_source(g); c.fill()

def glossy_spot(c, x, y, rx, ry, rot=-0.5, a=0.55):
    ellipse(c, x, y, rx, ry, rot); fill(c, (1, 1, 1), a)
def shadow(c, x, y, rx, a=0.18):
    g = cairo.RadialGradient(x, y, 1, x, y, rx)
    g.add_color_stop_rgba(0, 0.1, 0.2, 0.1, a); g.add_color_stop_rgba(1, 0.1, 0.2, 0.1, 0)
    c.save(); c.translate(x, y); c.scale(1, 0.22); c.translate(-x, -y); c.set_source(g); circle(c, x, y, rx); c.fill(); c.restore()

def text(c, s, x, y, size, rgb, scale=1.0, rot=0.0, outline=(1, 1, 1)):
    if scale <= 0.01: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(scale, scale)
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    xb, yb, tw, th, _, _ = c.text_extents(s)
    c.move_to(-tw / 2 - xb, -th / 2 - yb); c.text_path(s); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_width(size * 0.24); c.set_source_rgb(*INK); c.stroke_preserve()
    c.set_line_width(size * 0.13); c.set_source_rgb(*outline); c.stroke_preserve()
    g = cairo.LinearGradient(0, -th / 2, 0, th / 2); g.add_color_stop_rgb(0, *tint(rgb, 0.25)); g.add_color_stop_rgb(1, *shade(rgb, 0.85))
    c.set_source(g); c.fill(); c.restore()

def bouncy_word(c, s, x, y, size, rgb, t, t0, rot_amp=0.06):
    """letters drop in one by one and keep a gentle wave"""
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    widths = [c.text_extents(ch)[4] for ch in s]; total = sum(widths) * 1.05
    cx = x - total / 2
    for i, ch in enumerate(s):
        k = back((t - t0 - i * 0.07) / 0.45)
        if k > 0.01:
            wy = 14 * math.sin(t * 5 - i * 0.6)
            text(c, ch, cx + widths[i] * 0.52, y + wy - (1 - min(1, k)) * 120, size, rgb, k, rot_amp * math.sin(t * 4 + i))
        cx += widths[i] * 1.05

# ---------------- world ----------------
SKY_TOP, SKY_BOT = hexc("#55C3FF"), hexc("#D8F5FF")

def sky(c, top=SKY_TOP, bot=SKY_BOT):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot); c.set_source(g); c.paint()

def sunburst(c, t, x, y, rgb, a=0.16, n=18):
    c.save(); c.translate(x, y); c.rotate(t * 0.2)
    for i in range(n):
        a0 = i * TAU / n; c.move_to(0, 0); c.arc(0, 0, 2800, a0, a0 + TAU / (2 * n)); c.close_path()
    c.set_source_rgba(*rgb, a); c.fill(); c.restore()

def sun(c, t, x, y, r=90):
    g = cairo.RadialGradient(x, y, r * 0.5, x, y, r * 3.2)
    g.add_color_stop_rgba(0, 1, 0.95, 0.6, 0.55); g.add_color_stop_rgba(1, 1, 0.95, 0.6, 0); c.set_source(g); circle(c, x, y, r * 3.2); c.fill()
    c.save(); c.translate(x, y); c.rotate(t * 0.35)
    for i in range(12):
        c.save(); c.rotate(i * TAU / 12); c.scale(1, 1); rrect(c, r + 14, -10, 46 + 8 * math.sin(t * 3 + i), 20, 10); c.restore()
    fill(c, hexc("#FFC93C")); c.restore()
    circle(c, x, y, r); shaded(c, hexc("#FFE066"), x, y, r, 5, hexc("#F2A900"))
    bl = blink(t, 0.4)
    for ex in (-28, 28):
        ellipse(c, x + ex, y - 10, 9, 13 * bl + 0.5); fill(c, INK)
    c.arc(x, y + 10, 30, 0.25, math.pi - 0.25); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*INK); c.stroke()
    for ex in (-50, 50): ellipse(c, x + ex, y + 20, 14, 9); fill(c, hexc("#FF9AA2"), 0.7)

def cloud(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    parts = [(-70, 10, 55), (-10, -25, 75), (60, 0, 60), (110, 22, 40), (-120, 25, 38)]
    for dx, dy, r in parts: circle(c, dx, dy, r)
    g = cairo.LinearGradient(0, -100, 0, 70); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, *hexc("#DCEBFA"))
    c.set_source(g); c.fill()
    for dx, dy, r in parts[:3]: circle(c, dx - r * 0.25, dy - r * 0.3, r * 0.45)
    fill(c, (1, 1, 1), 0.7); c.restore()

def clouds(c, t, px=0.0, py=0.0, speed=14):
    for i, (x0, y, s) in enumerate([(200, 160, 1.0), (900, 100, 0.8), (1500, 210, 1.15), (2300, 130, 0.9), (2800, 250, 0.7)]):
        x = (x0 + t * speed * (1 + 0.2 * i) - px * 0.1) % 3000 - 400
        cloud(c, x, y - py * 0.1, s)

def blink(t, off=0.0, period=3.3):
    ph = (t + off) % period
    return 1 - max(0, 1 - abs(ph - 0.09) / 0.09) if ph < 0.18 else 1.0

def house(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -90, -120, 180, 120, 10); solid(c, hexc("#FFF3DE"), 5)
    c.move_to(-115, -110); c.line_to(0, -210); c.line_to(115, -110); c.close_path(); solid(c, hexc("#FF6B6B"), 5)
    rrect(c, -25, -70, 50, 70, 22); solid(c, hexc("#8A5A3B"), 4)
    for wx in (-62, 62): rrect(c, wx - 18, -95, 36, 32, 6); solid(c, hexc("#9AD8FF"), 4)
    rrect(c, 45, -205, 28, 50, 4); solid(c, hexc("#C9533F"), 4)
    c.restore()

def tree(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(0.02 * math.sin(t * 1.3 + x))
    c.move_to(-16, 0); c.curve_to(-12, -60, -14, -100, -10, -130); c.line_to(10, -130); c.curve_to(14, -100, 12, -60, 16, 0); c.close_path()
    solid(c, hexc("#9C6B3F"), 4)
    blob(c, [(-50, -150, 70), (45, -165, 78), (0, -230, 78), (75, -110, 52), (-85, -100, 50)], hexc("#43C150"), 0, -165, 150)
    for dx, dy in [(-20, -200), (50, -140), (-60, -120), (30, -250)]: circle(c, dx, dy, 10)
    fill(c, hexc("#FF5C5C")); c.restore()

def flower(c, x, y, t, i, s=1.0):
    sw = math.sin(t * 2.5 + i) * 0.14
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(sw)
    c.move_to(0, 0); c.curve_to(6, -20, -6, -35, 0, -50); c.set_line_width(6); c.set_source_rgb(*hexc("#2E9E44")); c.stroke()
    ellipse(c, 10, -22, 12, 6, -0.6); fill(c, hexc("#3DB54A"))
    pc = [hexc("#FF6FB5"), hexc("#FFD23F"), hexc("#FFFFFF"), hexc("#B98CFF"), hexc("#FF8A3D")][i % 5]
    c.save(); c.translate(0, -52); c.rotate(t * 0.5 + i)
    for k in range(6):
        a = k * TAU / 6; ellipse(c, 16 * math.cos(a), 16 * math.sin(a), 13, 10, a)
    solid(c, pc, 3); c.restore()
    circle(c, 0, -52, 10); solid(c, hexc("#FF9F1C"), 3); c.restore()

def grass_tufts(c, y, t, seed=1, n=26):
    r = np.random.default_rng(seed)
    for i in range(n):
        x = r.uniform(-50, 1970); s = r.uniform(0.7, 1.3); yy = y + r.uniform(0, 140)
        c.save(); c.translate(x, yy); c.scale(s, s)
        for k in (-1, 0, 1):
            sw = 4 * math.sin(t * 2 + x)
            c.move_to(k * 8 - 4, 0); c.curve_to(k * 10, -16, k * 16 + sw, -26, k * 20 + sw, -34); c.line_to(k * 8 + 4, 0)
        fill(c, hexc("#3FAE4A")); c.restore()

def butterfly(c, x, y, t, rgb, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    f = 0.25 + 0.75 * abs(math.sin(t * 16))
    for side in (-1, 1):
        c.save(); c.scale(side * f, 1)
        ellipse(c, 22, -12, 24, 18, -0.4); ellipse(c, 18, 14, 16, 13, 0.4); solid(c, rgb, 3)
        circle(c, 24, -14, 6); fill(c, (1, 1, 1), 0.8); c.restore()
    ellipse(c, 0, 0, 5, 18); fill(c, INK)
    c.move_to(-2, -16); c.curve_to(-8, -30, -14, -32, -16, -34); c.move_to(2, -16); c.curve_to(8, -30, 14, -32, 16, -34)
    c.set_line_width(2.5); c.set_source_rgb(*INK); c.stroke(); c.restore()

def meadow(c, t, px=0.0, py=0.0, house_on=True, seed=1):
    """layered park. px,py = camera offset for parallax (positive = camera moved right/up)"""
    # far hills
    c.save(); c.translate(-px * 0.2, py * 0.25)
    c.move_to(-200, 720); c.curve_to(300, 560, 700, 600, 1000, 680); c.curve_to(1350, 760, 1650, 580, 2200, 650)
    c.line_to(2200, 1400); c.line_to(-200, 1400); c.close_path()
    g = cairo.LinearGradient(0, 560, 0, 900); g.add_color_stop_rgb(0, *hexc("#A6E3A0")); g.add_color_stop_rgb(1, *hexc("#7FD07A")); c.set_source(g); c.fill()
    if house_on: house(c, 420, 640, 0.75)
    tree(c, 1600, 680, 0.55, t); tree(c, 1450, 700, 0.42, t + 1)
    c.restore()
    # mid hills
    c.save(); c.translate(-px * 0.45, py * 0.5)
    c.move_to(-200, 820); c.curve_to(400, 720, 1000, 860, 1400, 800); c.curve_to(1700, 760, 1900, 790, 2300, 810)
    c.line_to(2300, 1500); c.line_to(-200, 1500); c.close_path()
    g = cairo.LinearGradient(0, 720, 0, 1100); g.add_color_stop_rgb(0, *hexc("#78D46A")); g.add_color_stop_rgb(1, *hexc("#55BD52")); c.set_source(g); c.fill()
    tree(c, 1680, 820, 0.9, t + 2)
    c.restore()
    # front ground
    c.save(); c.translate(-px * 0.8, py * 0.9)
    c.move_to(-300, 900); c.curve_to(400, 860, 1200, 930, 2400, 880); c.line_to(2400, 1600); c.line_to(-300, 1600); c.close_path()
    g = cairo.LinearGradient(0, 860, 0, 1100); g.add_color_stop_rgb(0, *hexc("#62C95B")); g.add_color_stop_rgb(1, *hexc("#45AE46")); c.set_source(g); c.fill()
    grass_tufts(c, 900, t, seed)
    for i, (fx, fy) in enumerate([(130, 990), (360, 1040), (1180, 1010), (1440, 1050), (1760, 990), (980, 1070), (560, 960), (-120, 1000), (2050, 1020)]):
        flower(c, fx, fy, t, i + seed)
    c.restore()

def butterflies(c, t, n=2, seed=0):
    cols = [hexc("#FF8FD1"), hexc("#FFD23F"), hexc("#9AD0FF")]
    for i in range(n):
        x = (300 + i * 700 + t * 70 * (1 if i % 2 == 0 else -1)) % 2200 - 140
        y = 520 + i * 90 + 60 * math.sin(t * 1.7 + i * 2) + 25 * math.sin(t * 4.3 + i)
        butterfly(c, x, y, t + i, cols[(i + seed) % 3], 1.1)

def vignette(c, a=0.22):
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, H * 1.05)
    g.add_color_stop_rgba(0, 0.2, 0.1, 0.15, 0); g.add_color_stop_rgba(1, 0.2, 0.1, 0.15, a)
    c.set_source(g); c.paint()

def blur_surface(surf, k=9):
    """depth-of-field: blur the background layer at quarter size (fast)"""
    surf.flush()
    sw, sh = surf.get_width(), surf.get_height(); sc = sw / W
    a = np.ndarray((sh, sw, 4), np.uint8, surf.get_data())
    small = cv2.resize(a, (sw // 4, sh // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), k * sc / 4)
    a[:] = cv2.resize(small, (sw, sh), interpolation=cv2.INTER_LINEAR)
    surf.mark_dirty()

# ---------------- Balloon ----------------
def balloon(c, x, y, s, rgb, t, face=True, wink=False, string_to=None, look=(0, 0), squash=0.0, happy=False):
    rx, ry = 95 * s * (1 + squash), 115 * s * (1 - squash)
    if string_to:
        sx, sy = string_to
        wob = math.sin(t * 3)
        c.move_to(x, y + ry + 18 * s)
        c.curve_to(x + 40 * s * wob, y + ry + 120 * s, sx - 30 * wob, sy - 110, sx, sy)
        c.set_line_width(3.5); c.set_source_rgb(0.4, 0.4, 0.45); c.stroke()
    c.move_to(x, y + ry - 6 * s); c.line_to(x - 15 * s, y + ry + 20 * s); c.curve_to(x - 5 * s, y + ry + 16 * s, x + 5 * s, y + ry + 16 * s, x + 15 * s, y + ry + 20 * s)
    c.close_path(); solid(c, shade(rgb, 0.85), 4 * s)
    c.move_to(x, y - ry); c.curve_to(x + rx * 1.35, y - ry, x + rx * 1.1, y + ry * 0.8, x, y + ry)
    c.curve_to(x - rx * 1.1, y + ry * 0.8, x - rx * 1.35, y - ry, x, y - ry); c.close_path()
    shaded(c, rgb, x, y, ry, 6 * s, shade(rgb, 0.5), light=(-0.4, -0.5))
    c.save(); c.translate(x - 45 * s, y - 55 * s); c.rotate(-0.5); ellipse(c, 0, 0, 15 * s, 34 * s); fill(c, (1, 1, 1), 0.7); c.restore()
    circle(c, x - 22 * s, y - 88 * s, 7 * s); fill(c, (1, 1, 1), 0.7)
    c.save(); c.translate(x + 55 * s, y + 40 * s); c.rotate(-0.4); ellipse(c, 0, 0, 10 * s, 24 * s); fill(c, (1, 1, 1), 0.18); c.restore()
    if face:
        lx, ly = look; bl = blink(t, x * 0.001)
        for i, ex in enumerate((-32, 32)):
            if (wink and i == 1) or happy:
                c.move_to(x + (ex - 15) * s, y - 4 * s); c.curve_to(x + (ex - 5) * s, y - 20 * s, x + (ex + 5) * s, y - 20 * s, x + (ex + 15) * s, y - 4 * s)
                c.set_line_width(7 * s); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*INK); c.stroke(); continue
            ellipse(c, x + ex * s, y - 10 * s, 20 * s, 25 * s * bl + 0.5); fill(c, (1, 1, 1))
            if bl > 0.3:
                circle(c, x + (ex + lx * 6) * s, y + (-6 + ly * 6) * s, 12.5 * s * bl); fill(c, INK)
                circle(c, x + (ex + lx * 6 + 4.5) * s, y + (-11 + ly * 6) * s, 4.5 * s); fill(c, (1, 1, 1))
        c.move_to(x - 22 * s, y + 24 * s); c.curve_to(x - 10 * s, y + 46 * s, x + 10 * s, y + 46 * s, x + 22 * s, y + 24 * s)
        c.close_path(); fill(c, shade(rgb, 0.35))
        ellipse(c, x, y + 38 * s, 9 * s, 5 * s); fill(c, hexc("#FF8A9A"))
        for ex in (-58, 58): ellipse(c, x + ex * s, y + 18 * s, 14 * s, 9 * s); fill(c, (1, 0.75, 0.8), 0.7)

# ---------------- Pip ----------------
SKIN = hexc("#C68A5E"); SHIRT = hexc("#FFD23F"); HAT = hexc("#1FB5A8"); POM = hexc("#FF8A3D")
SHORTS = hexc("#5B6CFF"); SHOE = hexc("#FF5C8A")

def ik(sx, sy, tx, ty, l1, l2, bend):
    dx, dy = tx - sx, ty - sy; d = math.hypot(dx, dy); d = max(1, min(d, l1 + l2 - 1))
    a = math.atan2(dy, dx)
    cosb = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d); b = math.acos(max(-1, min(1, cosb)))
    ea = a + bend * b
    ex, ey = sx + l1 * math.cos(ea), sy + l1 * math.sin(ea)
    ux, uy = (tx - ex), (ty - ey); n = math.hypot(ux, uy) or 1
    return (ex, ey), (ex + ux / n * l2, ey + uy / n * l2)

def limb(c, pts, w, rgb, sleeve=None):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    def path():
        c.move_to(*pts[0]); c.curve_to(*pts[1], *pts[1], *pts[2])
    path(); c.set_line_width(w + 10); c.set_source_rgb(*shade(rgb, 0.5)); c.stroke()
    path(); c.set_line_width(w); c.set_source_rgb(*rgb); c.stroke()
    path(); c.set_line_width(w * 0.35); c.set_source_rgba(*tint(rgb, 0.3), 0.5); c.stroke()
    if sleeve:
        sx, sy = pts[0]; ex, ey = pts[1]
        c.move_to(sx, sy); c.line_to(sx + (ex - sx) * 0.45, sy + (ey - sy) * 0.45)
        c.set_line_width(w + 22); c.set_source_rgb(*shade(sleeve, 0.55)); c.stroke()
        c.move_to(sx, sy); c.line_to(sx + (ex - sx) * 0.45, sy + (ey - sy) * 0.45)
        c.set_line_width(w + 12); c.set_source_rgb(*sleeve); c.stroke()

def mitten(c, x, y, r, rgb, ang=0.0):
    ellipse(c, x + math.cos(ang - 1.2) * r * 0.8, y + math.sin(ang - 1.2) * r * 0.8, r * 0.42, r * 0.32, ang - 1.2)
    solid(c, rgb, 4)
    circle(c, x, y, r); shaded(c, rgb, x, y, r, 4)

def eye(c, x, y, rx, ry, bl, lx, ly, iris, lid_rgb, happy=False, lash=True, sparkle_eye=False):
    if happy:
        c.move_to(x - rx * 0.8, y + 6); c.curve_to(x - rx * 0.4, y - ry * 0.7, x + rx * 0.4, y - ry * 0.7, x + rx * 0.8, y + 6)
        c.set_line_width(11); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*INK); c.stroke(); return
    ellipse(c, x, y, rx, ry)
    g = cairo.LinearGradient(0, y - ry, 0, y + ry); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, *hexc("#E4E8F0"))
    c.set_source(g); c.fill_preserve(); c.set_line_width(5); c.set_source_rgb(*INK); c.stroke()
    c.save(); ellipse(c, x, y, rx, ry); c.clip()
    ix, iy = x + lx * rx * 0.3, y + ly * ry * 0.25 + ry * 0.08
    circle(c, ix, iy, rx * 0.66)
    g = cairo.RadialGradient(ix, iy - rx * 0.3, 2, ix, iy, rx * 0.66); g.add_color_stop_rgb(0, *tint(iris, 0.35)); g.add_color_stop_rgb(1, *shade(iris, 0.6))
    c.set_source(g); c.fill()
    circle(c, ix, iy, rx * 0.36); fill(c, INK)
    if sparkle_eye:
        star(c, ix, iy, rx * 0.5, (1, 1, 1), 0.2); circle(c, ix + rx * 0.3, iy - rx * 0.35, rx * 0.12); fill(c, (1, 1, 1))
    else:
        circle(c, ix + rx * 0.24, iy - rx * 0.3, rx * 0.22); fill(c, (1, 1, 1))
    circle(c, ix - rx * 0.2, iy + rx * 0.26, rx * 0.1); fill(c, (1, 1, 1), 0.9)
    # eyelid (blink)
    if bl < 0.98:
        lid = (1 - bl) * ry * 2.1
        c.rectangle(x - rx - 5, y - ry - 5, rx * 2 + 10, lid); fill(c, lid_rgb)
    c.restore()
    if bl < 0.98:
        yy = y - ry + (1 - bl) * ry * 2.0
        c.move_to(x - rx, yy); c.curve_to(x - rx * 0.4, yy + 6, x + rx * 0.4, yy + 6, x + rx, yy)
        c.set_line_width(5); c.set_source_rgb(*INK); c.stroke()
    elif lash:
        c.move_to(x + rx * 0.75, y - ry * 0.65); c.line_to(x + rx * 1.05, y - ry * 0.85); c.set_line_width(5); c.set_source_rgb(*INK); c.stroke()

def pip(c, x, y, s, t, mouth=0.0, pose="rest", beat=0.0, look=(0, 0), jump=0.0, happy=False, wave_rate=9.0,
        hold_target=None, brows=0.0, shadow_on=True, tilt=0.0, expr="normal", blush=0.0, sway=True, outfit="normal", foam=0.0):
    """x,y = feet on ground. pose: rest|wave|hold|cheer|think|wave2. returns right-hand world pos."""
    if BEAT_OVERRIDE[0] is not None: beat = BEAT_OVERRIDE[0]
    if shadow_on: shadow(c, x, y + 4, 150 * s * (1 - min(0.5, jump / 600)))
    c.save(); c.translate(x, y - jump); c.scale(s, s)
    if sway: c.rotate(0.045 * math.sin(math.pi * beat))
    if expr == "giggle": c.translate(5 * math.sin(t * 30), 0)
    # squash & stretch
    breath = 1 + 0.012 * math.sin(t * 2.4)
    sq = (1 - 0.04 * bounce(beat)) * breath
    if jump > 1: sq = 1.06
    c.scale(1 / math.sqrt(sq), sq)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    bath = outfit == "bath"; towel = outfit == "towel"; TOWEL = hexc("#FFB3C7")
    # legs
    for side in ((-1, 1) if not bath else ()):
        lx = side * 40; kick = 0
        if jump > 1: kick = side * 10
        limb(c, [(lx, -110), (lx + kick, -60), (lx + kick * 2, -28)], 36, SKIN)
        c.save(); c.translate(lx + kick * 2 + side * 10, -14)
        c.move_to(-38, 10); c.curve_to(-40, -28, 34, -30, 40, 6); c.curve_to(30, 16, -30, 16, -38, 10); c.close_path()
        shaded(c, SHOE, 0, -6, 40, 5); rrect(c, -36, 2, 74, 10, 5); fill(c, (1, 1, 1), 0.85)
        c.restore()
    # shorts + torso (by outfit)
    if towel:
        c.move_to(-100, -30); c.curve_to(-120, -200, -96, -268, 0, -272); c.curve_to(96, -268, 120, -200, 100, -30)
        c.curve_to(50, -12, -50, -12, -100, -30); c.close_path(); shaded(c, TOWEL, 0, -150, 150, 5)
        for yy in (-90, -60):
            c.move_to(-104, yy); c.curve_to(-40, yy + 10, 40, yy + 10, 104, yy); c.set_line_width(10); c.set_source_rgba(1, 1, 1, 0.7); c.stroke()
        c.move_to(0, -265); c.curve_to(-20, -200, 25, -120, -10, -40); c.set_line_width(5); c.set_source_rgb(*shade(TOWEL, 0.75)); c.stroke()
    elif bath:
        c.move_to(-86, -100); c.curve_to(-104, -210, -84, -262, 0, -266); c.curve_to(84, -262, 104, -210, 86, -100); c.close_path()
        shaded(c, SKIN, 0, -200, 110, 5)
        ellipse(c, 0, -150, 7, 9); fill(c, shade(SKIN, 0.7))
    else:
        # shorts
        c.move_to(-82, -150); c.line_to(82, -150); c.curve_to(92, -120, 86, -95, 70, -88); c.line_to(8, -88); c.line_to(0, -105)
        c.line_to(-8, -88); c.line_to(-70, -88); c.curve_to(-86, -95, -92, -120, -82, -150); c.close_path(); shaded(c, SHORTS, 0, -120, 90, 5)
        # torso
        c.move_to(-86, -138); c.curve_to(-104, -210, -84, -262, 0, -266); c.curve_to(84, -262, 104, -210, 86, -138)
        c.curve_to(40, -128, -40, -128, -86, -138); c.close_path(); shaded(c, SHIRT, 0, -200, 110, 5)
        c.move_to(-34, -258); c.curve_to(-18, -236, 18, -236, 34, -258); c.set_line_width(7); c.set_source_rgb(*shade(SHIRT, 0.6)); c.stroke()
        c.save(); c.translate(0, -190); c.rotate(0.15 * math.sin(t * 2))
        for k in range(10):
            r = 28 if k % 2 == 0 else 12; a = -math.pi / 2 + k * math.pi / 5
            (c.move_to if k == 0 else c.line_to)(r * math.cos(a), r * math.sin(a))
        c.close_path(); solid(c, POM, 3); c.restore()
    # arm targets (body coords)
    def target(side):
        if pose in ("wave", "wave2") and (side == -1 or pose == "wave2"):
            w = math.sin(t * wave_rate + (0 if side == -1 else 1.5))
            return side * (232 + 22 * w), -385 + 14 * math.cos(t * wave_rate)
        if pose == "cheer":
            return side * (225 + 12 * math.sin(t * 9 + side)), -430 + 15 * math.sin(t * 12 + side)
        if pose == "dance":
            up = math.sin(math.pi * beat + (0 if side < 0 else math.pi)) > 0
            return side * (205 + 15 * math.sin(t * 4)), (-420 if up else -170)
        if pose == "scrub_hair":
            return side * (165 + 14 * math.sin(t * 14 + side)), -575 + 16 * math.cos(t * 14 + side)
        if pose == "wash_face":
            return side * (120 + 10 * math.sin(t * 10)), -355 + 25 * math.sin(t * 10 + side)
        if pose == "rub_tummy":
            return side * 58 + 26 * math.cos(t * 9 + (0 if side < 0 else math.pi)), -185 + 24 * math.sin(t * 9 + (0 if side < 0 else math.pi))
        if pose in ("brush", "brush_low") and side == 1:   # toothbrush at the mouth, scrubbing
            return 150 + 14 * math.sin(t * 15), (-300 if pose == "brush" else -268) + 10 * math.cos(t * 15)
        if pose == "shrug":
            return side * 215, -215
        if pose == "point" and side == 1:
            return 245, -330 + 15 * math.sin(t * 6)
        if pose == "hold" and side == 1:
            return 215, -370
        if pose == "think" and side == 1:
            return 40, -262 + 8 * abs(math.sin(t * 5))
        if pose == "ear" and side == 1:
            return 215, -420
        sw = 8 * math.sin(t * 2.4 + side)
        return side * (125 + sw), -122
    # head
    hy0 = -400
    c.save(); c.translate(0, hy0); c.rotate(0.05 * math.sin(math.pi * beat) + tilt + (0.06 * math.sin(t * 22) if expr == "giggle" else 0)); c.scale(1.07, 1.07)
    for ex in (-150, 150):
        ellipse(c, ex, 14, 27, 35); shaded(c, SKIN, ex, 14, 35, 5)
        ellipse(c, ex, 16, 13, 19); fill(c, shade(SKIN, 0.8))
    ellipse(c, 0, 0, 156, 146); shaded(c, SKIN, 0, 0, 160, 5, light=(-0.3, -0.5))
    # hat (or hair / hood)
    if towel:
        c.move_to(-175, 40); c.curve_to(-200, -240, 200, -240, 175, 40); c.curve_to(150, -40, 120, -95, 0, -100); c.curve_to(-120, -95, -150, -40, -175, 40)
        c.close_path(); shaded(c, TOWEL, 0, -120, 200, 5)
        for ex in (-110, 110):
            circle(c, ex, -175, 34); shaded(c, TOWEL, ex, -175, 34, 4); circle(c, ex, -175, 17); fill(c, shade(TOWEL, 0.85))
    elif bath:
        HAIR = hexc("#3B2416")
        blob(c, [(-120, -70, 42), (-75, -112, 46), (-20, -130, 48), (40, -126, 46), (95, -105, 44), (130, -65, 38), (-140, -25, 28), (145, -25, 26)],
             HAIR, 0, -100, 150, 4)
        for hx_, hy_ in [(-80, -120), (0, -140), (70, -120)]: circle(c, hx_, hy_, 9); fill(c, (1, 1, 1), 0.18)
        if foam > 0.02:
            fh = 40 + 150 * foam
            c.save(); c.translate(0, -110)
            pts = [(-120, 20, 46), (-70, -10, 56), (0, -20, 60), (70, -10, 56), (120, 20, 46)]
            pts += [(-50, -fh * 0.55, 54), (35, -fh * 0.6, 56), (-5, -fh * 0.95, 50 * foam + 18)]
            pts += [(-30, -fh * 0.3, 52), (30, -fh * 0.3, 52)]
            blob(c, pts, hexc("#FDFEFF"), 0, -fh * 0.5, 400, 3)
            for k in range(6):
                circle(c, -80 + k * 32, -fh * 0.55 + 22 * math.sin(k * 1.7 + t * 2), 10); fill(c, hexc("#CDEBFF"), 0.8)
            c.restore()
    else:
        c.move_to(-152, -38); c.curve_to(-158, -215, 158, -215, 152, -38); c.close_path(); shaded(c, HAT, 0, -110, 170, 5)
        for k in range(-3, 4):
            c.move_to(k * 38, -165 + abs(k) * 12); c.curve_to(k * 41, -120, k * 42, -80, k * 42, -50)
        c.set_line_width(4); c.set_source_rgba(*shade(HAT, 0.7), 0.6); c.stroke()
        rrect(c, -162, -64, 324, 46, 23); shaded(c, shade(HAT, 0.85), 0, -50, 170, 5)
        for k in range(-3, 4): c.move_to(k * 42, -60); c.line_to(k * 42, -22)
        c.set_line_width(4); c.set_source_rgb(*shade(HAT, 0.6)); c.stroke()
        pb = 8 * math.sin(t * 7 + 1) + 14 * bounce(beat + 0.25) + (10 if jump > 1 else 0)
        pomx, pomy = 3 * math.sin(t * 5), -188 - pb * 0.6
        blob(c, [(pomx + 22 * math.cos(k * TAU / 9), pomy + 22 * math.sin(k * TAU / 9), 17) for k in range(9)] + [(pomx, pomy, 30)], POM, pomx, pomy, 40, 4)
    # face
    lx, ly = look; bl = blink(t, 0.7)
    if expr == "surprise": bl = 1.0; brows = 2.2
    ehappy = happy or expr == "giggle"
    for ex in (-58, 58):
        eye(c, ex, 26, 41 * (1.08 if expr == "surprise" else 1), 50 * (1.1 if expr == "surprise" else 1), bl, lx, ly,
            hexc("#6B3F22"), SKIN, happy=ehappy, sparkle_eye=(expr == "sparkle"))
    lift = brows * 10
    for ex in (-56, 56):
        c.move_to(ex - 26, -36 - lift); c.curve_to(ex - 9, -48 - lift - (6 if brows > 0 else 0), ex + 9, -48 - lift, ex + 26, -38 - lift)
        c.set_line_width(9); c.set_source_rgb(*hexc("#5A3A22")); c.stroke()
    ba = 0.55 + 0.4 * blush
    for ex in (-100, 100):
        g = cairo.RadialGradient(ex, 80, 2, ex, 80, 38 + 10 * blush); g.add_color_stop_rgba(0, 1, 0.42, 0.5, ba); g.add_color_stop_rgba(1, 1, 0.45, 0.5, 0)
        c.set_source(g); circle(c, ex, 80, 38 + 10 * blush); c.fill()
        if blush > 0.3:
            for k in range(3):
                c.move_to(ex - 16 + k * 14, 72); c.line_to(ex - 22 + k * 14, 88)
            c.set_line_width(4); c.set_source_rgba(0.85, 0.2, 0.35, blush * 0.8); c.stroke()
    ellipse(c, 0, 66, 11, 8); fill(c, shade(SKIN, 0.75)); circle(c, -4, 63, 3.5); fill(c, (1, 1, 1), 0.5)
    m = min(1.0, mouth * 1.25)
    if expr == "surprise" and m < 0.3:
        ellipse(c, 0, 108, 22, 28); solid(c, hexc("#6E1A28"), 5, INK)
        ellipse(c, 0, 122, 12, 8); fill(c, hexc("#FF7286"))
        m = -1
    if expr == "giggle": happy = True; m = max(m, 0.45 + 0.25 * abs(math.sin(t * 18)))
    if m == -1: pass
    elif m > 0.08 or happy:
        if happy and m < 0.3: m = 0.55
        mw, mh = 36 + 8 * m, 8 + 44 * m
        def mpath():
            c.move_to(-mw, 92); c.curve_to(-mw * 0.9, 92 + mh * 1.25, mw * 0.9, 92 + mh * 1.25, mw, 92)
            c.curve_to(mw * 0.5, 87, -mw * 0.5, 87, -mw, 92); c.close_path()
        mpath(); solid(c, hexc("#6E1A28"), 5, INK)
        c.save(); mpath(); c.clip()
        ellipse(c, 0, 92 + mh * 1.0, mw * 0.62, mh * 0.45); fill(c, hexc("#FF7286"))
        rrect(c, -mw * 0.7, 84, mw * 1.4, 13, 6); fill(c, (1, 1, 1))
        c.restore()
    else:
        c.move_to(-36, 84); c.curve_to(-18, 108, 18, 108, 36, 84); c.set_line_width(8); c.set_source_rgb(*INK); c.stroke()
        for ex in (-38, 38): circle(c, ex, 82, 4); fill(c, INK)
    if ACCESSORY["pip"] == "shades" and expr != "giggle": sunglasses(c, 0, 24, 100, 76)
    if ACCESSORY["pip"] == "flower":
        c.save(); c.translate(110, -60); c.rotate(0.3)
        for j in range(6): ellipse(c, 18 * math.cos(j * TAU / 6), 18 * math.sin(j * TAU / 6), 15, 10, j * TAU / 6)
        solid(c, hexc("#FF6FB5"), 3); circle(c, 0, 0, 10); fill(c, hexc("#FFD23F")); c.restore()
    c.restore()
    hand_world = None
    for side in (-1, 1):
        sx, sy = side * 78, -238
        tx, ty = target(side)
        bend = side if ty < sy - 60 else side * 0.6
        if pose == "rub_tummy": bend = -side * 0.9
        (ex, ey), (hx, hy) = ik(sx, sy, tx, ty, 92, 92, bend)
        limb(c, [(sx, sy), (ex, ey), (hx, hy)], 32, SKIN, sleeve=(None if bath else (TOWEL if towel else SHIRT)))
        mitten(c, hx, hy, 25, SKIN, math.atan2(hy - ey, hx - ex) + (0.4 if side > 0 else -0.4))
        if side == 1: hand_world = (hx, hy)
    c.restore()
    if hand_world:
        k = 1 / math.sqrt(sq)
        return (x + hand_world[0] * s * k, y - jump + hand_world[1] * s * sq)

# ---------------- Bo the puppy ----------------
FUR = hexc("#FFF1DC"); EAR = hexc("#B0703A"); PATCH = hexc("#D79A5B")

def bo(c, x, y, s, t, beat=0.0, bark=0.0, jump=0.0, look=(0, 0), tilt=0.0, happy=False, paw_wave=False, lick=False):
    if BEAT_OVERRIDE[0] is not None: beat = BEAT_OVERRIDE[0]
    shadow(c, x, y + 4, 110 * s * (1 - min(0.5, jump / 500)))
    c.save(); c.translate(x, y - jump); c.scale(s, s)
    sq = 1 - 0.05 * bounce(beat)
    c.scale(1 / math.sqrt(sq), sq)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    # tail wag
    wag = math.sin(t * 14) * 0.6
    c.save(); c.translate(55, -55); c.rotate(-0.9 + wag)
    c.move_to(0, 0); c.curve_to(20, -20, 30, -50, 25, -75); c.set_line_width(26); c.set_source_rgb(*shade(FUR, 0.6)); c.stroke()
    c.move_to(0, 0); c.curve_to(20, -20, 30, -50, 25, -75); c.set_line_width(17); c.set_source_rgb(*FUR); c.stroke(); c.restore()
    # body
    ellipse(c, 0, -70, 78, 72); shaded(c, FUR, 0, -70, 85, 5)
    ellipse(c, 30, -95, 28, 22, 0.4); fill(c, PATCH, 0.9)
    # paws
    for px in (-30, 30):
        if paw_wave and px > 0:
            pa = math.sin(t * 10) * 0.4
            ellipse(c, 70 + 10 * pa, -150 - 15 * pa, 22, 18); shaded(c, FUR, 70, -150, 24, 4)
        else:
            ellipse(c, px, -12, 26, 18); shaded(c, FUR, px, -12, 26, 4)
    # collar
    c.move_to(-50, -125); c.curve_to(-20, -108, 20, -108, 50, -125); c.set_line_width(16); c.set_source_rgb(*hexc("#FF4D5E")); c.stroke()
    circle(c, 0, -104, 12); shaded(c, hexc("#FFC531"), 0, -104, 12, 3)
    # head
    c.save(); c.translate(0, -185); c.rotate(tilt + 0.06 * math.sin(math.pi * beat))
    flap = 0.15 * math.sin(t * 6) + 0.25 * bounce(beat) + (0.3 if jump > 1 else 0)
    for side in (-1, 1):
        c.save(); c.translate(side * 62, -40); c.rotate(side * (0.25 + flap))
        ellipse(c, side * 10, 45, 30, 58); shaded(c, EAR, side * 10, 45, 55, 4); c.restore()
    ellipse(c, 0, 0, 82, 76); shaded(c, FUR, 0, 0, 88, 5)
    ellipse(c, 34, -16, 30, 28, 0.3); fill(c, PATCH, 0.85)
    ellipse(c, 0, 36, 44, 30); shaded(c, tint(FUR, 0.5), 0, 36, 44, 4)
    lx, ly = look; bl = blink(t, 2.1, 2.9)
    for ex in (-30, 30):
        eye(c, ex, -8, 19, 22, bl, lx, ly, hexc("#3B2314"), FUR if ex < 0 else PATCH, happy=happy, lash=False)
    ellipse(c, 0, 22, 14, 10); fill(c, INK); circle(c, -4, 19, 3.5); fill(c, (1, 1, 1), 0.7)
    if bark > 0.1 or happy or lick:
        mh = 10 + 18 * max(bark, 0.5 if happy else 0)
        c.move_to(-18, 40); c.curve_to(-16, 40 + mh * 1.3, 16, 40 + mh * 1.3, 18, 40); c.close_path(); solid(c, hexc("#6E1A28"), 4, INK)
        tl = 14 + (26 + 10 * math.sin(t * 20) if lick else 0)
        ellipse(c, 4 - (18 if lick else 0), 40 + mh * 0.95 + 6 * happy + (10 if lick else 0), 10 + (4 if lick else 0), tl, -0.6 if lick else 0); solid(c, hexc("#FF7A8E"), 3)
    else:
        c.move_to(-16, 40); c.curve_to(-8, 50, 0, 46, 0, 36); c.curve_to(0, 46, 8, 50, 16, 40); c.set_line_width(5); c.set_source_rgb(*INK); c.stroke()
    if ACCESSORY["bo"] == "shades": sunglasses(c, 0, -8, 52, 40, hexc("#1FB5A8"))
    if ACCESSORY["bo"] == "flower": flower_crown(c, 0, -70, 70, t)
    c.restore(); c.restore()

# ---------------- birds & effects ----------------
def bird(c, x, y, s, t, rgb):
    c.save(); c.translate(x, y); c.scale(s, s)
    flap = math.sin(t * 14) * 0.8
    c.save(); c.rotate(-0.3 + flap); ellipse(c, -8, -24, 32, 14); shaded(c, shade(rgb, 0.9), -8, -24, 30, 4); c.restore()
    ellipse(c, 0, 0, 46, 38); shaded(c, rgb, 0, 0, 46, 5)
    ellipse(c, 8, 12, 26, 18); fill(c, tint(rgb, 0.5), 0.8)
    c.move_to(40, -6); c.line_to(66, 2); c.line_to(40, 10); c.close_path(); solid(c, hexc("#FFA62B"), 3)
    circle(c, 22, -10, 8); fill(c, INK); circle(c, 25, -13, 3); fill(c, (1, 1, 1))
    c.restore()

def confetti(c, t0, t, x, y, n=60, seed=1, side=0):
    if t < t0 or t > t0 + 2.4: return
    r = np.random.default_rng(seed); dt = t - t0
    cols = [hexc(h) for h in ("#FF3B3B", "#FFD23F", "#2F80FF", "#2DD46B", "#FF6FB5", "#B98CFF")]
    for i in range(n):
        a = -math.pi / 2 + side * r.uniform(0.05, 0.6) if side else r.uniform(-math.pi, 0); v = r.uniform(900, 1500)
        px = x + math.cos(a) * v * dt + 30 * math.sin(dt * 6 + i); py = y + math.sin(a) * v * dt + 900 * dt * dt
        c.save(); c.translate(px, py); c.rotate(dt * r.uniform(-9, 9)); c.scale(1, abs(math.cos(dt * 8 + i)) + 0.2)
        if i % 3 == 0: circle(c, 0, 0, 8)
        else: rrect(c, -10, -5, 20, 10, 3)
        fill(c, cols[i % len(cols)], max(0, 1 - dt / 2.4)); c.restore()

def star(c, x, y, r, rgb, rot=0.0, a=1.0):
    c.save(); c.translate(x, y); c.rotate(rot)
    for k in range(10):
        rr = r if k % 2 == 0 else r * 0.45; aa = -math.pi / 2 + k * math.pi / 5
        (c.move_to if k == 0 else c.line_to)(rr * math.cos(aa), rr * math.sin(aa))
    c.close_path(); c.set_source_rgba(*rgb, a); c.fill_preserve(); c.set_line_width(3); c.set_source_rgba(*shade(rgb, 0.6), a); c.stroke(); c.restore()

def stars_pop(c, t, t0, x, y, rgb, dur=0.9):
    if not (t0 <= t <= t0 + dur): return
    d = (t - t0) / dur
    for k in range(10):
        a = k * TAU / 10; r = 60 + 260 * ease(d)
        star(c, x + r * math.cos(a), y + r * math.sin(a), 28 * (1 - d), rgb, d * 3)

def sparkle(c, x, y, r, rgb=(1, 1, 1), a=0.9):
    c.move_to(x, y - r); c.curve_to(x, y, x, y, x + r, y); c.curve_to(x, y, x, y, x, y + r); c.curve_to(x, y, x, y, x - r, y)
    c.curve_to(x, y, x, y, x, y - r); fill(c, rgb, a)

def hearts(c, t, t0, x, y, n=5):
    if t < t0: return
    for i in range(n):
        dt = (t - t0 - i * 0.25) % 2.0
        hx = x + 80 * math.sin(i * 2.1) + 20 * math.sin(dt * 4 + i); hy = y - dt * 160
        a = max(0, 1 - dt / 2.0); s = 18 + 6 * i % 3
        c.save(); c.translate(hx, hy); c.scale(s / 20, s / 20)
        c.move_to(0, 12); c.curve_to(-26, -6, -12, -26, 0, -12); c.curve_to(12, -26, 26, -6, 0, 12); c.close_path()
        fill(c, hexc("#FF5C8A"), a); c.restore()

def cam(c, cx, cy, z):
    c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx, -cy)

def iris_in(c, p, cx=W / 2, cy=H / 2):
    """circle reveal from black (0..1)"""
    if p >= 1: return
    r = 30 + ease(p) * 1400
    c.rectangle(0, 0, W, H); c.new_sub_path(); c.arc_negative(cx, cy, r, TAU, 0)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.set_source_rgb(*hexc("#2A1E3A")); c.fill(); c.set_fill_rule(cairo.FILL_RULE_WINDING)

# ================= worlds & accessories (series v2) =================
ACCESSORY = {"pip": None, "bo": None}   # "shades" | "flower"

def sunglasses(c, cx, cy, w, h, frame=hexc("#FF4D8D")):
    for side in (-1, 1):
        x = cx + side * w * 0.55
        rrect(c, x - w * 0.5, cy - h * 0.5, w, h, h * 0.45)
        g = cairo.LinearGradient(0, cy - h / 2, 0, cy + h / 2); g.add_color_stop_rgb(0, *hexc("#3A3A5A")); g.add_color_stop_rgb(1, *hexc("#141422"))
        c.set_source(g); c.fill_preserve(); c.set_line_width(h * 0.16); c.set_source_rgb(*frame); c.stroke()
        c.move_to(x - w * 0.3, cy - h * 0.15); c.line_to(x - w * 0.05, cy - h * 0.35); c.set_line_width(h * 0.12); c.set_source_rgba(1, 1, 1, 0.7); c.stroke()
    c.move_to(cx - w * 0.06, cy - h * 0.15); c.curve_to(cx - w * 0.02, cy - h * 0.3, cx + w * 0.02, cy - h * 0.3, cx + w * 0.06, cy - h * 0.15)
    c.set_line_width(h * 0.16); c.set_source_rgb(*frame); c.stroke()

def flower_crown(c, cx, cy, r, t):
    cols = [hexc("#FF6FB5"), hexc("#FFD23F"), hexc("#FFFFFF"), hexc("#B98CFF"), hexc("#FF8A3D")]
    for k in range(5):
        a = math.pi * (1.15 + 0.7 * k / 4)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a) * 0.5
        c.save(); c.translate(x, y); c.rotate(t * 0.6 + k)
        for j in range(5): ellipse(c, 11 * math.cos(j * TAU / 5), 11 * math.sin(j * TAU / 5), 10, 7, j * TAU / 5)
        solid(c, cols[k], 2.5); c.restore(); circle(c, x, y, 6); fill(c, hexc("#FF9F1C"))

def palm(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-14, 0); c.curve_to(-10, -120, 20, -240, 50, -330); c.line_to(70, -322); c.curve_to(40, -230, 14, -120, 16, 0); c.close_path()
    solid(c, hexc("#B07A45"), 4)
    for k in range(6): c.move_to(-8 + k * 3, -k * 55); c.line_to(14 + k * 6, -k * 55 - 6)
    c.set_line_width(3); c.set_source_rgb(*hexc("#8A5A30")); c.stroke()
    c.translate(60, -330)
    for k in range(6):
        a = -math.pi / 2 + (k - 2.5) * 0.55 + 0.05 * math.sin(t * 2 + k)
        c.save(); c.rotate(a + math.pi / 2)
        c.move_to(0, 0); c.curve_to(40, -30, 120, -20, 170, 40); c.curve_to(110, 10, 50, 10, 0, 0); c.close_path()
        solid(c, hexc("#2DBE5A"), 4); c.restore()
    for dx in (-12, 10): circle(c, dx, 14, 14); solid(c, hexc("#8A5A30"), 3)
    c.restore()

def crab(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    for side in (-1, 1):
        for k in range(3):
            c.move_to(side * 30, 5 + k * 8); c.line_to(side * (55 + 6 * math.sin(t * 12 + k)), 20 + k * 10)
        c.set_line_width(6); c.set_source_rgb(*hexc("#E8453C")); c.stroke()
        c.save(); c.translate(side * 52, -28); c.rotate(side * 0.3 * math.sin(t * 6))
        c.move_to(0, 0); c.arc(0, 0, 18, -2.4 if side < 0 else -0.6, 0.8 if side < 0 else 3.8); c.close_path(); solid(c, hexc("#FF5A4F"), 4)
        c.restore()
    ellipse(c, 0, 0, 44, 30); shaded(c, hexc("#FF5A4F"), 0, 0, 44, 4)
    for ex in (-14, 14):
        c.move_to(ex, -22); c.line_to(ex, -40); c.set_line_width(5); c.set_source_rgb(*hexc("#E8453C")); c.stroke()
        circle(c, ex, -44, 10); fill(c, (1, 1, 1)); circle(c, ex + 2, -44, 5); fill(c, INK)
    c.arc(0, 4, 14, 0.3, math.pi - 0.3); c.set_line_width(4); c.set_source_rgb(*INK); c.stroke()
    c.restore()

def beach(c, t, px=0.0, py=0.0, house_on=True, seed=1):
    # sea
    c.save(); c.translate(-px * 0.2, py * 0.25)
    g = cairo.LinearGradient(0, 640, 0, 900); g.add_color_stop_rgb(0, *hexc("#1FA2E8")); g.add_color_stop_rgb(1, *hexc("#5FD3F5"))
    c.rectangle(-300, 660, 2600, 800); c.set_source(g); c.fill()
    for k in range(5):
        y0 = 690 + k * 38
        c.move_to(-300, y0)
        for xx in range(-300, 2400, 60): c.line_to(xx, y0 + 6 * math.sin(xx / 70 + t * 2 + k))
        c.set_line_width(5); c.set_source_rgba(1, 1, 1, 0.45); c.stroke()
    # sailboat
    bx = (300 + t * 25) % 2400 - 200
    c.move_to(bx - 50, 680); c.line_to(bx + 50, 680); c.line_to(bx + 35, 700); c.line_to(bx - 35, 700); c.close_path(); solid(c, hexc("#FF6B6B"), 3)
    c.move_to(bx, 676); c.line_to(bx, 590); c.line_to(bx + 45, 670); c.close_path(); solid(c, (1, 1, 1), 3)
    c.restore()
    # sand
    c.save(); c.translate(-px * 0.6, py * 0.7)
    c.move_to(-300, 830); c.curve_to(400, 790, 1200, 850, 2400, 800); c.line_to(2400, 1600); c.line_to(-300, 1600); c.close_path()
    g = cairo.LinearGradient(0, 790, 0, 1100); g.add_color_stop_rgb(0, *hexc("#FFE6A8")); g.add_color_stop_rgb(1, *hexc("#F5C97A")); c.set_source(g); c.fill()
    # foam edge
    c.move_to(-300, 832)
    for xx in range(-300, 2400, 40): c.line_to(xx, 826 + 8 * math.sin(xx / 50 + t * 3))
    c.set_line_width(10); c.set_source_rgba(1, 1, 1, 0.8); c.stroke()
    palm(c, 1640, 900, 1.15, t)
    if house_on:  # sandcastle
        c.save(); c.translate(330, 930)
        rrect(c, -90, -80, 180, 80, 8); solid(c, hexc("#F2C66D"), 4)
        for tx in (-80, 50): rrect(c, tx, -150, 40, 80, 6); solid(c, hexc("#F2C66D"), 4)
        c.move_to(60, -150); c.line_to(60, -200); c.set_line_width(4); c.set_source_rgb(*INK); c.stroke()
        c.move_to(60, -200); c.line_to(100, -188 + 6 * math.sin(t * 5)); c.line_to(60, -176); c.close_path(); solid(c, hexc("#FF5C8A"), 3)
        rrect(c, -18, -45, 36, 45, 18); fill(c, hexc("#C99A48")); c.restore()
    for i, (sx, sy) in enumerate([(160, 1010), (900, 1050), (1330, 990), (1850, 1040)]):  # shells & starfish
        if i % 2: star(c, sx, sy, 26, hexc("#FF8A5B"), 0.3)
        else: ellipse(c, sx, sy, 22, 16); solid(c, hexc("#FFD1DC"), 3)
    crab(c, 1150 + 160 * math.sin(t * 0.8), 1000, 0.9, t)
    c.restore()

def mushroom(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -22, -70, 44, 70, 18); solid(c, hexc("#FFF4E0"), 4)
    c.move_to(-75, -60); c.curve_to(-75, -150, 75, -150, 75, -60); c.close_path(); shaded(c, hexc("#FF4D4D"), 0, -100, 80, 4)
    for dx, dy, r in [(-35, -95, 12), (10, -118, 10), (40, -85, 11), (-5, -78, 8)]: circle(c, dx, dy, r)
    fill(c, (1, 1, 1)); c.restore()

def sunflower(c, x, y, s, t, i=0):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(0.05 * math.sin(t * 1.5 + i))
    c.move_to(0, 0); c.curve_to(10, -100, -10, -200, 0, -300); c.set_line_width(12); c.set_source_rgb(*hexc("#3DA54A")); c.stroke()
    ellipse(c, 30, -140, 40, 16, -0.5); fill(c, hexc("#4CC35A"))
    c.save(); c.translate(0, -310); c.rotate(t * 0.3 + i)
    for k in range(14): ellipse(c, 52 * math.cos(k * TAU / 14), 52 * math.sin(k * TAU / 14), 30, 13, k * TAU / 14)
    solid(c, hexc("#FFD23F"), 3); c.restore()
    circle(c, 0, -310, 38); shaded(c, hexc("#8A5A30"), 0, -310, 38, 3)
    for ex in (-12, 12): circle(c, ex, -318, 5); fill(c, INK)
    c.arc(0, -305, 14, 0.3, math.pi - 0.3); c.set_line_width(4); c.set_source_rgb(*INK); c.stroke()
    c.restore()

def ladybug(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    circle(c, 22, 0, 13); fill(c, INK)
    ellipse(c, 0, 0, 26, 22); solid(c, hexc("#FF3B3B"), 3)
    c.move_to(0, -22); c.line_to(0, 22); c.set_line_width(3); c.set_source_rgb(*INK); c.stroke()
    for dx, dy in [(-12, -8), (10, -10), (-8, 10), (12, 8)]: circle(c, dx, dy, 5)
    fill(c, INK); c.restore()

def garden(c, t, px=0.0, py=0.0, house_on=True, seed=1):
    c.save(); c.translate(-px * 0.2, py * 0.25)
    for i, x in enumerate(range(-100, 2200, 260)):  # far tree line
        blob(c, [(x, 690, 110), (x + 90, 650, 120), (x + 170, 700, 100)], hexc("#5DBE6A") if i % 2 else hexc("#6FCB72"), x + 80, 680, 160, 3)
    c.restore()
    c.save(); c.translate(-px * 0.45, py * 0.5)
    c.rectangle(-300, 760, 2700, 600); g = cairo.LinearGradient(0, 760, 0, 1000); g.add_color_stop_rgb(0, *hexc("#8EDC6E")); g.add_color_stop_rgb(1, *hexc("#62C95B")); c.set_source(g); c.fill()
    for x in range(-200, 2300, 70):  # picket fence
        c.move_to(x, 830); c.line_to(x, 750); c.line_to(x + 15, 735); c.line_to(x + 30, 750); c.line_to(x + 30, 830); c.close_path(); solid(c, (1, 1, 1), 3, hexc("#C9B8A8"))
    rrect(c, -200, 770, 2500, 14, 6); solid(c, (1, 1, 1), 3, hexc("#C9B8A8"))
    sunflower(c, 1500, 900, 1.0, t, 1); sunflower(c, 1700, 920, 0.8, t, 2); sunflower(c, 200, 900, 0.9, t, 3)
    c.restore()
    c.save(); c.translate(-px * 0.8, py * 0.9)
    c.move_to(-300, 900); c.curve_to(400, 870, 1200, 930, 2400, 885); c.line_to(2400, 1600); c.line_to(-300, 1600); c.close_path()
    g = cairo.LinearGradient(0, 870, 0, 1100); g.add_color_stop_rgb(0, *hexc("#55C85A")); g.add_color_stop_rgb(1, *hexc("#3DA84A")); c.set_source(g); c.fill()
    grass_tufts(c, 900, t, seed + 3)
    mushroom(c, 330, 1000, 0.9); mushroom(c, 1600, 1030, 0.7); mushroom(c, 420, 1040, 0.5)
    for i, (fx, fy) in enumerate([(130, 990), (1180, 1010), (1440, 1050), (1760, 990), (980, 1070), (-120, 1000)]):
        flower(c, fx, fy, t, i + seed, 1.2)
    ladybug(c, (700 + t * 40) % 2000, 1060, 1.0, t)
    c.restore()
