#!/usr/bin/env python3
"""Small helpers for tennis video analysis. Needs opencv, numpy, pillow and ffmpeg."""
import argparse, json, subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def box(text):
    """'x0,y0,x1,y1' in source pixels"""
    return tuple(int(v) for v in text.split(",")) if text else None


def crop(frame, b):
    return frame[b[1]:b[3], b[0]:b[2]] if b else frame


def frames(path, start=0.0, end=None):
    """Yield (timestamp in seconds, frame)."""
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise SystemExit(f"Cannot open {path}")
    if start > 0:
        cap.set(cv2.CAP_PROP_POS_MSEC, start * 1000)
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        t = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
        if end is not None and t > end:
            break
        yield t, frame
    cap.release()


def tile(frame, width, label):
    h = round(frame.shape[0] * width / frame.shape[1])
    mode = cv2.INTER_AREA if width < frame.shape[1] else cv2.INTER_CUBIC
    out = cv2.resize(frame, (width, h), interpolation=mode)
    cv2.putText(out, label, (3, 15), 0, 0.5, (0, 0, 0), 3, cv2.LINE_AA)
    cv2.putText(out, label, (3, 15), 0, 0.5, (0, 255, 255), 1, cv2.LINE_AA)
    return out


def grid(rows, out):
    n = max(len(r) for r in rows)
    blank = np.zeros_like(rows[0][0])
    cv2.imwrite(out, np.vstack([np.hstack(r + [blank] * (n - len(r))) for r in rows]))
    print("wrote", out)


def cmd_sheet(a):
    """Overview: one frame every --every seconds."""
    tiles, due = [], a.start
    for t, f in frames(a.video, a.start, a.end):
        if t + 1e-6 >= due:
            tiles.append(tile(crop(f, box(a.crop)), a.width, f"{t:.1f}"))
            due += a.every
    if not tiles:
        raise SystemExit("No frames in that range")
    grid([tiles[i:i + a.cols] for i in range(0, len(tiles), a.cols)], a.out)


def cmd_strip(a):
    """One row of consecutive frames per start time."""
    rows = []
    for s in (float(v) for v in a.times.split(",")):
        row = []
        for k, (t, f) in enumerate(frames(a.video, s)):
            if k % a.step == 0:
                row.append(tile(crop(f, box(a.crop)), a.width, f"{t:.2f}"))
            if len(row) == a.n:
                break
        if row:
            rows.append(row)
    if not rows:
        raise SystemExit("No frames at those times")
    grid(rows, a.out)


def cmd_motion(a):
    """List moments with movement inside a box, e.g. above the server's head."""
    prev, hits = None, []
    for t, f in frames(a.video, a.start, a.end):
        g = cv2.GaussianBlur(cv2.cvtColor(crop(f, box(a.box)), cv2.COLOR_BGR2GRAY), (3, 3), 0)
        if prev is not None:
            hits.append((t, int((cv2.absdiff(g, prev) > 28).sum())))
        prev = g
    groups = []
    for t, v in hits:
        if v < a.min:
            continue
        if groups and t - groups[-1][-1][0] < 0.5:
            groups[-1].append((t, v))
        else:
            groups.append([(t, v)])
    for g in groups:
        peak = max(g, key=lambda e: e[1])
        print(f"{g[0][0]:.2f} to {g[-1][0]:.2f} s, peak at {peak[0]:.2f}")
    print(len(groups), "moments. Confirm each one by eye.")


def cmd_toss(a):
    """Fit free flight. Points are 't,y;t,y;...' with y in pixels, downwards."""
    p = np.array([[float(v) for v in q.split(",")] for q in a.points.split(";")])
    if len(p) < 4:
        raise SystemExit("Use at least 4 points between release and contact")
    t0 = p[0, 0]
    c2, c1, c0 = np.polyfit(p[:, 0] - t0, p[:, 1], 2)
    if c2 <= 0:
        raise SystemExit("Not a falling-ball curve: check the points")
    top = -c1 / (2 * c2)
    scale = 2 * c2 / 9.81
    rise = (c0 - np.polyval([c2, c1, c0], top)) / scale
    err = np.abs(np.polyval([c2, c1, c0], p[:, 0] - t0) - p[:, 1]).max()
    print(f"top at {t0 + top:.2f} s, {rise:.2f} m above the first point")
    print(f"scale {scale:.0f} px per metre, largest fit error {err:.1f} px")


def font(size, bold=True):
    names = (["DejaVuSans-Bold.ttf", "Arial Bold.ttf", "arialbd.ttf"] if bold
             else ["DejaVuSans.ttf", "Arial.ttf", "arial.ttf"])
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


class Clip:
    """Frames of one player, addressed by real seconds from contact."""

    def __init__(self, c, size, t0, t1):
        slow, contact = c.get("slow", 1), c["contact"]
        self.t, self.f = [], []
        lo = max(0, contact + (t0 - 0.05) * slow)
        for t, fr in frames(c["video"], lo, contact + (t1 + 0.05) * slow):
            self.t.append((t - contact) / slow)
            self.f.append(self.fit(crop(fr, c.get("crop")), size))
        if not self.t:
            raise SystemExit(f"No frames for {c['name']}")
        self.t = np.array(self.t)
        self.name, self.note = c["name"], c.get("note", "")
        self.starts = c.get("starts", self.t[0])
        k = int(np.abs(self.t - self.starts).argmin())
        img = Image.fromarray(cv2.cvtColor(cv2.convertScaleAbs(self.f[k], alpha=0.3), cv2.COLOR_BGR2RGB))
        ImageDraw.Draw(img).multiline_text(
            (size[0] / 2, size[1] * 0.2), "Footage starts\nafter the toss",
            font=font(32), fill="white", anchor="mm", align="center")
        self.wait = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)

    @staticmethod
    def fit(fr, size):
        """Cover the panel without stretching the picture."""
        w, h = size
        k = max(w / fr.shape[1], h / fr.shape[0])
        fr = cv2.resize(fr, (max(w, round(fr.shape[1] * k)), max(h, round(fr.shape[0] * k))),
                        interpolation=cv2.INTER_CUBIC)
        x, y = (fr.shape[1] - w) // 2, (fr.shape[0] - h) // 2
        return fr[y:y + h, x:x + w]

    def at(self, t):
        if t < self.starts - 0.02:
            return self.wait
        return self.f[int(np.abs(self.t - t).argmin())]


def cmd_compare(a):
    """Side-by-side video from a JSON file. See compare.example.json."""
    cfg = json.load(open(a.config, encoding="utf-8"))
    t0, t1 = cfg["from"], cfg["to"]
    n, gap, W, H, top, ph = len(cfg["clips"]), 6, 1080, 1350, 130, 900
    pw = (W - gap * (n - 1)) // n
    clips = [Clip(c, (pw, ph), t0, t1) for c in cfg["clips"]]
    bar = lambda t: int(90 + (t - t0) / (t1 - t0) * 900)
    cache = {}

    def base(title, sub):
        if (title, sub) in cache:
            return cache[title, sub]
        im = Image.new("RGB", (W, H), (17, 24, 34))
        d = ImageDraw.Draw(im)

        def text(x, y, s, size, bold, fill, width):
            while size > 14 and d.textlength(s, font=font(size, bold)) > width:
                size -= 1
            d.text((x, y), s, font=font(size, bold), fill=fill, anchor="mm")

        for i, c in enumerate(clips):
            x = i * (pw + gap) + pw // 2
            text(x, 48, c.name, 44, True, "white", pw - 16)
            text(x, 96, c.note, 24, False, (170, 182, 196), pw - 16)
        text(W // 2, 1085, title, 46, True, "white", W - 60)
        text(W // 2, 1142, sub, 30, False, (205, 214, 224), W - 60)
        d.line((90, 1230, 990, 1230), fill=(70, 84, 100), width=8)
        d.line((bar(0), 1212, bar(0), 1248), fill=(150, 164, 180), width=4)
        d.text((bar(0), 1274), "contact", font=font(24, False), fill=(170, 182, 196), anchor="mm")
        cache[title, sub] = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
        return cache[title, sub]

    def draw(title, sub, t):
        o = base(title, sub).copy()
        for i, c in enumerate(clips):
            x = i * (pw + gap)
            o[top:top + ph, x:x + pw] = c.at(t)
        cv2.circle(o, (bar(t), 1230), 15, (80, 190, 255), -1, cv2.LINE_AA)
        return o

    stops = [(s["t"], s["title"], s["text"]) for s in cfg["stops"]]
    if a.test:
        cells = [cv2.resize(draw(x, y, t), (432, 540)) for t, x, y in stops]
        grid([cells[i:i + 4] for i in range(0, len(cells), 4)], a.out)
        return

    fps, seq = 30, []

    def run(p, q, slow, x, y):
        k = max(int((q - p) * slow * fps), 1)
        seq.extend((x, y, p + (q - p) * i / k) for i in range(k))

    run(t0, t1, 4, cfg["title"], "Lined up at contact, 4 times slower")
    seq.extend([seq[-1]] * 15)
    p = t0
    for t, x, y in stops:
        run(p, t, 7, x, y)
        seq.extend([(x, y, t)] * 66)
        p = t
    for _ in range(2):
        run(t0, t1, 1, "Real speed", "All at true speed")
        seq.extend([seq[-1]] * 18)
    encode((draw(*s) for s in seq), a.out, (W, H), fps)


COLORS = {"green": (110, 220, 60), "orange": (40, 190, 255), "red": (60, 70, 255), "white": (250, 240, 235)}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def encode(images, out, size, fps=30):
    """Write BGR images of one size to a phone-friendly mp4."""
    ff = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
         "-s", f"{size[0]}x{size[1]}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "20",
         "-preset", "fast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    n = 0
    for im in images:
        ff.stdin.write(im.tobytes())
        n += 1
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg failed")
    print(f"wrote {out}, {n / fps:.0f} s")


def tag(im, text):
    """Small label in the top left corner."""
    p = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(p)
    f = font(26)
    d.rectangle((12, 12, 32 + d.textlength(text, font=f), 54), fill=(17, 24, 34))
    d.text((22, 33), text, font=f, fill="white", anchor="lm")
    return cv2.cvtColor(np.array(p), cv2.COLOR_RGB2BGR)


def frame_at(path, t):
    best = None
    for ft, f in frames(path, max(0, t - 0.3), t + 0.3):
        if best is None or abs(ft - t) < abs(best[0] - t):
            best = (ft, f)
    if best is None:
        raise SystemExit(f"No frame near {t} s in {path}")
    return best[1]


def cmd_steps(a):
    """Four moments side by side with circles and short labels, from a JSON file."""
    c = load(a.config)
    b, n = box(c["crop"]) if isinstance(c["crop"], str) else tuple(c["crop"]), len(c["panels"])
    pw, ph, gap, top = 560, 700, 10, 70
    notes = max(len(p.get("notes", [])) for p in c["panels"])
    im = np.zeros((top + ph + 18 + 42 * notes, n * pw + (n - 1) * gap, 3), np.uint8)
    im[:] = (34, 24, 17)
    k = max(pw / (b[2] - b[0]), ph / (b[3] - b[1]))
    ox, oy = ((b[2] - b[0]) * k - pw) / 2, ((b[3] - b[1]) * k - ph) / 2
    for i, p in enumerate(c["panels"]):
        x = i * (pw + gap)
        im[top:top + ph, x:x + pw] = Clip.fit(crop(frame_at(c["video"], p["t"]), b), (pw, ph))
        panel = im[top:top + ph, x:x + pw]
        for m in p.get("marks", []):
            at = (round((m["x"] - b[0]) * k - ox), round((m["y"] - b[1]) * k - oy))
            ax = (round(m["rx"] * k), round(m.get("ry", m["rx"]) * k))
            cv2.ellipse(panel, at, ax, 0, 0, 360, (0, 0, 0), 11, cv2.LINE_AA)
            cv2.ellipse(panel, at, ax, 0, 0, 360, COLORS[m["color"]], 6, cv2.LINE_AA)
    pic = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(pic)
    d.text((20, top // 2), c["title"], font=font(36), fill="white", anchor="lm")
    for i, p in enumerate(c["panels"]):
        x, label = i * (pw + gap), f"{i + 1} {p['label']}"
        d.rectangle((x, top, x + 24 + d.textlength(label, font=font(26)), top + 43), fill="black")
        d.text((x + 12, top + 21), label, font=font(26), fill="white", anchor="lm")
        for j, (color, text) in enumerate(p.get("notes", [])):
            y, rgb = top + ph + 32 + 42 * j, COLORS[color][::-1]
            d.ellipse((x + 8, y - 11, x + 30, y + 11), fill=rgb)
            d.text((x + 38, y), text, font=font(26), fill=rgb, anchor="lm")
    pic.save(a.out, quality=90)
    print("wrote", a.out)


def cmd_court(a):
    """Turn bounce positions in the picture into metres on the court, from a JSON file."""
    c = load(a.config)
    if len(c["points"]) < 4:
        raise SystemExit("Mark at least 4 court points")
    src = np.array([p["image"] for p in c["points"]], np.float32)
    dst = np.array([p["court"] for p in c["points"]], np.float32)
    H, _ = cv2.findHomography(src, dst)
    if H is None:
        raise SystemExit("The court points don't work: use 4 that are not on one line")
    to = lambda q: cv2.perspectiveTransform(np.array(q, np.float32).reshape(-1, 1, 2), H).reshape(-1, 2)
    print(f"largest error on the marked points: {np.linalg.norm(to(src) - dst, axis=1).max():.2f} m"
          + (" (always 0 with exactly 4, add more to test it)" if len(src) == 4 else ""))
    left, right = (0, 10.97) if c.get("doubles") else (1.37, 9.60)
    out, count = [], {}
    for ball, (x, y) in zip(c["balls"], to([b["image"] for b in c["balls"]])):
        r = ("long" if y > 11.89 else "wide" if not left <= x <= right else
             "deep" if y > 6.40 else "short" if y >= 0 else "own side")
        out.append([ball["stroke"], round(float(x), 1), round(float(y), 1)])
        count.setdefault(ball["stroke"], {}).setdefault(r, 0)
        count[ball["stroke"]][r] += 1
        print(f"{ball['stroke']}  {x:5.1f} m across  {y:5.1f} m from the net  {r}")
    print("counts:", json.dumps(count))
    print("BALLS =", json.dumps(out))


def cmd_trace(a):
    """Draw the ball's path over a clip, from a JSON file."""
    c = load(a.config)
    size = (1280, 720)
    pts = np.array(c["points"], float)

    def images():
        for t, f in frames(c["video"], c["from"], c["to"]):
            k = max(size[0] / f.shape[1], size[1] / f.shape[0])
            ox, oy = (f.shape[1] * k - size[0]) / 2, (f.shape[0] * k - size[1]) / 2
            im = Clip.fit(f, size)
            seen = pts[pts[:, 0] <= t + 1e-3]
            if len(seen):
                q = np.stack([seen[:, 1] * k - ox, seen[:, 2] * k - oy], 1).round().astype(np.int32)
                cv2.polylines(im, [q.reshape(-1, 1, 2)], False, (0, 0, 0), 7, cv2.LINE_AA)
                cv2.polylines(im, [q.reshape(-1, 1, 2)], False, (60, 230, 255), 4, cv2.LINE_AA)
                if len(seen) == len(pts):
                    cv2.ellipse(im, tuple(int(v) for v in q[-1]), (22, 9), 0, 0, 360, (110, 220, 60), 3, cv2.LINE_AA)
            yield t, tag(im, c["label"])

    encode(resample(images(), c["from"], c["to"], c.get("slow", 2)), a.out, size)


def resample(timed, t0, t1, slow, fps=30):
    """Repeat or skip frames so the clip runs at 1/slow speed."""
    need, last = 0, None
    total = max(1, round((t1 - t0) * slow * fps))
    for t, im in timed:
        while last is not None and need < total and t0 + need / fps / slow < t:
            yield last
            need += 1
        last = im
    while last is not None and need < total:
        yield last
        need += 1


def cmd_recap(a):
    """Each stroke at normal speed, then as a slow close-up, from a JSON file."""
    c = load(a.config)
    size = (1280, 720)

    def images():
        for s in c["strokes"]:
            t0, t1 = s["contact"] - s.get("before", 1.6), s["contact"] + s.get("after", 1.6)
            wide = ((t, tag(Clip.fit(f, size), s["label"])) for t, f in frames(s["video"], max(0, t0), t1))
            yield from resample(wide, max(0, t0), t1, 1)
            t0, t1, b = max(0, s["contact"] - 1.1), s["contact"] + 0.4, tuple(s["crop"])
            close = ((t, tag(pad(crop(f, b), size), s["label"] + ", slow")) for t, f in frames(s["video"], t0, t1))
            yield from resample(close, t0, t1, s.get("slow", 4))

    encode(images(), a.out, size)


def pad(im, size):
    """Show the whole picture on a dark background."""
    k = min(size[0] / im.shape[1], size[1] / im.shape[0])
    im = cv2.resize(im, (round(im.shape[1] * k), round(im.shape[0] * k)), interpolation=cv2.INTER_CUBIC)
    out = np.full((size[1], size[0], 3), (34, 24, 17), np.uint8)
    y, x = (size[1] - im.shape[0]) // 2, (size[0] - im.shape[1]) // 2
    out[y:y + im.shape[0], x:x + im.shape[1]] = im
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(required=True)

    def add(name, fn):
        p = sub.add_parser(name, help=fn.__doc__)
        p.set_defaults(fn=fn)
        return p

    p = add("sheet", cmd_sheet)
    p.add_argument("video"); p.add_argument("--every", type=float, default=2)
    p.add_argument("--start", type=float, default=0); p.add_argument("--end", type=float)
    p.add_argument("--crop"); p.add_argument("--width", type=int, default=260)
    p.add_argument("--cols", type=int, default=8); p.add_argument("--out", default="sheet.jpg")

    p = add("strip", cmd_strip)
    p.add_argument("video"); p.add_argument("--times", required=True)
    p.add_argument("--n", type=int, default=12); p.add_argument("--step", type=int, default=1)
    p.add_argument("--crop"); p.add_argument("--width", type=int, default=200)
    p.add_argument("--out", default="strip.jpg")

    p = add("motion", cmd_motion)
    p.add_argument("video"); p.add_argument("--box", required=True)
    p.add_argument("--min", type=int, default=60)
    p.add_argument("--start", type=float, default=0); p.add_argument("--end", type=float)

    p = add("toss", cmd_toss)
    p.add_argument("--points", required=True)

    p = add("compare", cmd_compare)
    p.add_argument("config"); p.add_argument("--test", action="store_true")
    p.add_argument("--out", default="compare.mp4")

    for name, fn, out in (("steps", cmd_steps, "steps.jpg"), ("court", cmd_court, None),
                          ("trace", cmd_trace, "trace.mp4"), ("recap", cmd_recap, "recap.mp4")):
        p = add(name, fn)
        p.add_argument("config")
        if out:
            p.add_argument("--out", default=out)

    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
