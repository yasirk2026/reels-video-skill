"""Generate a 3D-shaded stage presenter avatar video (1080x1920 @ 30fps) driven by
audio/voice_final.wav (at the approved 1.3x pace set in clean_cut.py) and timed
dynamically from reels/<name>/shots.py + audio/words_final.json.

Usage:
    python tools/make_3d_avatar.py reels/<name>

Look & motion:
- Scaled head group (HEAD_SCALE = 1.14) so shoulders (~700px) stay ~2x head width (~360px)
- Solid swept-forward dark hair silhouette with curved highlight strands & forehead shadow
- Short tapered sideburns tucked behind visible ears, warm dark-brown contoured beard
- 3D-shaded maroon jacket with real shoulders, open front over the cream shirt, running off the
  bottom edge of the frame (presenter framed from the waist up, like a creator on camera)
- Shoulder-anchored tapered sleeves with soft Gaussian-blurred inner shadows & cream cuffs
- Tapered neck with soft under-jaw shadow into a cream collared shirt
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
HEAD_SCALE = 1.14  # Scales entire head group (+14%) while keeping shoulders ~2x head width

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
HAIR_HI = (78, 56, 48)
BEARD_COL = (36, 23, 18)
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


def make_shaded_head(scale: float = HEAD_SCALE):
    w = int(round(316 * scale))
    h = int(round(398 * scale))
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
    return Image.fromarray(rgb, mode="RGBA"), (alpha > 10).astype(np.uint8)


def make_beard_mask(head_mask: np.ndarray, scale: float = HEAD_SCALE):
    """Warm dark-brown beard/stubble starting softly at sideburns, following the jaw,
    with a clear skin gap between mustache and mouth.
    """
    h, w = head_mask.shape
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    cx, cy = w / 2.0, h / 2.0
    s = scale

    md.chord([cx - 146 * s, cy - 8 * s, cx + 146 * s, cy + 196 * s], start=0, end=180, fill=145)
    md.chord([cx - 134 * s, cy + 48 * s, cx + 134 * s, cy + 196 * s], start=0, end=180, fill=175)
    md.ellipse([cx - 108 * s, cy + 4 * s, cx + 108 * s, cy + 142 * s], fill=0)
    md.ellipse([cx - 56 * s, cy + 84 * s, cx + 56 * s, cy + 142 * s], fill=0)
    md.rounded_rectangle([cx - 46 * s, cy + 68 * s, cx + 46 * s, cy + 84 * s], radius=int(round(8 * s)), fill=165)

    mask = mask.filter(ImageFilter.GaussianBlur(radius=7 * s))
    m_np = np.array(mask, dtype=np.float32) * head_mask.astype(np.float32)
    rgb = np.zeros((h, w, 4), dtype=np.uint8)
    rgb[:, :, 0] = BEARD_COL[0]
    rgb[:, :, 1] = BEARD_COL[1]
    rgb[:, :, 2] = BEARD_COL[2]
    rgb[:, :, 3] = np.clip(m_np, 0, 255).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGBA")


def _quad_bezier(p0, p1, p2, steps: int = 16):
    pts = []
    for k in range(steps + 1):
        u = k / steps
        v = 1.0 - u
        x = v * v * p0[0] + 2 * v * u * p1[0] + u * u * p2[0]
        y = v * v * p0[1] + 2 * v * u * p1[1] + u * u * p2[1]
        pts.append((x, y))
    return pts


def make_shaded_torso(w: int = 760, h: int = 1140):
    """Hip-length 3D-shaded maroon jacket (~650px below the shoulders, ~700px wide at shoulders
    so shoulders stay ~2x head width) with a gently rounded hem and slight open front showing
    the cream shirt below the last button.
    """
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    cx = w / 2.0

    # Shoulders at y ~ 95, hem ending at y ~ 745 (~650 px below shoulders)
    shoulder_half = 350.0  # 700 px wide (~2x 360px head width)
    hip_half = 294.0
    # Presenter framing: the jacket runs off the bottom edge of the frame (like a creator filmed
    # from the waist up), so the hem sits below the sprite and the open front runs to the bottom.
    hem_y = h + 60.0
    open_y = h + 30.0

    # Build smooth rounded-hem silhouette with open front notch
    hem_right = _quad_bezier((cx + hip_half, hem_y - 46), (cx + hip_half - 10, hem_y), (cx + hip_half - 78, hem_y), 10)
    hem_right_in = _quad_bezier((cx + hip_half - 78, hem_y), (cx + 110, hem_y), (cx + 70, open_y), 10)
    hem_left_out = _quad_bezier((cx - 70, open_y), (cx - 110, hem_y), (cx - hip_half + 78, hem_y), 10)
    hem_left = _quad_bezier((cx - hip_half + 78, hem_y), (cx - hip_half + 10, hem_y), (cx - hip_half, hem_y - 46), 10)

    poly = [
        (cx - 122, 22),
        (cx + 122, 22),
        (cx + 282, 66),
        (cx + shoulder_half, 144),
    ] + hem_right + hem_right_in[1:] + [(cx + 64, 595), (cx - 64, 595)] + hem_left_out + hem_left[1:] + [
        (cx - shoulder_half, 144),
        (cx - 282, 66),
    ]
    md.polygon(poly, fill=255)
    # Round the shoulder corners smoothly
    md.ellipse([cx - shoulder_half, 64, cx - shoulder_half + 158, 222], fill=255)
    md.ellipse([cx + shoulder_half - 158, 64, cx + shoulder_half, 222], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=2.5))

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - cx) / 360.0
    ny = (yy - 260.0) / 520.0
    nz = np.sqrt(np.clip(1.0 - np.clip(nx * nx * 0.70 + ny * ny * 0.28, 0.0, 0.98), 0.02, 1.0))
    lx, ly, lz = -0.35, -0.45, 0.82
    ll = math.sqrt(lx * lx + ly * ly + lz * lz)
    ndotl = np.clip((nx * lx + ny * ly + nz * lz) / ll, 0.0, 1.0)
    spec = (ndotl ** 4) * 0.42

    rgb = np.zeros((h, w, 4), dtype=np.uint8)
    for c in range(3):
        val = MAROON_DARK[c] * (1.0 - ndotl) + MAROON[c] * ndotl + (MAROON_LIGHT[c] - MAROON[c]) * spec
        rgb[:, :, c] = np.clip(val, 0, 255).astype(np.uint8)
    rgb[:, :, 3] = np.array(mask, dtype=np.uint8)
    return Image.fromarray(rgb, mode="RGBA")


def make_fringe_shadow(scale: float = HEAD_SCALE):
    sw = int(round(300 * scale))
    sh = int(round(72 * scale))
    layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    sd = ImageDraw.Draw(layer)
    s = scale
    sd.polygon([
        (16 * s, 42 * s), (72 * s, 60 * s), (132 * s, 62 * s),
        (202 * s, 56 * s), (274 * s, 46 * s), (282 * s, 18 * s), (16 * s, 18 * s)
    ], fill=(88, 52, 38, 68))
    return layer.filter(ImageFilter.GaussianBlur(radius=6 * s))


def draw_hair(img: Image.Image, d: ImageDraw.ImageDraw, hx: float, hy: float, yaw: float,
              fringe_shadow: Image.Image, scale: float = HEAD_SCALE):
    s = scale
    ox = hx - yaw * 6.0 * s
    img.paste(fringe_shadow, (int(ox - 150 * s), int(hy - 162 * s)), fringe_shadow)

    crown_left = _quad_bezier((ox - 148 * s, hy - 58 * s), (ox - 166 * s, hy - 188 * s), (ox - 106 * s, hy - 216 * s), 12)
    crown_top = _quad_bezier((ox - 106 * s, hy - 216 * s), (ox - 4 * s, hy - 232 * s), (ox + 108 * s, hy - 214 * s), 14)
    crown_right = _quad_bezier((ox + 108 * s, hy - 214 * s), (ox + 166 * s, hy - 186 * s), (ox + 148 * s, hy - 58 * s), 12)

    fringe = [
        (ox + 140 * s, hy - 36 * s), (ox + 128 * s, hy - 86 * s), (ox + 114 * s, hy - 128 * s),
        (ox + 84 * s, hy - 116 * s), (ox + 66 * s, hy - 132 * s), (ox + 34 * s, hy - 110 * s),
        (ox + 8 * s, hy - 130 * s), (ox - 26 * s, hy - 108 * s), (ox - 54 * s, hy - 128 * s),
        (ox - 88 * s, hy - 112 * s), (ox - 118 * s, hy - 126 * s), (ox - 130 * s, hy - 84 * s),
        (ox - 140 * s, hy - 36 * s),
    ]
    d.polygon(crown_left + crown_top[1:] + crown_right[1:] + fringe, fill=HAIR)

    strands = [
        ((-118, -196), (-42, -212), (44, -198)), ((-92, -206), (-12, -218), (78, -202)),
        ((-54, -212), (24, -218), (108, -192)), ((-126, -178), (-56, -196), (22, -182)),
        ((-104, -184), (-22, -198), (64, -180)), ((-66, -190), (18, -196), (98, -174)),
        ((-22, -194), (56, -192), (124, -162)), ((-132, -158), (-74, -174), (-10, -156)),
        ((-106, -164), (-34, -176), (42, -154)), ((-60, -168), (18, -174), (88, -150)),
        ((-12, -170), (58, -168), (122, -142)), ((-124, -138), (-90, -148), (-54, -126)),
        ((-78, -144), (-44, -150), (-14, -124)), ((20, -148), (58, -148), (94, -126)),
    ]
    w_strand = max(3, int(round(4 * s)))
    for (p0, p1, p2) in strands:
        pts = _quad_bezier(
            (ox + p0[0] * s, hy + p0[1] * s),
            (ox + p1[0] * s, hy + p1[1] * s),
            (ox + p2[0] * s, hy + p2[1] * s),
            10,
        )
        d.line(pts, fill=HAIR_HI, width=w_strand, joint="curve")


def draw_sideburns(d: ImageDraw.ImageDraw, hx: float, hy: float, yaw: float, scale: float = HEAD_SCALE):
    s = scale
    ox = hx - yaw * 6.0 * s
    d.polygon([
        (ox - 148 * s, hy - 54 * s), (ox - 130 * s, hy - 54 * s),
        (ox - 133 * s, hy + 24 * s), (ox - 144 * s, hy + 20 * s),
    ], fill=BEARD_COL)
    d.polygon([
        (ox + 130 * s, hy - 54 * s), (ox + 148 * s, hy - 54 * s),
        (ox + 144 * s, hy + 20 * s), (ox + 133 * s, hy + 24 * s),
    ], fill=BEARD_COL)


def _draw_capsule(d: ImageDraw.ImageDraw, p0, p1, radius: float, fill, outline=None, outline_w: int = 3):
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    L = max(1e-5, math.hypot(dx, dy))
    nx, ny = -dy / L, dx / L
    if outline:
        r_out = radius + outline_w
        poly_o = [
            (x0 + nx * r_out, y0 + ny * r_out), (x1 + nx * r_out, y1 + ny * r_out),
            (x1 - nx * r_out, y1 - ny * r_out), (x0 - nx * r_out, y0 - ny * r_out),
        ]
        d.polygon(poly_o, fill=outline)
        d.ellipse([x0 - r_out, y0 - r_out, x0 + r_out, y0 + r_out], fill=outline)
        d.ellipse([x1 - r_out, y1 - r_out, x1 + r_out, y1 + r_out], fill=outline)
    poly = [
        (x0 + nx * radius, y0 + ny * radius), (x1 + nx * radius, y1 + ny * radius),
        (x1 - nx * radius, y1 - ny * radius), (x0 - nx * radius, y0 - ny * radius),
    ]
    d.polygon(poly, fill=fill)
    d.ellipse([x0 - radius, y0 - radius, x0 + radius, y0 + radius], fill=fill)
    d.ellipse([x1 - radius, y1 - radius, x1 + radius, y1 + radius], fill=fill)


def _draw_tapered_segment(img: Image.Image, d: ImageDraw.ImageDraw, p0, p1, r0: float, r1: float,
                          fill, inner_dark, side: int):
    """Draw a tapered jacket sleeve segment with a soft Gaussian-blurred inner shadow
    (45% opacity, radius 7) composited strictly inside the sleeve silhouette.
    """
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    L = max(1e-5, math.hypot(dx, dy))
    nx, ny = -dy / L, dx / L

    # Base maroon tapered sleeve
    poly = [
        (x0 + nx * r0, y0 + ny * r0), (x1 + nx * r1, y1 + ny * r1),
        (x1 - nx * r1, y1 - ny * r1), (x0 - nx * r0, y0 - ny * r0),
    ]
    d.polygon(poly, fill=fill)
    d.ellipse([x0 - r0, y0 - r0, x0 + r0, y0 + r0], fill=fill)
    d.ellipse([x1 - r1, y1 - r1, x1 + r1, y1 + r1], fill=fill)

    # Soft blurred inner shadow on a compact local bounding patch (fast per frame!)
    pad = int(max(r0, r1) + 18)
    bx0 = max(0, int(min(x0, x1) - pad))
    by0 = max(0, int(min(y0, y1) - pad))
    bx1 = min(W, int(max(x0, x1) + pad))
    by1 = min(H, int(max(y0, y1) + pad))
    pw, ph = bx1 - bx0, by1 - by0
    if pw <= 4 or ph <= 4:
        return

    # Local sleeve alpha mask so blurred shadow stays cleanly inside the sleeve
    lx0, ly0 = x0 - bx0, y0 - by0
    lx1, ly1 = x1 - bx0, y1 - by0
    smask = Image.new("L", (pw, ph), 0)
    smd = ImageDraw.Draw(smask)
    lpoly = [
        (lx0 + nx * r0, ly0 + ny * r0), (lx1 + nx * r1, ly1 + ny * r1),
        (lx1 - nx * r1, ly1 - ny * r1), (lx0 - nx * r0, ly0 - ny * r0),
    ]
    smd.polygon(lpoly, fill=255)
    smd.ellipse([lx0 - r0, ly0 - r0, lx0 + r0, ly0 + r0], fill=255)
    smd.ellipse([lx1 - r1, ly1 - r1, lx1 + r1, ly1 + r1], fill=255)

    # Draw shadow strip at ~45% opacity (alpha=115) and Gaussian-blur (radius=7)
    sh_layer = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    shd = ImageDraw.Draw(sh_layer)
    s_dir = -1.0 if (nx * side < 0) else 1.0
    ix0, iy0 = lx0 - nx * s_dir * r0 * 1.05, ly0 - ny * s_dir * r0 * 1.05
    ix1, iy1 = lx1 - nx * s_dir * r1 * 1.05, ly1 - ny * s_dir * r1 * 1.05
    mx0, my0 = lx0 - nx * s_dir * r0 * 0.18, ly0 - ny * s_dir * r0 * 0.18
    mx1, my1 = lx1 - nx * s_dir * r1 * 0.18, ly1 - ny * s_dir * r1 * 0.18
    shd.polygon([(ix0, iy0), (ix1, iy1), (mx1, my1), (mx0, my0)],
                fill=(inner_dark[0], inner_dark[1], inner_dark[2], 115))
    sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(radius=7))

    # Clip blurred shadow to sleeve silhouette and composite onto frame
    _, _, _, sa = sh_layer.split()
    clipped_a = Image.fromarray(
        ((np.array(sa, dtype=np.uint16) * np.array(smask, dtype=np.uint16)) // 255).astype(np.uint8)
    )
    sh_layer.putalpha(clipped_a)
    img.paste(sh_layer, (bx0, by0), sh_layer)


def draw_arm_and_hand(img: Image.Image, d: ImageDraw.ImageDraw, sh, el, hand, side: int, raised: float, gesture: str):
    _draw_tapered_segment(img, d, sh, el, r0=54, r1=44, fill=MAROON, inner_dark=MAROON_DARK, side=side)
    _draw_tapered_segment(img, d, el, hand, r0=44, r1=33, fill=MAROON, inner_dark=MAROON_DARK, side=side)

    dx, dy = hand[0] - el[0], hand[1] - el[1]
    L = max(1e-5, math.hypot(dx, dy))
    ux, uy = dx / L, dy / L
    cuff_p0 = (hand[0] - ux * 36, hand[1] - uy * 36)
    cuff_p1 = (hand[0] - ux * 16, hand[1] - uy * 16)
    _draw_capsule(d, cuff_p0, cuff_p1, 29, SHIRT_BASE, outline=SHIRT_SH, outline_w=2)

    draw_hand(d, hand[0], hand[1], 48, side=side, raised=raised, gesture=gesture)


def draw_hand(d: ImageDraw.ImageDraw, x: float, y: float, size: float, side: int, raised: float, gesture: str = "point"):
    inward = -side

    if raised > 0.45 and gesture == "point":
        fw, fh = size * 0.72, size * 0.62
        d.rounded_rectangle([x - fw + 3, y - fh + 5, x + fw + 3, y + fh + 5],
                            radius=int(size * 0.34), fill=SKIN_SH)
        d.rounded_rectangle([x - fw, y - fh, x + fw, y + fh],
                            radius=int(size * 0.34), fill=SKIN_BASE, outline=SKIN_LINE, width=3)

        ang = math.radians(28.0)
        ix0 = x + inward * size * 0.42
        iy0 = y - size * 0.32
        finger_len = size * 1.48
        ix1 = ix0 + inward * math.sin(ang) * finger_len
        iy1 = iy0 - math.cos(ang) * finger_len
        _draw_capsule(d, (ix0, iy0), (ix1, iy1), size * 0.21, SKIN_BASE, outline=SKIN_LINE, outline_w=3)
        _draw_capsule(d, (ix0 - inward * 2, iy0 - 6), (ix1 - inward * 3, iy1 + 10), size * 0.08, SKIN_HI)

        for k in range(3):
            kx = x + inward * (size * 0.02) + side * (k * size * 0.27)
            ky = y - size * 0.14 + k * size * 0.07
            kw, kh = size * 0.17, size * 0.25
            d.rounded_rectangle([kx - kw, ky - kh, kx + kw, ky + kh],
                                radius=int(kw), fill=SKIN_HI, outline=SKIN_LINE, width=3)
            d.arc([kx - kw + 3, ky, kx + kw - 3, ky + kh - 2], start=15, end=165, fill=SKIN_SH, width=3)

        tx0 = x + inward * size * 0.62
        ty0 = y + size * 0.22
        tx1 = x + side * size * 0.34
        ty1 = y + size * 0.02
        _draw_capsule(d, (tx0, ty0), (tx1, ty1), size * 0.18, SKIN_BASE, outline=SKIN_LINE, outline_w=3)
        _draw_capsule(d, (tx0 - inward * 4, ty0 - 4), (tx1, ty1 - 3), size * 0.07, SKIN_HI)
        return

    if raised > 0.45 and gesture == "present":
        ang = math.radians(32.0)
        pw, ph = size * 0.72, size * 0.58
        d.ellipse([x - pw + 3, y - ph + 5, x + pw + 3, y + ph + 5], fill=SKIN_SH)
        d.ellipse([x - pw, y - ph, x + pw, y + ph], fill=SKIN_BASE, outline=SKIN_LINE, width=3)
        d.ellipse([x - pw * 0.55, y - ph * 0.55, x + pw * 0.45, y + ph * 0.35], fill=SKIN_HI)
        for k, flen in enumerate((1.24, 1.36, 1.28, 1.06)):
            offset = (k - 1.5) * size * 0.26
            fx0 = x + offset * 0.65 * side
            fy0 = y - size * 0.18 + k * size * 0.05
            fx1 = fx0 + inward * math.sin(ang) * size * flen
            fy1 = fy0 - math.cos(ang) * size * flen
            _draw_capsule(d, (fx0, fy0), (fx1, fy1), size * 0.145, SKIN_BASE, outline=SKIN_LINE, outline_w=2)
        tx0 = x + inward * size * 0.38
        ty0 = y + size * 0.24
        tx1 = x + inward * size * 1.12
        ty1 = y - size * 0.08
        _draw_capsule(d, (tx0, ty0), (tx1, ty1), size * 0.155, SKIN_BASE, outline=SKIN_LINE, outline_w=3)
        return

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

    windows = []
    use_left = False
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

    s = HEAD_SCALE
    head_sprite, head_mask = make_shaded_head(s)
    hw, hh = head_sprite.size
    beard_sprite = make_beard_mask(head_mask, s)
    torso_sprite = make_shaded_torso(760, H - 852 + 80)  # tall enough to run off the frame bottom
    tw, th = torso_sprite.size
    fringe_shadow = make_fringe_shadow(s)

    print(f"Rendering 3D stage presenter: {total} frames ({dur:.2f}s @ {FPS}fps, {len(windows)} shot poses, HEAD_SCALE={s}) -> {out}")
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
            head_y = 606 + breath + nod
            sh_y = 852 + breath * 0.55

            # Shoulder-anchored arm coordinates (shoulder joints INSIDE the 700px-wide torso corners)
            l_sh = (cx - 290, sh_y + 132)
            l_el = (cx - 378, sh_y + 392 - pl_cur * 145 + math.sin(t * 3.1) * 14 * (0.4 + amp))
            l_hand = (
                cx - 348 - pl_cur * 48 + math.sin(t * 2.4) * 18,
                sh_y + 292 - pl_cur * 388 + math.cos(t * 3.3) * 14 * (0.35 + amp),
            )
            r_sh = (cx + 290, sh_y + 132)
            r_el = (cx + 378, sh_y + 392 - pr_cur * 145 + math.cos(t * 2.8) * 14 * (0.4 + amp))
            r_hand = (
                cx + 348 + pr_cur * 48 + math.cos(t * 2.2) * 18,
                sh_y + 292 - pr_cur * 388 + math.sin(t * 3.1) * 14 * (0.35 + amp),
            )

            # Resting arms drawn BEHIND the torso
            if pl_cur < 0.35:
                draw_arm_and_hand(img, d, l_sh, l_el, l_hand, side=-1, raised=pl_cur, gesture=gest)
            if pr_cur < 0.35:
                draw_arm_and_hand(img, d, r_sh, r_el, r_hand, side=1, raised=pr_cur, gesture=gest)

            # Cream collared button-down shirt (ends cleanly just under the open jacket hem!)
            shirt_bot = H + 20  # shirt runs off the bottom with the jacket
            d.polygon([
                (cx - 112, sh_y + 22), (cx + 112, sh_y + 22),
                (cx + 84, shirt_bot), (cx - 84, shirt_bot)
            ], fill=SHIRT_BASE, outline=SHIRT_SH, width=2)

            # Hip-length 3D-shaded maroon jacket over the shirt (slight open front at bottom hem)
            img.paste(torso_sprite, (int(cx - tw / 2), int(sh_y)), torso_sprite)

            # Shirt placket, collar flaps & buttons (above the open-front hem)
            d.polygon([
                (cx - 108, sh_y + 22), (cx + 108, sh_y + 22),
                (cx + 64, shirt_bot), (cx - 64, shirt_bot)
            ], fill=SHIRT_BASE)
            d.line([(cx, sh_y + 110), (cx, shirt_bot - 14)], fill=SHIRT_SH, width=4)
            d.polygon([(cx - 104, sh_y + 24), (cx - 22, sh_y + 124), (cx - 74, sh_y + 148)], fill=WHITE, outline=SHIRT_SH, width=3)
            d.polygon([(cx + 104, sh_y + 24), (cx + 22, sh_y + 124), (cx + 74, sh_y + 148)], fill=WHITE, outline=SHIRT_SH, width=3)
            for by in (205, 295, 385, 475, 565, 655, 745, 835, 925, 1015):
                d.ellipse([cx - 6, sh_y + by, cx + 6, sh_y + by + 12], fill=SHIRT_SH)

            # Shorter tapered neck into the collar + soft under-jaw shadow
            neck_x = cx + yaw_cur * 8 * s
            neck_top = head_y + 148 * s
            neck_bot = sh_y + 84
            d.polygon([
                (neck_x - 58, neck_top), (neck_x + 58, neck_top),
                (neck_x + 80, neck_bot), (neck_x - 80, neck_bot),
            ], fill=SKIN_SH)
            d.polygon([
                (neck_x - 48, neck_top), (neck_x + 38, neck_top),
                (neck_x + 58, neck_bot - 10), (neck_x - 58, neck_bot - 10),
            ], fill=SKIN_BASE)
            d.ellipse([neck_x - 70, head_y + 150 * s, neck_x + 70, head_y + 216 * s], fill=(138, 92, 68))

            # Subtle tapered sideburns drawn BEHIND ears so ears stay visible in front
            hx = cx + yaw_cur * 18 * s
            hy = head_y
            draw_sideburns(d, hx, hy, yaw_cur, s)

            # Ears (scaled by HEAD_SCALE)
            le_x = hx - 154 * s + max(0, yaw_cur) * 24 * s
            re_x = hx + 154 * s + min(0, yaw_cur) * 24 * s
            d.ellipse([le_x - 24 * s, hy - 14 * s, le_x + 24 * s, hy + 64 * s], fill=SKIN_SH)
            d.ellipse([le_x - 16 * s, hy - 6 * s, le_x + 16 * s, hy + 52 * s], fill=SKIN_BASE)
            d.ellipse([re_x - 24 * s, hy - 14 * s, re_x + 24 * s, hy + 64 * s], fill=SKIN_SH)
            d.ellipse([re_x - 16 * s, hy - 6 * s, re_x + 16 * s, hy + 52 * s], fill=SKIN_BASE)

            # 3D shaded head + warm dark-brown contoured beard
            img.paste(head_sprite, (int(hx - hw / 2), int(hy - hh / 2)), head_sprite)
            fx = hx + yaw_cur * 42.0 * s
            bx = int(hx - hw / 2 + yaw_cur * 26.0 * s)
            img.paste(beard_sprite, (bx, int(hy - hh / 2)), beard_sprite)

            # Solid swept-forward hair with curved strands & forehead shadow
            draw_hair(img, d, hx, hy, yaw_cur, fringe_shadow, s)

            # Eyebrows
            bl = amp * 12.0 * s
            bw = max(10, int(round(13 * s)))
            d.line([fx - 104 * s, hy - 58 * s - bl, fx - 30 * s, hy - 66 * s - bl * 1.1], fill=HAIR, width=bw)
            d.line([fx + 30 * s, hy - 66 * s - bl * 1.1, fx + 104 * s, hy - 58 * s - bl], fill=HAIR, width=bw)

            # Eyes: dead-center on talk shots, gaze up on split proof shots
            blink = 3.16 < (t % 3.5) < 3.29
            if blink:
                d.line([fx - 92 * s, hy - 18 * s, fx - 38 * s, hy - 18 * s], fill=HAIR, width=int(round(7 * s)))
                d.line([fx + 38 * s, hy - 18 * s, fx + 92 * s, hy - 18 * s], fill=HAIR, width=int(round(7 * s)))
            else:
                gaze_x = yaw_cur * 10.0 * s
                gaze_y = -6.0 * max(pl_cur, pr_cur) * s
                for ex in (fx - 64 * s, fx + 64 * s):
                    d.ellipse([ex - 25 * s, hy - 40 * s, ex + 25 * s, hy + 4 * s], fill=WHITE)
                    d.ellipse([ex - 13 * s + gaze_x, hy - 30 * s + gaze_y, ex + 13 * s + gaze_x, hy - 4 * s + gaze_y], fill=(28, 18, 16))
                    d.ellipse([ex - 5 * s + gaze_x, hy - 26 * s + gaze_y, ex + 3 * s + gaze_x, hy - 18 * s + gaze_y], fill=WHITE)

            # Sleek modern dark rectangular glasses
            gl_col = (28, 16, 18)
            gw = max(7, int(round(8 * s)))
            d.rounded_rectangle([fx - 114 * s, hy - 50 * s, fx - 14 * s, hy + 16 * s], radius=int(round(16 * s)), outline=gl_col, width=gw)
            d.rounded_rectangle([fx + 14 * s, hy - 50 * s, fx + 114 * s, hy + 16 * s], radius=int(round(16 * s)), outline=gl_col, width=gw)
            d.line([fx - 14 * s, hy - 20 * s, fx + 14 * s, hy - 20 * s], fill=gl_col, width=gw)
            d.line([fx - 98 * s, hy - 38 * s, fx - 68 * s, hy - 38 * s], fill=WHITE, width=3)
            d.line([fx + 30 * s, hy - 38 * s, fx + 60 * s, hy - 38 * s], fill=WHITE, width=3)

            # Nose bridge
            d.line([fx + 1 * s, hy - 12 * s, fx + 1 * s + yaw_cur * 6 * s, hy + 38 * s], fill=SKIN_HI, width=int(round(8 * s)))
            d.arc([fx - 18 * s, hy + 10 * s, fx + 18 * s, hy + 54 * s], start=35, end=145, fill=SKIN_SH, width=int(round(5 * s)))

            # Audio-reactive mouth (clean skin gap below mustache)
            my = hy + 108 * s
            if amp < 0.08:
                d.arc([fx - 38 * s, my - 16 * s, fx + 38 * s, my + 20 * s], start=15, end=165, fill=WHITE, width=int(round(7 * s)))
            elif amp < 0.30:
                oh = int(round((12 + amp * 42) * s))
                d.rounded_rectangle([fx - 34 * s, my - 4 * s, fx + 34 * s, my + oh], radius=int(round(14 * s)), fill=MOUTH_IN)
                d.rounded_rectangle([fx - 24 * s, my - 1 * s, fx + 24 * s, my + 7 * s], radius=int(round(4 * s)), fill=WHITE)
            else:
                oh = int(round((18 + amp * 50) * s))
                ow = int(round((36 + amp * 14) * s))
                d.rounded_rectangle([fx - ow, my - 6 * s, fx + ow, my + oh], radius=int(round(22 * s)), fill=MOUTH_IN)
                d.rounded_rectangle([fx - ow + 8 * s, my - 3 * s, fx + ow - 8 * s, my + 10 * s], radius=int(round(5 * s)), fill=WHITE)
                d.ellipse([fx - 18 * s, my + oh - 20 * s, fx + 18 * s, my + oh - 1], fill=TONGUE)

            # Active pointing / presenting / CTA arms drawn IN FRONT of the torso
            if pl_cur >= 0.35:
                draw_arm_and_hand(img, d, l_sh, l_el, l_hand, side=-1, raised=pl_cur, gesture=gest)
            if pr_cur >= 0.35:
                draw_arm_and_hand(img, d, r_sh, r_el, r_hand, side=1, raised=pr_cur, gesture=gest)

            proc.stdin.write(img.tobytes())
    finally:
        proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg exited with {rc}")
    print(f"done: {out}")


if __name__ == "__main__":
    main()
