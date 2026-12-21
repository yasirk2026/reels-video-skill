# Put subtle background music under the voice and make the reel's final soundtrack.
# usage: python tools/mix_music.py reels/<name> music/<track>.mp3 [--under 20] [--duck 5] [--start 0]
#                                  [--fade-in 1.5] [--fade-out 2.5] [--tail 1.0] [--target -14]
#        python tools/mix_music.py reels/<name> --none        (no music: only brings the voice to -14 LUFS)
#   reads  audio/voice_final.wav (from clean_cut.py)
#   writes audio/soundtrack.wav (48 kHz stereo, about -14 LUFS for Instagram) + audio/mix_report.txt
#
# --under  dB the music sits under the voice while you talk. 20 is a good start for talking SEO reels.
#          22-26 for dense explaining, 16-18 for a slow, emotional moment. Higher = quieter music.
# --duck   extra dB the music rises in your pauses and drops back when you talk (default 5; 0 = flat bed)
# --start  second of the track to start from (skip a slow intro)
#
# The voice is never changed: no pitch shift, no EQ, no compression. The music is looped or trimmed to fit,
# faded in and out, and its volume follows your speech. At the end one plain volume change and a peak limiter
# (it only touches the loudest peaks) bring the whole mix to Instagram's usual level.
import argparse, pathlib, subprocess, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from audio_common import decode, frames_db, gain_to, loudness

ap = argparse.ArgumentParser()
ap.add_argument("reel"); ap.add_argument("music", nargs="?"); ap.add_argument("--none", action="store_true")
ap.add_argument("--under", type=float, default=20); ap.add_argument("--duck", type=float, default=5)
ap.add_argument("--start", type=float, default=0); ap.add_argument("--fade-in", type=float, default=1.5)
ap.add_argument("--fade-out", type=float, default=2.5); ap.add_argument("--tail", type=float, default=1.0)
ap.add_argument("--target", type=float, default=-14)
a = ap.parse_args()
R = pathlib.Path(a.reel); A = R / "audio"; voice = A / "voice_final.wav"
if not voice.exists(): raise SystemExit(f"no {voice}: run tools/clean_cut.py first")
if not a.none and not a.music: raise SystemExit("give a music file, or --none for voice only")
SR = 48000; LIM = 10 ** (-1.5 / 20)

def write(arr, path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", str(path)],
                   input=np.ascontiguousarray(arr, np.float32).tobytes(), check=True)

v = decode(voice, SR)
n = len(v) + int(a.tail * SR)
v = np.pad(v, (0, n - len(v)))
mix = np.stack([v, v], 1)
report = []
if not a.none:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a.start), "-i", a.music, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    m = np.frombuffer(raw, np.float32).reshape(-1, 2)
    if len(m) < SR: raise SystemExit("music file is shorter than a second or could not be read")
    loops = int(np.ceil(n / len(m)))
    if loops > 1:   # loop with a 1 s crossfade so the join isn't heard
        xf = min(SR, len(m) // 4); r = np.linspace(0, 1, xf)[:, None]; out = m.copy()
        for _ in range(loops - 1):
            out = np.concatenate([out[:-xf], out[-xf:] * (1 - r) + m[:xf] * r, m[xf:]])
        m = out
        report.append(f"music looped to fit ({loops}x, crossfaded)")
    m = m[:n].copy()
    # speech activity from the voice itself (10 ms frames), short gaps filled so the music doesn't pump between words
    db = frames_db(v, SR); loud = np.percentile(db, 95); talk = (db > max(-50, loud - 30)).astype(float)
    k = 60   # fill gaps up to 0.6 s
    idx = np.where(talk > 0)[0]
    for p, q in zip(idx, idx[1:]):
        if 1 < q - p <= k: talk[p:q] = 1
    env = np.zeros_like(talk); g = 0.0
    for i, s in enumerate(talk):   # quick dip (~60 ms) when you start, slow rise (~500 ms) in pauses
        g += (s - g) * (0.16 if s > g else 0.02); env[i] = g
    # music gain: under the voice by `under` dB while talking, `duck` dB louder in pauses
    vl = loudness(voice)["input_i"]
    tmp = A / "_music_probe.wav"; write(m, tmp); ml = loudness(tmp)["input_i"]; tmp.unlink()
    base = (vl - a.under + a.duck) - ml
    gain_db = base - a.duck * env
    gs = np.interp(np.arange(n) / SR, np.arange(len(gain_db)) * 0.01, gain_db)
    m *= (10 ** (gs / 20))[:, None]
    sp = np.repeat(talk > 0, SR // 100)[:n]; sp = np.pad(sp, (0, n - len(sp)))
    under = lambda: 20 * np.log10(np.sqrt(np.mean(v[sp] ** 2) + 1e-12) / np.sqrt(np.mean(m[sp] ** 2) + 1e-12))
    if sp.any(): m *= 10 ** ((under() - a.under) / 20)    # calibrate to what you asked for, measured on this voice
    fi, fo = int(a.fade_in * SR), int(a.fade_out * SR)
    m[:fi] *= np.linspace(0, 1, fi)[:, None]; m[-fo:] *= np.linspace(1, 0, fo)[:, None]
    mix = mix + m
    # measure how far under the voice the music really sits while talking
    if sp.any():
        report.append(f"music sits {under():.1f} dB under your voice while you talk "
                      f"(asked for {a.under:g}), rising {a.duck:g} dB in pauses")
    report.append(f"music: {pathlib.Path(a.music).name}, from {a.start:g}s, fade in {a.fade_in:g}s, fade out {a.fade_out:g}s")
else:
    report.append("no music: voice only")
tmp = A / "_mix_tmp.wav"; write(mix, tmp)
g, _ = gain_to(tmp, a.target, peak_ceiling=0)       # plain gain to the target, then a limiter catches peaks
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af",
                f"volume={g:.2f}dB,alimiter=limit={LIM:.3f}:attack=5:release=60:level=false",
                "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(A / "soundtrack.wav")], check=True)
tmp.unlink()
fin = loudness(A / "soundtrack.wav")
report.append(f"soundtrack.wav: {fin['input_i']:.1f} LUFS (target {a.target:g}), true peak {fin['input_tp']:.1f} dBTP, "
              f"{n / SR:.1f}s")
(A / "mix_report.txt").write_text("\n".join(report) + "\n", encoding="utf8")
print("\n".join(report))
