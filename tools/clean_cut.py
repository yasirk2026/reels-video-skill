# Cut filler sounds ("um", "uh", "erm", "hmm") and shorten long pauses, then even out the volume.
# The pause-shortening idea and the timestamp remapping come from ytb-edit-kit's tools/tighten.py by Mo (MIT);
# filler cutting, voiced-gap checks and plain-gain loudness are new here.
#
# usage: python tools/clean_cut.py reels/<name> [--keep 0.2] [--maxgap 0.3] [--speed 1.3] [--aggressive] [--repeats]
#   reads  audio/voice.wav + audio/words.json (from transcribe.py)
#   writes audio/voice_final.wav  (the voice to upload to the avatar tool and to mix)
#          audio/words_final.json (word timings on the new, shorter audio)
#          audio/cut_report.txt   (every cut and every spot to check by ear)
# --aggressive also cuts voiced sounds Whisper didn't write down between words (usually an "uh" it skipped)
# --repeats    also cuts a doubled word ("the the", "I I"), keeping the second one
# --cut 12.4-14.1 --cut 30-31.2   also cuts these spans (seconds in voice.wav): a fumbled first take, a cough
#
# --speed 1.3 (default, approved Dec 21) plays the voice 1.3x faster with FFmpeg's pitch-preserving atempo, so the
#            reel's pace suits Instagram; word times are divided by the same factor. --speed 1 keeps the real pace.
#
# The voice's pitch and tone are untouched: no pitch shift, EQ, compression or AI enhancement. Only cuts (with 10 ms
# fades so there are no clicks), the pitch-preserving pace above and one plain volume change to about -16 LUFS.
# The dead air before the first word is cut, so the hook starts on frame one. The music mix brings the reel to -14 LUFS.
import argparse, json, pathlib, re, subprocess, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from audio_common import decode, duration, ffmpeg_script, frames_db, gain_to, load_words

ap = argparse.ArgumentParser()
ap.add_argument("reel"); ap.add_argument("--keep", type=float, default=0.2); ap.add_argument("--maxgap", type=float, default=0.3)
ap.add_argument("--speed", type=float, default=1.3)
ap.add_argument("--aggressive", action="store_true"); ap.add_argument("--repeats", action="store_true")
ap.add_argument("--target", type=float, default=-16.0); ap.add_argument("--cut", action="append", default=[])
a = ap.parse_args()
R = pathlib.Path(a.reel); A = R / "audio"; src = A / "voice.wav"
if not src.exists():
    alt = sorted(A.glob("voice_raw.*"))
    if not alt: raise SystemExit(f"no {src}")
    src = alt[0]
data, words = load_words(A / "words.json")

FILLERS = {"um", "umm", "ummm", "uh", "uhh", "uhm", "er", "erm", "ah", "ahh", "hmm", "hm", "mm", "mmm", "eh"}
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())
RATE, HOP = 16000, 0.01
x = decode(src, RATE); db = frames_db(x, RATE, HOP); nf = len(db); dur = duration(src)
loud = float(np.percentile(db, 95))
SIL = max(-50.0, loud - 30)     # quieter than this = pause
VOI = loud - 22                 # louder than this = someone is making a sound
f = lambda t: int(max(0, min(nf - 1, round(t / HOP))))

filler = np.zeros(nf, bool); report = []
is_f = [norm(w["w"]) in FILLERS for w in words]
for i, w in enumerate(words):
    if not is_f[i]: continue
    lo = words[i - 1]["e"] - .02 if i else 0.0
    hi = words[i + 1]["s"] + .02 if i + 1 < len(words) else dur
    s, e = max(lo, w["s"] - .03), min(hi, w["e"] + .03)
    # snap each edge to the quietest frame nearby so the cut lands in the gap, not on a syllable
    s0, s1 = f(max(lo, s - .08)), f(min(e, s + .08)); e0, e1 = f(max(s, e - .08)), f(min(hi, e + .08))
    if s1 > s0: s = (s0 + int(np.argmin(db[s0:s1 + 1]))) * HOP
    if e1 > e0: e = (e0 + int(np.argmin(db[e0:e1 + 1]))) * HOP
    filler[f(s):f(e) + 1] = True
    report.append(f"{int(w['s'] // 60)}:{w['s'] % 60:05.2f}  cut filler '{w['w']}' ({e - s:.2f}s)")

# voiced sounds between two real words that Whisper didn't write down (often a skipped "uh")
real = [w for i, w in enumerate(words) if not is_f[i]]
flags = []
for p, q in zip(real, real[1:]):
    if q["s"] - p["e"] < .3: continue
    seg = (db[f(p["e"] + .06):f(q["s"] - .06)] > VOI) & ~filler[f(p["e"] + .06):f(q["s"] - .06)]
    runs = np.diff(np.concatenate([[0], seg.astype(int), [0]])); st, en = np.where(runs == 1)[0], np.where(runs == -1)[0]
    for s_, e_ in zip(st, en):
        if (e_ - s_) * HOP >= .15:
            t0 = (f(p["e"] + .06) + s_) * HOP; t1 = (f(p["e"] + .06) + e_) * HOP
            flags.append(f"{int(t0 // 60)}:{t0 % 60:05.2f}  sound between '{p['w']}' and '{q['w']}' ({t1 - t0:.2f}s)"
                         + ("  -> cut (--aggressive)" if a.aggressive else "  -> check by ear; --aggressive cuts it"))
            if a.aggressive: filler[f(t0):f(t1) + 1] = True

# doubled words
for p, q in zip(real, real[1:]):
    if norm(p["w"]) == norm(q["w"]) and norm(p["w"]) and not norm(p["w"]).isdigit() and q["s"] - p["e"] < .6:
        flags.append(f"{int(p['s'] // 60)}:{p['s'] % 60:05.2f}  doubled word '{p['w']} {q['w']}'"
                     + ("  -> cut the first (--repeats)" if a.repeats else "  -> --repeats cuts the first"))
        if a.repeats: filler[f(p["s"] - .02):f(q["s"] - .02)] = True

# spans you asked to cut (retakes, coughs), treated like fillers so the pause around them shrinks too
for span in a.cut:
    s_, e_ = (float(v) for v in span.split("-")); filler[f(s_):f(e_) + 1] = True
    report.append(f"{int(s_ // 60)}:{s_ % 60:05.2f}  cut span {s_:.2f}-{e_:.2f}s (asked)")

# pauses: runs of quiet-or-filler frames. Fillers always go; pauses longer than maxgap shrink to `keep`.
gap = (db < SIL) | filler
cut = np.zeros(nf, bool); keepf = int(round(a.keep / HOP)); shrunk = 0
d = np.diff(np.concatenate([[0], gap.astype(int), [0]])); RS, RE = np.where(d == 1)[0], np.where(d == -1)[0]
for s_, e_ in zip(RS, RE):
    has_f = filler[s_:e_].any(); long_ = (e_ - s_) * HOP >= a.maxgap
    if s_ == 0 or e_ >= nf:          # lead-in and tail: keep a short breath of room
        if s_ == 0: cut[0:max(0, e_ - 1)] = True     # no dead air before the first word
        else: cut[min(nf, s_ + 25):nf] = True
        continue
    if not (has_f or long_): continue
    lead = 0
    while s_ + lead < e_ and not filler[s_ + lead]: lead += 1
    trail = 0
    while e_ - 1 - trail >= s_ and not filler[e_ - 1 - trail]: trail += 1
    head = min(lead, keepf // 2); tail = min(trail, keepf - head)
    if not has_f and not long_: continue
    cut[s_ + head:e_ - tail] = True
    if long_: shrunk += 1

# keep intervals (seconds), ignoring tiny slivers
keep, i = [], 0
while i < nf:
    if cut[i]: i += 1; continue
    j = i
    while j < nf and not cut[j]: j += 1
    keep.append([i * HOP, min(dur, j * HOP)]); i = j
keep = [k for k in keep if k[1] - k[0] >= .03]
if not keep: raise SystemExit("nothing left after cutting: check words.json")
mp, t = [], 0.0
for s_, e_ in keep: mp.append((s_, e_, t)); t += e_ - s_

def remap(v):
    for s_, e_, n in mp:
        if s_ - .001 <= v <= e_ + .001: return round(n + v - s_, 3)
    nxt = [m for m in mp if m[0] > v]
    return round(nxt[0][2] if nxt else t, 3)

# write the cut voice (fades on every join), then one plain gain to the target loudness
fl = []
for k, (s_, e_) in enumerate(keep):
    fd = min(.01, (e_ - s_) / 3)
    fl.append(f"[0:a]atrim={s_:.3f}:{e_:.3f},asetpts=PTS-STARTPTS,afade=t=in:d={fd:.3f},afade=t=out:st={e_ - s_ - fd:.3f}:d={fd:.3f}[p{k}]")
fl.append("".join(f"[p{k}]" for k in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1[o]")
(A / "clean_cut_filter.txt").write_text(";\n".join(fl), encoding="utf8")
tmp = A / "voice_cut_tmp.wav"
ffmpeg_script(["-i", str(src)], A / "clean_cut_filter.txt", ["-map", "[o]", "-ac", "1", "-ar", "48000", str(tmp)])
if not 0.5 <= a.speed <= 2.0: raise SystemExit("--speed must be between 0.5 and 2.0")
if a.speed != 1:   # pitch-preserving pace change, before loudness so the gain is measured on the final audio
    sped = A / "voice_speed_tmp.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", f"atempo={a.speed:.3f}", "-ar", "48000", str(sped)], check=True)
    tmp.unlink(); tmp = sped
g, m = gain_to(tmp, a.target)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", f"volume={g:.2f}dB", "-ar", "48000",
                str(A / "voice_final.wav")], check=True)
tmp.unlink()
sp = lambda v: round(v / a.speed, 3)

out = []
for seg in data:
    ws = []
    for w in seg["words"]:
        if norm(w["w"]) in FILLERS: continue
        c = cut[f(w["s"]):f(w["e"]) + 1]
        if len(c) and c.mean() > .6: continue          # word was cut (--aggressive/--repeats)
        ws.append({"w": w["w"], "s": sp(remap(w["s"])), "e": sp(remap(w["e"]))})
    if ws: out.append({"start": ws[0]["s"], "end": ws[-1]["e"], "text": " ".join(w["w"] for w in ws), "words": ws})
(A / "words_final.json").write_text(json.dumps(out, indent=1), encoding="utf8")
(A / "cuts.json").write_text(json.dumps({"kept": keep, "map": mp}, indent=1), encoding="utf8")
lines = [f"{src.name}: {dur:.1f}s -> voice_final.wav: {t / a.speed:.1f}s" + (f" (at {a.speed:g}x pace, pitch kept)" if a.speed != 1 else ""),
         f"{sum('cut filler' in r for r in report)} fillers cut, {len(a.cut)} spans cut, {shrunk} long pauses shortened to {a.keep:.2f}s, volume {g:+.1f} dB (was {m['input_i']:.1f} LUFS)",
         "", "CUTS"] + report + ["", "CHECK BY EAR"] + (flags or ["nothing flagged"])
(A / "cut_report.txt").write_text("\n".join(lines) + "\n", encoding="utf8")
print("\n".join(lines[:2])); print(f"report: {A / 'cut_report.txt'}")
if flags: print(f"  {len(flags)} spots to check by ear (listed in the report)")
