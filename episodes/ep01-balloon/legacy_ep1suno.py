"""Episode 1 animation re-timed to the Suno song (suno/song.mp3)."""
import cairocffi as cairo, numpy as np, subprocess, sys, os, math
import pipkit
import ep1v2 as E

E.MOUTH = np.load("/home/claude/ep/suno/mouth_suno.npy")
FPS = 30; W, H = 1920, 1080
TOTAL = 79.2
MB0, MBEAT = 0.63, 0.6037          # real music beat grid (for bouncing)
LINE = MBEAT * 4                   # one sung line = 4 beats
SB = LINE / 8                      # story-beat for verse shots (old 8-beat moments squeezed into one line)

# hooray times heard in each verse (from the word timings)
HOORAY = {"Red": 12.48, "Blue": 31.76, "Green": 60.52}
VERSE_START = {"Red": 5.95, "Blue": 25.2, "Green": 53.9}

from pipkit import *
WORLD = {"Red": pipkit.meadow, "Blue": pipkit.beach, "Green": pipkit.garden}

def cold_open(surf, c, lt, t, f, lb, d):
    """action in the first second: bush wiggles, balloon bursts out, Pip pops up (matches the thumbnail)"""
    sky(c); sun(c, t, 1720, 150); clouds(c, t); pipkit.meadow(c, t)
    c.save(); cam(c, 960, 760 - lt * 20, 1.45 + lt * 0.05)
    wig = 0.06 * math.sin(t * 40) * (1 if lt < 0.35 else 0)
    if lt > 0.3:
        k = back((lt - 0.3) / 0.45)
        balloon(c, E.P(1120, 990), 1000 - 430 * min(1.2, k), 0.95, hexc("#FF4545"), t, look=(-0.4, 0.3), squash=0.12 * math.sin(lt * 18) * max(0, 1 - lt), happy=lt > 1.6)
    if lt > 0.65:
        k = back((lt - 0.65) / 0.45)
        ex = "surprise" if lt < 1.15 else "sparkle"
        pip(c, 820, 1090 + (1 - min(1, k)) * 420, 1.0, t, mouth=E.mo(f), pose="cheer" if lt < 1.15 else "wave", brows=0.8, expr=ex)
    if lt > 1.0:
        k = back((lt - 1.0) / 0.5)
        bo(c, E.P(1160, 1060), 1095 + (1 - min(1, k)) * 300, 0.85, t, look=(-0.6, -0.2), happy=True)
    c.save(); c.translate(960, 1180); c.rotate(wig); c.translate(-960, -1180)
    E.bush(c, 820, 1210, 1.5); E.bush(c, 1180, 1220, 1.1); c.restore()
    c.restore()
    stars_pop(c, t, 0.32, E.P(1060, 960), 560, hexc("#FFD23F"), 0.7)
    if lt > 1.5:
        k = back((lt - 1.5) / 0.5)
        c.save(); c.translate(E.P(250, 905), E.P(110, 95)); c.scale(0.55 * k, 0.55 * k); c.rotate(-0.06)
        rrect(c, -330, -110, 660, 220, 60); solid(c, (1, 1, 1), 8, hexc("#FF5C8A"))
        text(c, "Pip's", -10, -40, 80, hexc("#FF5C8A")); text(c, "Balloon Song", 0, 45, 85, hexc("#3388FF")); c.restore()
    vignette(c)

def dance_wide(surf, c, lt, t, f, lb, d):
    sky(c); sun(c, t, 1720, 150); clouds(c, t); pipkit.garden(c, t, px=lt * 15)
    beat = (t - MB0) / MBEAT
    c.save(); cam(c, 960, 600, 1.05 + 0.02 * math.sin(lt))
    for i, (col, bx) in enumerate([("Red", 560), ("Blue", 960), ("Green", 1360)]):
        hop = 40 * abs(math.sin(math.pi * (beat + i * 0.33)))
        balloon(c, bx + 40 * math.sin(math.pi * beat / 2 + i), 420 - hop, 0.8, E.COL[col], t + i, happy=True, squash=0.06 * math.sin(math.pi * beat * 2))
    j = 70 * abs(math.sin(math.pi * beat))
    pip(c, 820, 1010, 0.9, t, mouth=E.mo(f), pose="dance", jump=j, expr="sparkle" if int(beat) % 4 == 0 else "normal")
    bo(c, 1130, 1020, 0.75, t, jump=j * 0.8, happy=True, paw_wave=True)
    c.restore()
    if lt < 3.2: bouncy_word(c, "Dance with Pip!", 960, 115, 110, hexc("#FF5C8A"), t, d["t0"] + 0.1)
    vignette(c)

def dance_spin(surf, c, lt, t, f, lb, d):
    sky(c, tint(E.COL["Green"], 0.8), (1, 1, 1)); sunburst(c, t, 960, 600, E.COL["Green"], 0.22)
    for i in range(14): sparkle(c, (i * 233 + t * 40) % 1920, (i * 157) % 1080, 10 + 10 * abs(math.sin(t * 3 + i)))
    beat = (t - MB0) / MBEAT
    spin = math.cos(min(1, lt / 0.8) * TAU) if lt < 0.8 else 1.0
    c.save(); cam(c, 960, 720, 1.5)
    c.translate(900, 0); c.scale(spin if abs(spin) > 0.05 else 0.05, 1); c.translate(-900, 0)
    pip(c, 900, 1120, 1.0, t, mouth=E.mo(f), pose="cheer" if lt < 0.8 else "dance", expr="giggle" if lt < 0.8 else "sparkle", jump=40 * abs(math.sin(math.pi * beat)))
    c.restore()
    if lt > 0.8: bouncy_word(c, "Wheee!", 1480, 300, 130, hexc("#FF8A3D"), t, d["t0"] + 0.85)
    vignette(c)

def balloon_dance(surf, c, lt, t, f, lb, d):
    sky(c); clouds(c, t); pipkit.garden(c, t); blur_surface(surf, 8)
    beat = (t - MB0) / MBEAT
    for i, col in enumerate(["Red", "Blue", "Green"]):
        sx = 520 + i * 440 + 60 * math.sin(math.pi * beat / 2)
        sy = 430 - 60 * abs(math.sin(math.pi * (beat + i * 0.5)))
        balloon(c, sx, sy, 1.35, E.COL[col], t + i, happy=int(beat * 2) % 2 == 0, wink=i == 1, squash=0.08 * math.sin(math.pi * beat * 2 + i))
    k = back(lt / 0.5)
    bo(c, 960, 1180 - 260 * k, 1.1, t, happy=True, jump=30 * abs(math.sin(math.pi * beat)), paw_wave=True)
    vignette(c)

shots = []  # (start, end, fn, data, origin, story_beat)
def add(a, b, fn, d=None, origin=None, sb=MBEAT):
    shots.append((a, b, fn, d or {}, a if origin is None else origin, sb))

add(0.0, 2.95, cold_open)
add(2.95, 5.95, E.intro_close)
seed = 0
for col in ["Red", "Blue", "Green"]:
    v0 = VERSE_START[col]
    for li, fn in enumerate([E.wide_hold, E.sky_birds, E.count, E.balloon_close, E.release, E.wave]):
        a = v0 + li * LINE; b = a + LINE; seed += 1
        d = {"color": col, "seed": seed}
        origin = HOORAY[col] - 5 * SB if fn is E.count else a
        add(a, b, fn, d, origin, SB)
    if col == "Red":
        add(v0 + 6 * LINE, 25.2, E.inter, {"color": "Blue"}, origin=23.36 - 5 * MBEAT)
    if col == "Blue":
        add(v0 + 6 * LINE, 44.0, E.inter, {"color": "Green"}, origin=42.0 - 5 * MBEAT)
        # Suno's musical break before verse 3: dance party with the green balloon
        add(44.0, 48.8, dance_wide, {"color": "Green"})
        add(48.8, 51.2, dance_spin, {"color": "Green"})
        add(51.2, 53.9, balloon_dance, {"color": "Green"})
add(68.4, 73.6, E.outro, {}, origin=68.4)
add(73.6, TOTAL, E.endcard)

def draw(surf, i, f):
    a, b, fn, d, origin, sb = shots[i]
    d = dict(d); d["t0"] = origin
    E.BEAT = sb
    t = f / FPS
    pipkit.BEAT_OVERRIDE[0] = (t - MB0) / MBEAT
    col = d.get("color", "Red")
    E.meadow = WORLD.get(col, pipkit.meadow)
    pipkit.ACCESSORY["bo"] = {"Blue": "shades", "Green": "flower"}.get(col)
    pipkit.ACCESSORY["pip"] = ("shades" if fn is E.wide_hold else None) if col == "Blue" else ("flower" if col == "Green" else None)
    c = cairo.Context(surf); c.set_source_rgb(1, 1, 1); c.paint()
    # gentle camera pulse on every beat (keeps energy without fast cutting)
    ph = ((t - MB0) / MBEAT) % 1.0
    z = 1 + 0.018 * math.exp(-ph * 6)
    c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2)
    fn(surf, c, t - a, t, f, (t - origin) / sb, d)

OUT = "/home/claude/ep/shots_suno"
def render(i):
    a, b = shots[i][0], shots[i][1]
    f0, f1 = int(round(a * FPS)), int(round(b * FPS))
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    tmp = f"{OUT}/s{i:02d}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        draw(surf, i, f); surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); assert p.wait() == 0
    os.rename(tmp, f"{OUT}/s{i:02d}.mp4")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1] == "still":
        t = float(sys.argv[2]); i = max(k for k, s in enumerate(shots) if s[0] <= t)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); draw(surf, i, int(t * FPS)); surf.write_to_png(sys.argv[3])
    elif sys.argv[1] == "list":
        for k, s in enumerate(shots): print(k, round(s[0], 2), round(s[1], 2), s[2].__name__, s[3].get("color", ""))
    else:
        part, n = int(sys.argv[2]), int(sys.argv[3])
        for i in range(part, len(shots), n):
            if not os.path.exists(f"{OUT}/s{i:02d}.mp4"): render(i)
