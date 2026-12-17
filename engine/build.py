"""Build a Pip episode from an episode folder (episode.json + scenes.py) and a song file.

usage:
  python3 engine/build.py episodes/<slug> <song.mp3> sync     # word timings + line alignment -> out/timing.json
  python3 engine/build.py episodes/<slug> <song.mp3> qa       # contact sheet of 12 frames -> out/qa_sheet.png
  python3 engine/build.py episodes/<slug> <song.mp3> render   # video, captions, thumbnail, description -> out/
  python3 engine/build.py episodes/<slug> <song.mp3> all      # sync + render + qa
  python3 engine/build.py episodes/<slug> - preview           # scenes drawn with fake 7 s sections, no song needed
"""
import sys, os, json, math, subprocess, importlib.util
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "engine"))
import cairocffi as cairo
import pipkit
import sync

W, H, FPS = 1920, 1080, 30
EP, SONG, CMD = sys.argv[1], sys.argv[2], sys.argv[3]
EP = os.path.abspath(EP)
OUT = os.path.join(EP, "out"); os.makedirs(OUT, exist_ok=True)
META = json.load(open(os.path.join(EP, "episode.json")))


def load_scenes():
    spec = importlib.util.spec_from_file_location("scenes", os.path.join(EP, "scenes.py"))
    m = importlib.util.module_from_spec(spec); sys.path.insert(0, EP); spec.loader.exec_module(m)
    return m


S = load_scenes()


# ---------------- timing ----------------
def do_sync():
    words, total = sync.asr_words(SONG)
    lines = [(vi, ln) for vi, v in enumerate(META["verses"]) for ln in v["lines"]]
    starts, matched = sync.align_lines([ln for _, ln in lines], words, total)
    b0, beat, tempo = sync.beat_grid(SONG)
    # a verse starts a little before its first sung line; the first verse also gets any instrumental intro
    vstart = {}
    for (vi, _), st in zip(lines, starts):
        vstart.setdefault(vi, st)
    secs = []
    for vi, v in enumerate(META["verses"]):
        a = 0.0 if vi == 0 else max(0.0, vstart[vi] - 0.15)
        b = (vstart[vi + 1] - 0.15) if vi + 1 < len(META["verses"]) else total
        secs.append([v["scene"], round(a, 2), round(b, 2)])
    caps = []
    for i, ((vi, ln), st) in enumerate(zip(lines, starts)):
        en = starts[i + 1] - 0.05 if i + 1 < len(starts) else min(total, st + 5.0)
        caps.append([round(st, 2), round(max(en, st + 0.6), 2), ln])
    d = {"words": words, "total": total, "sections": secs, "captions": caps, "beat0": b0, "beat": beat,
         "tempo": tempo, "lines_matched": matched, "lines_total": len(lines)}
    json.dump(d, open(os.path.join(OUT, "timing.json"), "w"), indent=1)
    print(f"lines matched {matched}/{len(lines)}  tempo {tempo:.1f}  length {total:.1f}s")
    for s in secs: print("  ", s)
    return d


def timing():
    return json.load(open(os.path.join(OUT, "timing.json")))


# ---------------- shots ----------------
def make_shots(d):
    var = getattr(S, "VARIANTS", [(1.0, 960, 540), (1.2, 1100, 460), (1.0, 960, 540), (1.12, 860, 480)])
    svar = getattr(S, "SCENE_VARIANTS", {})
    shots = []
    for name, a, b in d["sections"]:
        dur = b - a
        n = 1 if dur < 9 else max(2, round(dur / 4.5))
        cuts = [a + dur * k / n for k in range(n + 1)]
        vv = svar.get(name, var)
        for k in range(n):
            shots.append((name, a, b, cuts[k], cuts[k + 1], tuple(vv[k % len(vv)] if n > 1 else vv[0])))
    return shots


def draw(surf, shot, f, d):
    name, a, b, s0, s1, (z, fx, fy) = shot
    t = f / FPS
    pipkit.BEAT_OVERRIDE[0] = (t - d["beat0"]) / d["beat"]
    c = cairo.Context(surf); c.set_source_rgb(1, 1, 1); c.paint()
    ph = ((t - d["beat0"]) / d["beat"]) % 1.0
    zz = z * (1 + 0.015 * math.exp(-ph * 6))          # small zoom pulse on every beat
    c.translate(960, 540); c.scale(zz, zz); c.translate(-fx, -fy)
    S.SURF = surf
    S.SCENES[name](c, t, t - a, b - a, f)


_D = None
def _init():
    global _D
    _D = timing()
    S.MOUTH = sync.mouth_track(SONG, [tuple(w) for w in _D["words"]], _D["total"])


def render_shot(i):
    d = _D; shot = make_shots(d)[i]
    dst = os.path.join(OUT, "shots", f"s{i:02d}.mp4")
    if os.path.exists(dst): return dst
    tmp = dst.replace(".mp4", ".tmp.mp4")
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(int(round(shot[3] * FPS)), int(round(shot[4] * FPS))):
        draw(surf, shot, f, d); surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); assert p.wait() == 0, f"ffmpeg failed on shot {i}"
    os.rename(tmp, dst); return dst


def safe_name():
    return "".join(ch for ch in META["short_name"] if ch.isalnum() or ch in " -_").strip()


def do_render():
    d = timing(); shots = make_shots(d)
    os.makedirs(os.path.join(OUT, "shots"), exist_ok=True)
    with Pool(2, initializer=_init) as pool:
        files = pool.map(render_shot, range(len(shots)))
    lst = os.path.join(OUT, "shots", "list.txt")
    open(lst, "w").write("".join(f"file '{os.path.basename(x)}'\n" for x in files))
    v = os.path.join(OUT, "shots", "v.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", v], check=True)
    final = os.path.join(OUT, "episode.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", v, "-i", SONG, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final], check=True)
    write_srt(d); write_thumb(); write_description()
    print("rendered", final, os.path.getsize(final) // 1_000_000, "MB")


def write_srt(d):
    def ts(x):
        ms = int(round(x * 1000)); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    out = "".join(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{txt}\n\n" for i, (a, b, txt) in enumerate(d["captions"]))
    open(os.path.join(OUT, "captions.srt"), "w").write(out)
    open(os.path.join(OUT, "lyrics.txt"), "w").write("\n".join(t for _, _, t in d["captions"]) + "\n")


def write_thumb():
    from PIL import Image
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    c.set_source_rgb(1, 1, 1); c.paint()
    S.SURF = surf; S.thumbnail(surf, c); surf.flush()
    png = os.path.join(OUT, "thumb_full.png"); surf.write_to_png(png)
    Image.open(png).convert("RGB").resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail.jpg"), quality=90)


def write_description():
    m = META
    lyr = [ln for v in m["verses"] for ln in v["lines"]]
    parts = [m["description_intro"], "", "What kids learn:"] + [f"- {x}" for x in m.get("learning_points", [])]
    parts += ["", "Lyrics:"] + lyr
    log = os.path.join(ROOT, "published.json")
    if os.path.exists(log):
        prev = [e for e in json.load(open(log)) if e.get("slug") != m["slug"]][-4:]
        if prev:
            parts += ["", "More Pip and Bo songs:"] + [f"{e['short_name']}: https://youtu.be/{e['video_id']}" for e in reversed(prev)]
    parts += ["", " ".join(m.get("hashtags", []))]
    txt = "\n".join(parts)[:4900]
    open(os.path.join(OUT, "description.txt"), "w").write(txt)


# ---------------- quality check ----------------
def do_qa(fake=False):
    from PIL import Image
    if fake:
        secs, a = [], 0.0
        for v in META["verses"]:
            secs.append([v["scene"], a, a + 7.0]); a += 7.0
        d = {"sections": secs, "beat0": 0.0, "beat": 0.5, "total": a}
        S.MOUTH = None
    else:
        d = timing()
        S.MOUTH = sync.mouth_track(SONG, [tuple(w) for w in d["words"]], d["total"])
    shots = make_shots(d)
    times = [d["total"] * (k + 0.5) / 12 for k in range(12)]
    ims = []
    for t in times:
        i = max(k for k, s in enumerate(shots) if s[3] <= t + 1e-6)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); draw(surf, shots[i], int(t * FPS), d); surf.flush()
        p = os.path.join(OUT, f"qa_{t:05.1f}.png"); surf.write_to_png(p); ims.append(Image.open(p).resize((640, 360)))
    sheet = Image.new("RGB", (640 * 3, 360 * 4), "white")
    for k, im in enumerate(ims): sheet.paste(im, ((k % 3) * 640, (k // 3) * 360))
    sheet.save(os.path.join(OUT, "qa_sheet.png")); print("qa sheet", os.path.join(OUT, "qa_sheet.png"))


if __name__ == "__main__":
    if CMD == "sync": do_sync()
    elif CMD == "render": do_render()
    elif CMD == "qa": do_qa()
    elif CMD == "preview": do_qa(fake=True)
    elif CMD == "thumb": write_thumb()
    elif CMD == "all": do_sync(); do_render(); do_qa()
