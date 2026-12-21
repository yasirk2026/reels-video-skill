# Shared audio helpers for the reel tools. Needs FFmpeg on PATH and numpy.
# Rule for every tool here: the voice's pitch and tone are never changed. Only cuts, plain volume (gain) and the
# approved pitch-preserving 1.3x pace in clean_cut.py.
import json, pathlib, re, subprocess
import numpy as np


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]).stdout.strip()
    return float(out) if out else 0.0


def decode(path, rate=16000):
    """Mono float32 samples at `rate` (for analysis only, never written back)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(rate), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def loudness(path):
    """Integrated loudness (LUFS), true peak (dBTP), LRA and threshold, measured by FFmpeg's loudnorm."""
    err = run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json",
               "-f", "null", "-"]).stderr
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", err, re.S)
    if not m:
        raise SystemExit(f"could not measure loudness of {path}")
    d = json.loads(m.group(0))
    return {k: float(d[k]) for k in ("input_i", "input_tp", "input_lra", "input_thresh")}


def gain_to(path, target_lufs, peak_ceiling=-1.5):
    """Plain gain (dB) that brings `path` to target_lufs, lowered if it would push the true peak over the ceiling."""
    m = loudness(path)
    g = target_lufs - m["input_i"]
    if m["input_tp"] + g > peak_ceiling:
        g = peak_ceiling - m["input_tp"]
    return g, m


def frames_db(x, rate, hop=0.01, win=0.02):
    """Level in dBFS per 10 ms frame (20 ms window)."""
    h, w = int(rate * hop), int(rate * win)
    n = max(1, (len(x) - w) // h + 1)
    idx = np.arange(w)[None, :] + h * np.arange(n)[:, None]
    idx = np.clip(idx, 0, len(x) - 1)
    rms = np.sqrt(np.mean(x[idx] ** 2, axis=1) + 1e-12)
    return 20 * np.log10(rms + 1e-12)


def load_words(path):
    data = json.loads(pathlib.Path(path).read_text(encoding="utf8"))
    return data, [w for seg in data for w in seg["words"]]


def ffmpeg_script(inputs, script, rest):
    """Run FFmpeg with a filter graph read from a file. FFmpeg 7+ spells it -/filter_complex, older -filter_complex_script."""
    base = ["ffmpeg", "-v", "error", "-y"] + inputs
    r = run(base + ["-/filter_complex", str(script)] + rest)
    if r.returncode != 0:
        r = run(base + ["-filter_complex_script", str(script)] + rest)
    if r.returncode != 0:
        raise SystemExit("ffmpeg failed:\n" + r.stderr[-1500:])
