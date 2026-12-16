"""Song analysis: word timings (speech recognition), lyric-line alignment, beat grid and lip-sync mouth track."""
import os, re
import numpy as np, librosa

MODEL = os.environ.get("PIP_ASR_MODEL", os.path.expanduser("~/models/sherpa-onnx-zipformer-en-2023-06-26/"))


def asr_words(path):
    """Return ([(time_sec, word), ...], song_length_sec) using an offline English recogniser on overlapping windows."""
    import sherpa_onnx
    rec = sherpa_onnx.OfflineRecognizer.from_transducer(
        encoder=MODEL + "encoder-epoch-99-avg-1.int8.onnx", decoder=MODEL + "decoder-epoch-99-avg-1.int8.onnx",
        joiner=MODEL + "joiner-epoch-99-avg-1.int8.onnx", tokens=MODEL + "tokens.txt",
        num_threads=2, decoding_method="modified_beam_search")
    y, sr = librosa.load(path, sr=16000, mono=True)
    total = len(y) / sr
    words, W, HOP, t0 = [], 8.0, 6.0, 0.0
    while t0 < total:
        s = rec.create_stream(); s.accept_waveform(sr, y[int(t0 * sr): int((t0 + W) * sr)]); rec.decode_stream(s)
        cur, st = "", None
        last = t0 + W >= total
        for tk, tt in zip(s.result.tokens, s.result.timestamps):
            if tk.startswith(" "):
                if cur and (st < HOP or last): words.append((round(t0 + st, 2), cur.lower()))
                cur, st = tk[1:], tt
            else:
                cur += tk; st = tt if st is None else st
        if cur and (st < HOP or last): words.append((round(t0 + st, 2), cur.lower()))
        t0 += HOP
    return sorted(words), total


def norm(s):
    return [w for w in re.sub(r"[^a-z0-9' ]", " ", s.lower().replace("-", " ")).split() if w]


def _sim(a, b):
    a, b = a.strip("'"), b.strip("'")
    if not a or not b: return 0.0
    if a == b: return 1.0
    if len(a) >= 3 and len(b) >= 3 and (a[:3] == b[:3] or a.startswith(b) or b.startswith(a)): return 0.8
    if a[0] == b[0] and a[-1] == b[-1] and abs(len(a) - len(b)) <= 1: return 0.5
    return 0.0


def align_lines(lines, words, total):
    """Find when each lyric line starts in the sung song.
    Aligns the whole lyric word sequence against the recognised word sequence at once (like a diff),
    so misheard words and ad-libs don't derail it. Returns (start times, number of lines anchored)."""
    import numpy as np
    L, owner = [], []
    for li, ln in enumerate(lines):
        for k, w in enumerate(norm(ln)):
            L.append(w); owner.append((li, k))
    A = [w for _, w in words]; At = [t for t, _ in words]
    n, m, GAP = len(L), len(A), -0.35
    S = np.zeros((n + 1, m + 1)); P = np.zeros((n + 1, m + 1), dtype=np.int8)
    S[1:, 0] = GAP * np.arange(1, n + 1); S[0, 1:] = 0.0          # ASR words before the first lyric are free (intro noise)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            sim = _sim(L[i - 1], A[j - 1])
            opts = (S[i - 1, j - 1] + (sim if sim > 0 else -0.5), S[i - 1, j] + GAP, S[i, j - 1] + GAP)
            k = int(np.argmax(opts)); S[i, j] = opts[k]; P[i, j] = k
    j = int(np.argmax(S[n, :]))                                    # trailing ASR words are free too
    i = n; hits = {}
    while i > 0 and j > 0:
        k = P[i, j]
        if k == 0:
            if _sim(L[i - 1], A[j - 1]) >= 0.5:
                li, pos = owner[i - 1]
                hits.setdefault(li, []).append((pos, At[j - 1]))
            i, j = i - 1, j - 1
        elif k == 1: i -= 1
        else: j -= 1
    starts = [None] * len(lines)
    for li, hs in hits.items():
        if len(hs) >= min(2, len(norm(lines[li]))):
            pos, t = min(hs)                                       # earliest matched word of the line
            starts[li] = max(0.0, t - 0.32 * pos)                  # step back over any unmatched leading words
    known = [(i, s) for i, s in enumerate(starts) if s is not None]
    if not known:
        return [total * i / len(lines) for i in range(len(lines))], 0
    for i, s in enumerate(starts):
        if s is None:
            prev = max([k for k in known if k[0] < i], default=(-1, 0.0), key=lambda k: k[0])
            nxt = min([k for k in known if k[0] > i], default=(len(lines), total), key=lambda k: k[0])
            starts[i] = prev[1] + (nxt[1] - prev[1]) * (i - prev[0]) / (nxt[0] - prev[0])
    for i in range(1, len(starts)):
        starts[i] = max(starts[i], starts[i - 1] + 0.3)
    return starts, len(known)


def beat_grid(path):
    y, sr = librosa.load(path, sr=22050)
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
    bt = librosa.frames_to_time(beats, sr=sr)
    return float(bt[0]), float(np.median(np.diff(bt))), float(np.atleast_1d(tempo)[0])


def mouth_track(path, words, total, fps=30):
    """Mouth openness per video frame: vocal-band energy, gated to moments where words are sung."""
    y, sr = librosa.load(path, sr=22050, mono=True)
    Dm = librosa.stft(y, n_fft=2048, hop_length=256); Hm, _ = librosa.decompose.hpss(np.abs(Dm))
    f = librosa.fft_frequencies(sr=sr, n_fft=2048); band = (f > 300) & (f < 3400)
    e = np.sqrt((Hm[band] ** 2).sum(0)); t = librosa.frames_to_time(np.arange(len(e)), sr=sr, hop_length=256)
    gate = np.zeros_like(t)
    for i, (wt, w) in enumerate(words):
        nxt = words[i + 1][0] if i + 1 < len(words) else wt + 0.5
        gate[(t >= wt - 0.04) & (t <= min(nxt, wt + 0.55))] = 1
    slow = np.convolve(e, np.ones(40) / 40, "same") + 1e-9; fast = np.convolve(e, np.ones(5) / 5, "same")
    m = np.clip(0.35 + 0.9 * (fast / slow - 0.75), 0, 1) * gate
    return np.interp(np.arange(int(total * fps) + fps) / fps, t, m)
