"""Generate a 3D-shaded stage presenter avatar video (1080x1920 @ 30fps) driven by
audio/voice_final.wav (at the approved 1.3x pace set in clean_cut.py) and timed
dynamically from reels/<name>/shots.py + audio/words_final.json.

Usage:
    python tools/make_3d_avatar.py reels/<name>

Look & motion:
- Textured swept-forward dark hair, sleek rectangular glasses, soft contoured beard
- Cream collared button-down shirt under a deep maroon overshirt/jacket
- Clean warm studio spotlight gradient (no circle behind the head)
- Dead-center confident eye contact on talk shots; smooth head turns + upward gaze
  with alternating index-finger point or open-palm presenting hand on split proof shots
- Outputs reels/<name>/assets/avatar.mp4 with voice_final.wav muxed in for avatar_sync.py
"""
import argparse
import importlib.util
import json
import math
import pathlib
import re
import subprocess
import sys
import wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
FPS = 30

# Brand palette
BG_TOP = (247, 239, 231)
BG_BOT = (224, 204, 184)
MAROON = (74, 15, 20)
MAROON_LIGHT = (114, 34, 42)
MAROON_DARK = (38, 7, 10)
PEACH = (249, 185, 140)
CREAM = (255, 249, 243)
SHIRT_BASE = (242, 234, 224)
SHIRT_SH = (206, 194, 180)
SKIN_BASE = (212, 158, 124)
SKIN_HI = (240, 196, 166)
SKIN_SH = (160, 110, 82)
SKIN_LINE = (132, 86, 62)
HAIR = (26, 18, 16)
HAIR_HI = (70, 50, 44)
BEARD_COL = (42, 28, 24)
WHITE = (255, 252, 248)
TONGUE = (182, 76, 80)
MOUTH_IN = (54, 14, 18)

# Word-matching helpers mirroring tools/reel_kit/build.py
NUM = {
    "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
    "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
    "twenty": "20", "thirty": "30", "forty": "40", "fifty": "50",
    "hundred": "100", "percent": "%",
}
DEFAULT_LAYOUT = {
    "talk": "talk", "words": "talk", "cta": "talk", "pop": "talk",
    "screen": "split", "gsc": "split", "chat": "split", "aio": "split",
    "serp": "split", "list": "split", "versus": "split", "stat": "split",
}


def norm(x: str) -> str:
    k = re.sub(r"[^a-z0-9%]", "", x.lower())
    return NUM.get(k, k)


def find_phrase(toks: list[str], phrase: str, start: int = 0) -> int:
    want = "".join(norm(p) for p in phrase.split())
    for i in range(start, len(toks)):
        got = ""
        for j in range(i, min(i + 16, len(toks))):
            got += toks[j]
            if got == want:
                return i
            if not want.startswith(got):
                break
    return -1


def read_wav_envelope(wav_path: pathlib.Path, fps: int):
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        n_frames = wf.getnframes()
        ch = wf.getnchannels()
        raw = wf.readframes(n_frames)
    samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if ch > 1:
        samples = samples.reshape(-1, ch).mean(axis=1)
    dur = n_frames / sr
    total = int(math.ceil(dur * fps))
    win = max(1, sr // fps)
    env = np.zeros(total, dtype=np.float32)
    for i in range(total):
        s0, s1 = i * win, min(len(samples), (i + 1) * win)
        if s1 > s0:
            env[i] = float(np.sqrt(np.mean(samples[s0:s1] ** 2)))
    if len(env) >= 5:
        env = np.convolve(env, [0.1, 0.2, 0.4, 0.2, 0.1], mode="same")
    p92 = float(np.percentile(env[env > 0.004], 92)) if np.any(env > 0.004) else 0.1
    return np.clip((env - 0.008) / max(p92, 0.04), 0.0, 1.0), dur, total


def make_stage_background():
    """Clean warm studio gradient spotlight — no circle behind the head."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = yy / H
    arr = np.zeros((H, W, 3), dtype=np.float32)
    for c in range(3):
        arr[:, :, c] = BG_TOP[c] * (1 - t) + BG_BOT[c] * t
    dist = np.sqrt(((xx - W * 0.5) / 620.0) ** 2 + ((yy - 610.0) / 680.0) ** 2)
    glow = np.clip(1.0 - dist, 0.0, 1.0) ** 1.9
    for c in range(3):
        arr[:, :, c] = np.clip(arr[:, :, c] + glow * (CREAM[c] - arr[:, :, c]) * 0.92, 0, 255)
    vdist = np.sqrt(((xx - W * 0.5) / 780.0) ** 2 + ((yy - H * 0.45) / 1180.0) ** 2)
    vig = np.clip((vdist - 0.72) / 0.55, 0.0, 1.0) * 0.22
    arr *= (1.0 - vig[:, :, None])
    return Image.fromarray(arr.astype(np.uint8), mode="RGB")


def make_shaded_head(w: int = 316, h: int = 398):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx / w - 0.5) * 2.0
    ny = (yy / h - 0.5) * 2.0
    jaw_taper = np.where(ny > 0.15, 1.0 + (ny - 0.15) * 0.26, 1.0)
    r2 = (nx * jaw_taper) ** 2 + ny ** 2
    nz = np.sqrt(np.clip(1.0 - r2, 0.0, 1.0))
    lx, ly, lz = -0.32, -0.38, 0.86
    ll = math.sqrt(lx * lx + ly * ly + lz * lz)
    ndotl = np.clip((nx * lx + ny * ly + nz * lz) / ll, 0.0, 1.0)
    spec = (ndotl ** 5) * 0.42
    rgb = np.zeros((h, w, 4), dtype=np.uint8)
    for c in range(3):
        val = SKIN_SH[c] * (1.0 - ndotl) + SKIN_BASE[c] * ndotl + (SKIN_HI[c] - SKIN_BASE[c]) * spec
        rgb[:, :, c] = np.clip(val, 0, 255).astype(np.uint8)
    alpha = np.clip((1.0 - r2) * 18.0, 0.0, 1.0) * 255.0
    rgb[:, :, 3] = alpha.astype(np.uint8)
    return Image.fromarray(rgb, mode="RGBA")


def make_beard_mask(w: int = 316, h: int = 398):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = w / 2, h / 2
    for expand, alpha in ((0, 110), (-14, 155), (-26, 195)):
        d.chord([cx - 140 - expand * 0.15, cy + 16, cx + 140 + expand * 0.15, cy + 194],
                start=0, end=180, fill=(BEARD_COL[0], BEARD_COL[1], BEARD_COL[2], alpha))
    clear = Image.new("L", (w, h), 255)
    cd = ImageDraw.Draw(clear)
    cd.ellipse([cx - 112, cy + 28, cx + 112, cy + 144], fill=0)
    cd.ellipse([cx - 64, cy + 118, cx + 64, cy + 198], fill=235)
    cd.rounded_rectangle([cx - 48, cy + 72, cx + 48, cy + 92], radius=10, fill=220)
    clear = clear.filter(ImageFilter.GaussianBlur(radius=9))
    r, g, b, a = img.split()
    a_np = (np.array(a, dtype=np.float32) * (np.array(clear, dtype=np.float32) / 255.0)).astype(np.uint8)
    img.putalpha(Image.fromarray(a_np))
    return img


def make_shaded_torso(w: int = 680, h: int = 960):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx / w - 0.5) * 2.0
    ny = (yy / h - 0.5) * 2.0
    r2 = nx * nx + ny * ny
    nz = np.sqrt(np.clip(1.0 - r2, 0.0, 1.0))
    lx, ly, lz = -0.25, -0.55, 0.80
    ll = math.sqrt(lx * lx + ly * ly + lz * lz)
    ndotl = np.clip((nx * lx + ny * ly + nz * lz) / ll, 0.0, 1.0)
    rgb = np.zeros((h, w, 4), dtype=np.uint8)
    for c in range(3):
        val = MAROON_DARK[c] * (1.0 - ndotl) + MAROON[c] * ndotl + (MAROON_LIGHT[c] - MAROON[c]) * (ndotl ** 4) * 0.45
        rgb[:, :, c] = np.clip(val, 0, 255).astype(np.uint8)
    alpha = np.clip((1.0 - r2) * 18.0, 0.0, 1.0) * 255.0
    rgb[:, :, 3] = alpha.astype(np.uint8)
    return Image.fromarray(rgb, mode="RGBA")


def draw_hair(d: ImageDraw.ImageDraw, hx: float, hy: float, yaw: float):
    ox = hx - yaw * 8.0
    d.pieslice([ox - 166, hy - 238, ox + 166, hy - 44], start=178, end=362, fill=HAIR)
    d.rounded_rectangle([ox - 154, hy - 118, ox - 128, hy + 28], radius=12, fill=HAIR)
    d.rounded_rectangle([ox + 128, hy - 118, ox + 154, hy + 28], radius=12, fill=HAIR)
    tufts = [
        (-138, -206, 56, 44), (-96, -228, 66, 50), (-36, -238, 72, 54),
        (26, -234, 70, 52), (82, -218, 62, 46), (124, -192, 48, 38),
        (-102, -162, 54, 34), (-52, -158, 56, 36), (4, -162, 58, 34),
        (60, -166, 54, 32), (106, -154, 42, 28),
    ]
    for dx, dy, rx, ry in tufts:
        tx, ty = ox + dx, hy + dy
        d.ellipse([tx - rx, ty - ry, tx + rx, ty + ry], fill=HAIR)
    d.arc([ox - 112, hy - 224, ox + 78, hy - 116], start=205, end=318, fill=HAIR_HI, width=10)
    d.arc([ox - 48, hy - 232, ox + 114, hy - 134], start=210, end=310, fill=HAIR_HI, width=7)


def _draw_capsule(d: ImageDraw.ImageDraw, p0, p1, radius: float, fill, outline=None, outline_w: int = 3):
    """Draw a smooth angled rounded finger/thumb capsule from p0 to p1."""
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    L = max(1e-5, math.hypot(dx, dy))
    nx, ny = -dy / L, dx / L
    if outline:
        r_out = radius + outline_w
        poly_o = [
            (x0 + nx * r_out, y0 + ny * r_out),
            (x1 + nx * r_out, y1 + ny * r_out),
            (x1 - nx * r_out, y1 - ny * r_out),
            (x0 - nx * r_out, y0 - ny * r_out),
        ]
        d.polygon(poly_o, fill=outline)
        d.ellipse([x0 - r_out, y0 - r_out, x0 + r_out, y0 + r_out], fill=outline)
        d.ellipse([x1 - r_out, y1 - r_out, x1 + r_out, y1 + r_out], fill=outline)
    poly = [
        (x0 + nx * radius, y0 + ny * radius),
        (x1 + nx * radius, y1 + ny * radius),
        (x1 - nx * radius, y1 - ny * radius),
        (x0 - nx * radius, y0 - ny * radius),
    ]
    d.polygon(poly, fill=fill)
    d.ellipse([x0 - radius, y0 - radius, x0 + radius, y0 + radius], fill=fill)
    d.ellipse([x1 - radius, y1 - radius, x1 + radius, y1 + radius], fill=fill)


def draw_hand(d: ImageDraw.ImageDraw, x: float, y: float, size: float, side: int, raised: float, gesture: str = "point"):
    """Draw an unmistakable, phone-legible hand gesture.

    side = -1 for viewer's left hand (inner/thumb edge is +x, i.e., inward = -side).
    side = +1 for viewer's right hand (inner/thumb edge is -x, i.e., inward = -side).
    gesture:
      - "point": clear index finger on the thumb-side edge, tilted ~28 deg toward
                 the proof screen, with 3 curled knuckle bumps + thumb tucked across them.
      - "present": open-palm presenter gesture, palm angled up toward the screen.
      - "open": relaxed open welcoming palm (for talk & cta).
    """
    inward = -side  # +1 on left hand (points right/inward), -1 on right hand (points left/inward)

    if raised > 0.45 and gesture == "point":
        # Fist base (shifted slightly toward outer side so index finger sits on inner thumb edge)
        fw, fh = size * 0.72, size * 0.62
        d.rounded_rectangle([x - fw + 3, y - fh + 5, x + fw + 3, y + fh + 5],
                            radius=int(size * 0.34), fill=SKIN_SH)
        d.rounded_rectangle([x - fw, y - fh, x + fw, y + fh],
                            radius=int(size * 0.34), fill=SKIN_BASE, outline=SKIN_LINE, width=3)

        # Index finger on the INNER (thumb-side) edge, tilted 28 deg toward the proof screen
        ang = math.radians(28.0)
        ix0 = x + inward * size * 0.42
        iy0 = y - size * 0.32
        finger_len = size * 1.48
        ix1 = ix0 + inward * math.sin(ang) * finger_len
        iy1 = iy0 - math.cos(ang) * finger_len
        _draw_capsule(d, (ix0, iy0), (ix1, iy1), size * 0.21, SKIN_BASE, outline=SKIN_LINE, outline_w=3)
        # Subtle highlight along the pointing finger
        _draw_capsule(d, (ix0 - inward * 2, iy0 - 6), (ix1 - inward * 3, iy1 + 10), size * 0.08, SKIN_HI)

        # Three curled fingers as visible knuckle bumps across the front/outer side of the fist
        for k in range(3):
            kx = x + inward * (size * 0.02) + side * (k * size * 0.27)
            ky = y - size * 0.14 + k * size * 0.07
            kw, kh = size * 0.17, size * 0.25
            d.rounded_rectangle([kx - kw, ky - kh, kx + kw, ky + kh],
                                radius=int(kw), fill=SKIN_HI, outline=SKIN_LINE, width=3)
            # Curled finger crease shadow at bottom of each knuckle
            d.arc([kx - kw + 3, ky, kx + kw - 3, ky + kh - 2], start=15, end=165, fill=SKIN_SH, width=3)

        # Thumb clearly tucked horizontally/diagonally across the front of the curled fingers
        tx0 = x + inward * size * 0.62
        ty0 = y + size * 0.22
        tx1 = x + side * size * 0.34
        ty1 = y + size * 0.02
        _draw_capsule(d, (tx0, ty0), (tx1, ty1), size * 0.18, SKIN_BASE, outline=SKIN_LINE, outline_w=3)
        _draw_capsule(d, (tx0 - inward * 4, ty0 - 4), (tx1, ty1 - 3), size * 0.07, SKIN_HI)
        return

    if raised > 0.45 and gesture == "present":
        # Open-palm "presenting" hand angled upward toward the proof screen
        ang = math.radians(32.0)
        # Palm angled up-inward
        pw, ph = size * 0.72, size * 0.58
        d.ellipse([x - pw + 3, y - ph + 5, x + pw + 3, y + ph + 5], fill=SKIN_SH)
        d.ellipse([x - pw, y - ph, x + pw, y + ph], fill=SKIN_BASE, outline=SKIN_LINE, width=3)
        d.ellipse([x - pw * 0.55, y - ph * 0.55, x + pw * 0.45, y + ph * 0.35], fill=SKIN_HI)
        # Four neat presenting fingers together pointing up-inward toward screen
        for k, flen in enumerate((1.24, 1.36, 1.28, 1.06)):
            offset = (k - 1.5) * size * 0.26
            fx0 = x + offset * 0.65 * side
            fy0 = y - size * 0.18 + k * size * 0.05
            fx1 = fx0 + inward * math.sin(ang) * size * flen
            fy1 = fy0 - math.cos(ang) * size * flen
            _draw_capsule(d, (fx0, fy0), (fx1, fy1), size * 0.145, SKIN_BASE, outline=SKIN_LINE, outline_w=2)
        # Distinct thumb splayed gently on inner/lower edge
        tx0 = x + inward * size * 0.38
        ty0 = y + size * 0.24
        tx1 = x + inward * size * 1.12
        ty1 = y - size * 0.08
        _draw_capsule(d, (tx0, ty0), (tx1, ty1), size * 0.155, SKIN_BASE, outline=SKIN_LINE, outline_w=3)
        return

    # Relaxed open palm (talk & cta)
    palm_r = size * 0.62
    d.ellipse([x - palm_r + 3, y - palm_r + 5, x + palm_r + 3, y + palm_r + 5], fill=SKIN_SH)
    d.ellipse([x - palm_r, y - palm_r, x + palm_r, y + palm_r], fill=SKIN_BASE, outline=SKIN_LINE, width=3)
    d.ellipse([x - palm_r * 0.58, y - palm_r * 0.64, x + palm_r * 0.42, y + palm_r * 0.28], fill=SKIN_HI)
    for k in range(4):
        ang = math.radians(-22 + k * 14) * side
        fx0 = x + math.sin(ang) * size * 0.24
        fy0 = y - size * 0.16
        fx1 = x + math.sin(ang) * size * 0.96
        fy1 = y - math.cos(ang) * size * 1.02
        _draw_capsule(d, (fx0, fy0), (fx1, fy1), size * 0.135, SKIN_BASE, outline=SKIN_LINE, outline_w=2)
    _draw_capsule(d, (x + inward * size * 0.28, y + size * 0.12),
                  (x + inward * size * 0.78, y - size * 0.30), size * 0.15, SKIN_BASE, outline=SKIN_LINE, outline_w=2)


def load_shots_module(shots_path: pathlib.Path):
    spec = importlib.util.spec_from_file_location("reel_shots", str(shots_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load {shots_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_present_windows(reel: pathlib.Path, words_path: pathlib.Path, dur: float):
    """Build pose windows dynamically from reels/<name>/shots.py and audio/words_final.json."""
    shots_path = reel / "shots.py"
    if not shots_path.exists():
        print(f"error: missing {shots_path} (create shots.py before generating the avatar)", file=sys.stderr)
        sys.exit(1)

    words = [w for seg in json.loads(words_path.read_text(encoding="utf8")) for w in seg["words"]]
    toks = [norm(w["w"]) for w in words]
    shots_mod = load_shots_module(shots_path)
    shots = list(getattr(shots_mod, "SHOTS", []))
    if not shots:
        print(f"error: SHOTS is empty in {shots_path}", file=sys.stderr)
        sys.exit(1)

    # Resolve start times exactly as tools/reel_kit/build.py does
    timed = []
    pos = 0
    for idx, s in enumerate(shots):
        i = find_phrase(toks, s["at"], pos)
        if i < 0:
            print(f"warning: phrase not found in {words_path.name}: {s['at']!r} (using previous time)", file=sys.stderr)
            t = words[min(pos, len(words) - 1)]["s"]
        else:
            pos = i + 1
            t = 0.0 if idx == 0 else words[i]["s"]
        kind = s["kind"]
        layout = s.get("layout") or DEFAULT_LAYOUT.get(kind, "split")
        timed.append((t, kind, layout))

    # Map each shot to a presenter pose: (start, end, yaw, pl, pr, gesture)
    windows = []
    use_left = False  # alternates left and right hand across split proof shots
    for idx, (t, kind, layout) in enumerate(timed):
        end_t = timed[idx + 1][0] if idx + 1 < len(timed) else dur + 2.0

        if layout in ("pip", "full") or kind == "talk":
            windows.append((t, end_t, 0.0, 0.0, 0.0, "open"))
        elif kind == "cta":
            windows.append((t, end_t, 0.0, 0.85, 0.85, "open"))
        elif layout == "split" and kind in ("chat", "screen", "words", "list", "versus"):
            gesture = "present" if kind == "screen" else "point"
            if use_left:
                windows.append((t, end_t, 0.42, 0.95, 0.0, gesture))
            else:
                windows.append((t, end_t, -0.42, 0.0, 0.95, gesture))
            use_left = not use_left
        else:
            windows.append((t, end_t, 0.0, 0.0, 0.0, "open"))

    return windows


def smooth_pose(windows, t: float):
    for s, e, ty, tpl, tpr, gest in windows:
        if s <= t < e:
            return ty, tpl, tpr, gest
    return 0.0, 0.0, 0.0, "open"


def main():
    parser = argparse.ArgumentParser(description="Generate a 3D-shaded presenter avatar synced to voice_final.wav.")
    parser.add_argument("reel", help="Path to the reel folder, e.g. reels/ai-answers-honest-pages")
    args = parser.parse_args()

    reel = pathlib.Path(args.reel).resolve()
    wav = reel / "audio" / "voice_final.wav"
    words_path = reel / "audio" / "words_final.json"
    out = reel / "assets" / "avatar.mp4"

    if not wav.exists():
        print(f"error: missing {wav} — run tools/clean_cut.py first", file=sys.stderr)
        sys.exit(1)
    if not words_path.exists():
        print(f"error: missing {words_path} — run tools/transcribe.py and tools/clean_cut.py first", file=sys.stderr)
        sys.exit(1)

    out.parent.mkdir(parents=True, exist_ok=True)
    env, dur, total = read_wav_envelope(wav, FPS)
    windows = load_present_windows(reel, words_path, dur)
    bg = make_stage_background()

    head_sprite = make_shaded_head(316, 398)
    beard_sprite = make_beard_mask(316, 398)
    torso_sprite = make_shaded_torso(680, 960)

    print(f"Rendering 3D stage presenter: {total} frames ({dur:.2f}s @ {FPS}fps, {len(windows)} shot poses) -> {out}")
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(wav),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", str(out),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    yaw_cur = pl_cur = pr_cur = 0.0
    try:
        for i in range(total):
            t = i / FPS
            amp = float(env[i])
            ty, tpl, tpr, gest = smooth_pose(windows, t)
            yaw_cur += (ty - yaw_cur) * 0.16
            pl_cur += (tpl - pl_cur) * 0.18
            pr_cur += (tpr - pr_cur) * 0.18

            breath = math.sin(t * 2.2) * 5.0
            sway_x = math.sin(t * 0.9) * 8.0 + yaw_cur * 20.0
            nod = -amp * 8.5 + math.sin(t * 1.8) * 3.5

            img = bg.copy()
            d = ImageDraw.Draw(img)
            cx = W * 0.5 + sway_x
            head_y = 605 + breath + nod
            sh_y = 842 + breath * 0.55

            # Deep maroon overshirt/jacket torso
            img.paste(torso_sprite, (int(cx - 340), int(sh_y + 12)), torso_sprite)

            # Cream collared button-down shirt center
            d.polygon([
                (cx - 102, sh_y + 12), (cx + 102, sh_y + 12),
                (cx + 68, sh_y + 520), (cx - 68, sh_y + 520)
            ], fill=SHIRT_BASE)
            d.line([(cx, sh_y + 120), (cx, sh_y + 490)], fill=SHIRT_SH, width=4)
            d.polygon([(cx - 98, sh_y + 18), (cx - 24, sh_y + 128), (cx - 72, sh_y + 150)], fill=WHITE, outline=SHIRT_SH, width=3)
            d.polygon([(cx + 98, sh_y + 18), (cx + 24, sh_y + 128), (cx + 72, sh_y + 150)], fill=WHITE, outline=SHIRT_SH, width=3)
            d.ellipse([cx - 6, sh_y + 215, cx + 6, sh_y + 227], fill=SHIRT_SH)
            d.ellipse([cx - 6, sh_y + 295, cx + 6, sh_y + 307], fill=SHIRT_SH)

            # Neck
            neck_x = cx + yaw_cur * 8
            d.rounded_rectangle([neck_x - 62, head_y + 152, neck_x + 62, sh_y + 104], radius=34, fill=SKIN_SH)
            d.rectangle([neck_x - 48, head_y + 152, neck_x + 38, sh_y + 72], fill=SKIN_BASE)

            # Ears
            hx = cx + yaw_cur * 18
            hy = head_y
            le_x = hx - 156 + max(0, yaw_cur) * 24
            re_x = hx + 156 + min(0, yaw_cur) * 24
            d.ellipse([le_x - 26, hy - 14, le_x + 26, hy + 68], fill=SKIN_SH)
            d.ellipse([re_x - 26, hy - 14, re_x + 26, hy + 68], fill=SKIN_SH)

            # 3D shaded head + soft contoured beard
            img.paste(head_sprite, (int(hx - 158), int(hy - 199)), head_sprite)
            fx = hx + yaw_cur * 42.0
            bx = int(hx - 158 + yaw_cur * 26.0)
            img.paste(beard_sprite, (bx, int(hy - 199)), beard_sprite)

            # Textured hair
            draw_hair(d, hx, hy, yaw_cur)

            # Eyebrows
            bl = amp * 12.0
            d.line([fx - 104, hy - 58 - bl, fx - 30, hy - 66 - bl * 1.1], fill=HAIR, width=13)
            d.line([fx + 30, hy - 66 - bl * 1.1, fx + 104, hy - 58 - bl], fill=HAIR, width=13)

            # Eyes: dead-center on talk shots, gaze up on split proof shots
            blink = 3.16 < (t % 3.5) < 3.29
            if blink:
                d.line([fx - 92, hy - 18, fx - 38, hy - 18], fill=HAIR, width=7)
                d.line([fx + 38, hy - 18, fx + 92, hy - 18], fill=HAIR, width=7)
            else:
                gaze_x = yaw_cur * 10.0
                gaze_y = -6.0 * max(pl_cur, pr_cur)
                for ex in (fx - 64, fx + 64):
                    d.ellipse([ex - 25, hy - 40, ex + 25, hy + 4], fill=WHITE)
                    d.ellipse([ex - 13 + gaze_x, hy - 30 + gaze_y, ex + 13 + gaze_x, hy - 4 + gaze_y], fill=(28, 18, 16))
                    d.ellipse([ex - 5 + gaze_x, hy - 26 + gaze_y, ex + 3 + gaze_x, hy - 18 + gaze_y], fill=WHITE)

            # Sleek modern dark rectangular glasses
            gl_col = (28, 16, 18)
            d.rounded_rectangle([fx - 114, hy - 50, fx - 14, hy + 16], radius=16, outline=gl_col, width=8)
            d.rounded_rectangle([fx + 14, hy - 50, fx + 114, hy + 16], radius=16, outline=gl_col, width=8)
            d.line([fx - 14, hy - 20, fx + 14, hy - 20], fill=gl_col, width=8)
            d.line([fx - 98, hy - 38, fx - 68, hy - 38], fill=WHITE, width=3)
            d.line([fx + 30, hy - 38, fx + 60, hy - 38], fill=WHITE, width=3)

            # Nose bridge
            d.line([fx + 1, hy - 12, fx + 1 + yaw_cur * 6, hy + 38], fill=SKIN_HI, width=8)
            d.arc([fx - 18, hy + 10, fx + 18, hy + 54], start=35, end=145, fill=SKIN_SH, width=5)

            # Audio-reactive mouth
            my = hy + 106
            if amp < 0.08:
                d.arc([fx - 38, my - 16, fx + 38, my + 20], start=15, end=165, fill=WHITE, width=7)
            elif amp < 0.30:
                oh = int(12 + amp * 42)
                d.rounded_rectangle([fx - 34, my - 4, fx + 34, my + oh], radius=14, fill=MOUTH_IN)
                d.rounded_rectangle([fx - 24, my - 1, fx + 24, my + 7], radius=4, fill=WHITE)
            else:
                oh = int(18 + amp * 50)
                ow = int(36 + amp * 14)
                d.rounded_rectangle([fx - ow, my - 6, fx + ow, my + oh], radius=22, fill=MOUTH_IN)
                d.rounded_rectangle([fx - ow + 8, my - 3, fx + ow - 8, my + 10], radius=5, fill=WHITE)
                d.ellipse([fx - 18, my + oh - 20, fx + 18, my + oh - 1], fill=TONGUE)

            # Articulated arms & hands
            l_sh = (cx - 290, sh_y + 120)
            l_el = (cx - 390, sh_y + 390 - pl_cur * 160 + math.sin(t * 3.1) * 14 * (0.4 + amp))
            l_hand = (
                cx - 330 - pl_cur * 60 + math.sin(t * 2.4) * 20,
                sh_y + 290 - pl_cur * 405 + math.cos(t * 3.3) * 15 * (0.35 + amp),
            )
            d.line([l_sh, l_el], fill=MAROON_DARK, width=82)
            d.line([l_el, l_hand], fill=MAROON, width=70)
            d.ellipse([l_el[0] - 41, l_el[1] - 41, l_el[0] + 41, l_el[1] + 41], fill=MAROON_DARK)
            draw_hand(d, l_hand[0], l_hand[1], 48, side=-1, raised=pl_cur, gesture=gest)

            r_sh = (cx + 290, sh_y + 120)
            r_el = (cx + 390, sh_y + 390 - pr_cur * 160 + math.cos(t * 2.8) * 14 * (0.4 + amp))
            r_hand = (
                cx + 330 + pr_cur * 60 + math.cos(t * 2.2) * 20,
                sh_y + 290 - pr_cur * 405 + math.sin(t * 3.1) * 15 * (0.35 + amp),
            )
            d.line([r_sh, r_el], fill=MAROON_DARK, width=82)
            d.line([r_el, r_hand], fill=MAROON, width=70)
            d.ellipse([r_el[0] - 41, r_el[1] - 41, r_el[0] + 41, r_el[1] + 41], fill=MAROON_DARK)
            draw_hand(d, r_hand[0], r_hand[1], 48, side=1, raised=pr_cur, gesture=gest)

            proc.stdin.write(img.tobytes())
    finally:
        proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg exited with {rc}")
    print(f"done: {out}")


if __name__ == "__main__":
    main()
