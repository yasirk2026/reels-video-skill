# Reel engine: turns reels/<name>/shots.py + the voice's word timings into a HyperFrames project (1080x1920),
# with your avatar on screen, word-by-word captions, the shots and the premixed soundtrack (voice + music).
# Adapted from ytb-edit-kit's tools/edit_kit/build.py by Mo (MIT): the word-cued shot plan, phrase matching,
# section split and HyperFrames project layout come from there. Vertical layouts, avatar, captions and kinds are new.
#
# usage: python tools/reel_kit/build.py reels/<name>
#   then: python tools/reel_kit/storyboard.py reels/<name>   (check it before rendering)
#         cd reels/<name>/project && npx --yes hyperframes@0.8.226 render . -o ../renders/<name>_v01.mp4
import html as H, importlib, json, math, os, pathlib, re, shutil, subprocess, sys

KIT = pathlib.Path(__file__).resolve().parent; ROOT = KIT.parent.parent
sys.path.insert(0, str(KIT))
V = pathlib.Path(sys.argv[1]).resolve(); P = V / "project"; A = V / "audio"
sys.path.insert(0, str(V))
S = importlib.import_module("shots")
from theme import Theme
from kinds import CSS as KCSS, DEFAULT_LAYOUT, JSLIB, KINDS

TH = Theme(ROOT)
if not TH.found: print("! no brand/design.json: using the kit's default colours (run the reels-brand skill to set yours)")
W, HT = 1080, 1920
WARN = []
def warn(m): WARN.append(m)

# ---------- words and shot timing (phrase matching from ytb-edit-kit) ----------
WF = next((A / f for f in ("words_final.json", "words_tight.json", "words.json") if (A / f).exists()), None)
if not WF: raise SystemExit(f"no word timings in {A}: run tools/transcribe.py and tools/clean_cut.py first")
words = [w for seg in json.loads(WF.read_text(encoding="utf8")) for w in seg["words"]]
NUM = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9",
       "ten": "10", "twenty": "20", "thirty": "30", "forty": "40", "fifty": "50", "hundred": "100", "percent": "%"}
def norm(x):
    k = re.sub(r"[^a-z0-9%]", "", x.lower()); return NUM.get(k, k)
toks = [norm(w["w"]) for w in words]

def find(ph, start=0):
    want = "".join(norm(p) for p in ph.split())
    for i in range(start, len(toks)):
        got = ""
        for j in range(i, min(i + 16, len(toks))):
            got += toks[j]
            if got == want: return i
            if not want.startswith(got): break
    raise SystemExit(f"phrase not found after the previous shot: {ph!r} (copy it exactly as in {WF.name})")

# soundtrack: premixed voice + music if there is one, else the voice
SOUND = next((f for f in ("soundtrack.wav", "voice_final.wav", "voice_tight.wav", "voice.wav") if (A / f).exists()), None)
if not SOUND: raise SystemExit(f"no audio in {A}")
if SOUND != "soundtrack.wav": warn(f"no audio/soundtrack.wav: using {SOUND} with no music (run tools/mix_music.py)")
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(A / SOUND)],
                           capture_output=True, text=True).stdout.strip() or words[-1]["e"] + 1)
END = max(dur, words[-1]["e"] + 0.5)

SHOTS = S.SHOTS
pos = 0
for s in SHOTS:
    s["i"] = find(s["at"], pos); pos = s["i"] + 1; s["t"] = words[s["i"]]["s"]
SHOTS[0]["t"] = 0.0
VOICE_END = words[-1]["e"]
for a, b in zip(SHOTS, SHOTS[1:] + [None]):
    a["e"] = b["t"] if b else END
    a["w"] = words[a["i"]:(b["i"] if b else len(words))]
    a["layout"] = a.get("layout") or DEFAULT_LAYOUT.get(a["kind"], "split")
    if a["kind"] not in KINDS: raise SystemExit(f"unknown kind {a['kind']!r} (see tools/reel_kit/KINDS.md)")

# ---------- avatar ----------
AV = getattr(S, "AVATAR", "avatar.mp4"); AVP = V / "assets" / AV
FACE_Y = getattr(S, "FACE_Y", 0.32)        # where the face sits in the avatar video, 0 = top, 1 = bottom
OFF = json.loads((A / "avatar_offset.json").read_text())["offset"] if (A / "avatar_offset.json").exists() else 0.0
if AVP.exists():
    wh = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(AVP)],
                        capture_output=True, text=True).stdout.strip().split(",")
    SW, SH = int(wh[0]), int(wh[1])
    if not (A / "avatar_offset.json").exists(): warn("no audio/avatar_offset.json: run tools/avatar_sync.py to check lip sync")
else:
    SW, SH = 1080, 1920; warn(f"no {AVP.relative_to(V)}: a grey placeholder stands in for the avatar (fine for a storyboard)")

# where things go in each layout: content box (x, y, w, h), avatar box, caption centre (x, y, width)
LAY = {
    "talk":  dict(box=(60, 230, 960, 620), av=(0, 0, 1080, 1920, 0), cap=(540, 1250, 940), face=0.40),
    "split": dict(box=(40, 140, 1000, 820), av=(0, 1000, 1080, 920, 0), cap=(540, 1000, 960), face=0.42),
    "pip":   dict(box=(40, 140, 1000, 1000), av=(50, 1185, 300, 300, 150), cap=(665, 1335, 560), face=0.50),
    "full":  dict(box=(40, 140, 1000, 1120), av=None, cap=(540, 1395, 940), face=0.4),
}
LAY.update(getattr(S, "LAYOUTS", {}))

def video_rect(w, h, face_at, z):
    """Size and place the avatar video so it covers a w x h box with the face at (w/2, face_at*h), zoomed by z."""
    k = max(w / SW, h / SH) * z; vw, vh = SW * k, SH * k
    x = w / 2 - vw / 2; y = face_at * h - FACE_Y * vh
    x = min(0, max(w - vw, x)); y = min(0, max(h - vh, y))
    return x, y, vw, vh

# ---------- captions: groups of up to N words, the spoken word highlighted ----------
CAP_ON = getattr(S, "CAPTIONS", TH.get("captions", True)); CAPN = int(TH.get("caption_words", 3)); CAPS = int(TH.get("caption_size", 66))
groups, cur = [], []
for n, w in enumerate(words):
    cur.append(w)
    nxt = words[n + 1] if n + 1 < len(words) else None
    brk = (len(cur) >= CAPN or re.search(r"[.,!?;:…]$", w["w"]) or not nxt or nxt["s"] - w["e"] > .35
           or sum(len(x["w"]) + 1 for x in cur) > 20)
    if brk: groups.append(cur); cur = []
def shot_at(t):
    for s in SHOTS:
        if s["t"] - .001 <= t < s["e"]: return s
    return SHOTS[-1]

# ---------- sections (one HyperFrames composition each, about every 40 s, cut on a shot start) ----------
SECTIONS, last = [], -99
for s in SHOTS:
    if s["t"] - last >= 40: SECTIONS.append(s["t"]); last = s["t"]
SEC_T = SECTIONS + [END]

# share of time the avatar is on screen, and holds that run long (the live feel)
on = sum(s["e"] - s["t"] for s in SHOTS if s["layout"] != "full")
if on / END < 0.6: warn(f"avatar on screen only {on / END:.0%} of the reel: for a live, talking feel keep it above 60%")
MAXH = float(TH.get("max_hold", 4.0))
for s in SHOTS:
    if s["e"] - s["t"] > MAXH and s["kind"] in ("talk", "words") and not (s.get("hold") or s.get("punch_at")):
        warn(f'{s["t"]:.1f}s "{s["at"]}": {s["e"] - s["t"]:.1f}s on one shot; split it (or punch_at=) so something changes every 2-4 s')
if SHOTS[0]["layout"] == "full": warn("the hook has no face: start on the avatar (talk) so people see someone talking")

def esc(x): return H.escape(str(x))
_size_cache = {}
def media_size(src):
    if src in _size_cache: return _size_cache[src]
    f = V / "assets" / src
    if not f.exists(): warn(f"missing assets/{src}"); _size_cache[src] = (1080, 1080); return _size_cache[src]
    if f.suffix.lower() in (".mp4", ".mov", ".webm", ".m4v"):
        o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(f)],
                           capture_output=True, text=True).stdout.strip().split(",")
        _size_cache[src] = (int(o[0]), int(o[1]))
    else:
        from PIL import Image
        with Image.open(f) as im: _size_cache[src] = im.size
    return _size_cache[src]

SFX = []
class Ctx:
    def __init__(self, s, k, t0):
        self.s, self.k, self.t0 = s, k, t0
        self.t, self.e = round(s["t"] - t0, 3), round(s["e"] - t0, 3); self.d = self.e - self.t
        self.words = [dict(w, s=w["s"] - t0, e=w["e"] - t0) for w in s["w"]]
        self.js = []; self.box = LAY[s["layout"]]["box"]; self.over = s["layout"] == "talk"
        self.theme = TH; self.norm = norm; self.esc = esc; self.size = media_size
    def id(self, n): return f"s{self.k}{n}"
    def asset(self, src): return "assets/" + src
    def warn(self, m): warn(f'{self.s["t"]:.1f}s "{self.s["at"]}": {m}')
    def at(self, word, fallback=None, nth=0):
        if word:
            want = [norm(x) for x in str(word).split()]
            hits = [w["s"] for q, w in enumerate(self.words) if [norm(x["w"]) for x in self.words[q:q + len(want)]] == want]
            if len(hits) > nth: return round(hits[nth], 3)
            self.warn(f'cue word "{word}" not found in this shot')
        return round(self.t + 0.15 if fallback is None else fallback, 3)
    def vid(self, i, src, start, d, mstart=0, extra=""):
        return (f'<video id="{i}" class="clip" src="assets/{src}" muted playsinline data-start="{start:.3f}" data-duration="{d:.3f}" '
                f'data-media-start="{mstart:.2f}" data-track-index="3"{extra}></video>')
    def fx(self, at, name): SFX.append((round(at + self.t0, 3), name))

# ---------- write the project ----------
(P / "compositions").mkdir(parents=True, exist_ok=True); (P / "assets").mkdir(parents=True, exist_ok=True)
for f in ("hyperframes.json", "package.json"):
    if not (P / f).exists(): shutil.copy(KIT / "project_template" / f, P / f)
for f in ((V / "assets").rglob("*") if (V / "assets").exists() else []):
    if f.is_file():
        dst = P / "assets" / f.relative_to(V / "assets")
        if not dst.exists() or dst.stat().st_mtime < f.stat().st_mtime: dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, dst)
shutil.copy2(A / SOUND, P / "assets" / SOUND)

BASE_CSS = TH.css_vars() + r"""
#root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: var(--bg); }
.bgl { position: absolute; inset: 0; background: radial-gradient(120% 70% at 50% 0%, var(--panel) 0%, var(--bg) 60%); }
.shot { position: absolute; inset: 0; }
.avw { position: absolute; overflow: hidden; background: #2b2b2b; }
.avw video, .avw .ph { position: absolute; display: block; }
.avw .ph { background: linear-gradient(#3a3a3a, #262626); }
.avw .ph i { position: absolute; left: 35%; top: 16%; width: 30%; height: 17%; border-radius: 50%; background: #6d6d6d; }
.avw .ph u { position: absolute; left: 18%; top: 36%; width: 64%; height: 40%; border-radius: 45% 45% 0 0; background: #5a5a5a; }
.cap { position: absolute; transform: translate(-50%, -50%); text-align: center; font-family: var(--ft); font-weight: var(--wt);
  line-height: 1.12; color: var(--ct); text-shadow: 0 0 3px #000, 0 0 3px #000, 0 3px 10px rgba(0,0,0,.75), 0 0 1px #000; }
.cap span { display: inline-block; padding: 2px 12px; border-radius: 14px; margin: 0 1px; }
"""

def section(si):
    t0, t1 = SEC_T[si], SEC_T[si + 1]; name = f"part{si + 1}"; dur_s = t1 - t0
    items = [(k, s) for k, s in enumerate(SHOTS) if t0 - .01 <= s["t"] < t1 - .01]
    html_, js = [], []
    # avatar: one continuous video for the section, moved between layouts on each shot (a hard cut, like a jump cut)
    ms = t0 + OFF; delay = 0.0
    if ms < 0: delay, ms = -ms, 0.0
    if AVP.exists():
        avin = (f'<video id="{name}av" class="clip" src="assets/{AV}" muted playsinline data-start="{delay:.3f}" '
                f'data-duration="{dur_s - delay:.3f}" data-media-start="{ms:.3f}" data-track-index="2"></video>')
    else:
        avin = f'<div id="{name}av" class="ph"><i></i><u></u></div>'
    html_.append(f'<div id="{name}aw" class="avw" style="z-index:5">{avin}</div>')
    zi = 0
    for k, s in items:
        lay = LAY[s["layout"]]; c = Ctx(s, k, t0)
        if lay["av"]:
            x, y, w, h, r = lay["av"]
            z = s.get("zoom_avatar") or ([1.0, 1.12][zi % 2] if s["layout"] in ("talk", "split") else 1.0); zi += 1
            vx, vy, vw, vh = video_rect(w, h, lay["face"], z)
            zz = 15 if s["layout"] == "pip" else 5
            ring = '"0 0 0 8px #fff, 0 20px 50px rgba(0,0,0,.35)"' if s["layout"] == "pip" else '"none"'
            js.append(f'setAt("{name}aw",{{opacity:1,left:{x},top:{y},width:{w},height:{h},borderRadius:{r},zIndex:{zz},boxShadow:{ring}}},{c.t:.3f});')
            js.append(f'setAt("{name}av",{{left:{vx:.1f},top:{vy:.1f},width:{vw:.1f},height:{vh:.1f}}},{c.t:.3f});')
            if s.get("punch_at"):   # snap in on a word you stress
                pa = c.at(s["punch_at"]); vx2, vy2, vw2, vh2 = video_rect(w, h, lay["face"], z * 1.12)
                js.append(f'setAt("{name}av",{{left:{vx2:.1f},top:{vy2:.1f},width:{vw2:.1f},height:{vh2:.1f}}},{pa:.3f});')
        else:
            js.append(f'setAt("{name}aw",{{opacity:0}},{c.t:.3f});')
        bx, by, bw, bh = c.box = lay["box"]
        inner = KINDS[s["kind"]](s, c)
        if s.get("sticker"):
            txt, wd = (list(s["sticker"]) + [None])[:2]; sid = c.id("stk")
            inner += f'<div class="stk" id="{sid}">{esc(txt)}</div>'; c.js.append(f'hide("{sid}");popIn("{sid}",{c.at(wd, c.t + .4):.3f});')
        if s.get("sfx"): c.fx(c.t, s["sfx"])
        zc = 10 if s["layout"] in ("split", "pip", "full") else 20
        html_.append(f'<div id="{c.id("")}" class="shot" style="z-index:{zc}"><div class="box" style="left:{bx}px;top:{by}px;width:{bw}px;height:{bh}px">{inner}</div></div>')
        js.append(f'hide("{c.id("")}");showAt("{c.id("")}",{c.t:.3f});hideAt("{c.id("")}",{c.e:.3f});')
        js += c.js
    # captions
    if CAP_ON:
        for g, grp in enumerate(groups):
            gs = grp[0]["s"]
            if not (t0 - .001 <= gs < t1 - .001): continue
            sh = shot_at(gs)
            if sh.get("captions") is False: continue
            cx, cy, cw = LAY[sh["layout"]]["cap"]
            nxt = groups[g + 1][0]["s"] if g + 1 < len(groups) else grp[-1]["e"] + .5
            ge = min(nxt, grp[-1]["e"] + .45)
            gid = f"{name}g{g}"; spans = ""
            for q, w in enumerate(grp):
                wid = f"{gid}w{q}"; spans += f'<span id="{wid}">{esc(w["w"])}</span>'
                we = grp[q + 1]["s"] if q + 1 < len(grp) else ge
                js.append(f'setAt("{wid}",{{backgroundColor:"{TH["caption_highlight"]}",color:"{TH["caption_highlight_text"]}"}},{w["s"] - t0:.3f});')
                js.append(f'setAt("{wid}",{{backgroundColor:"rgba(0,0,0,0)",color:"{TH["caption_text"]}"}},{min(we, t1) - t0:.3f});')
            html_.append(f'<div id="{gid}" class="cap" style="left:{cx}px;top:{cy}px;width:{cw}px;font-size:{CAPS}px;z-index:30">{spans}</div>')
            js.append(f'hide("{gid}");showAt("{gid}",{gs - t0:.3f});hideAt("{gid}",{min(ge, t1) - t0:.3f});')
    doc = f'''<template id="{name}-template">
<div id="root" data-composition-id="{name}" data-width="{W}" data-height="{HT}" data-start="0" data-duration="{dur_s:.3f}">
<style>{BASE_CSS}{KCSS}</style>
<div class="bgl"></div>
{chr(10).join(html_)}
<script>
(function () {{
{JSLIB}
{chr(10).join("  " + x for x in js)}
  window.__timelines = window.__timelines || {{}};
  window.__timelines["{name}"] = tl;
}})();
</script>
</div>
</template>
'''
    (P / "compositions" / f"{name}.html").write_text(doc, encoding="utf8")
    return name, round(t0, 3), round(dur_s, 3)

hosts = [section(i) for i in range(len(SECTIONS))]

# sound effects: only your own files in sfx/, quiet, never two within 0.35 s
VOL = {"pop": .12, "click": .14, "ding": .1, "typing": .07, "whoosh": .1, "swoosh": .1}
have = {}
if (ROOT / "sfx").exists():
    (P / "assets" / "sfx").mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "sfx").iterdir():
        if f.suffix.lower() in (".wav", ".mp3", ".ogg", ".m4a"): have[f.stem.lower()] = f.name; shutil.copy2(f, P / "assets" / "sfx" / f.name)
sfx, lastt = [], -1
for at, nm in sorted(SFX):
    if nm not in have: warn(f'no sfx/{nm}.* file: that sound is skipped'); continue
    if at - lastt >= .35: sfx.append((at, have[nm], VOL.get(nm, .1))); lastt = at

root = f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={HT}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    {TH.font_css(P)}
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {HT}px; overflow: hidden; background: {TH["background"]}; }}
    </style>
  </head>
  <body>
    <div id="main" data-composition-id="main" data-start="0" data-duration="{END:.3f}" data-width="{W}" data-height="{HT}">
''' + "\n".join(f'      <div id="{n}-host" class="clip" data-composition-src="compositions/{n}.html" data-composition-id="{n}" data-start="{a}" data-duration="{d}" data-track-index="1" data-track-kind="graphics"></div>' for n, a, d in hosts) + f'''
      <audio id="snd" class="clip" src="assets/{SOUND}" data-start="0" data-duration="{dur:.3f}" data-track-index="20" data-volume="1"></audio>
''' + "\n".join(f'      <audio id="sfx{q}" class="clip" src="assets/sfx/{f}" data-start="{a:.3f}" data-duration="0.8" data-track-index="21" data-volume="{v}" data-fade-out="0.05"></audio>' for q, (a, f, v) in enumerate(sfx)) + '''
    </div>
    <script>
      window.__timelines = window.__timelines || {};
      window.__timelines["main"] = gsap.timeline({ paused: true });
    </script>
  </body>
</html>
'''
(P / "index.html").write_text(root, encoding="utf8")
json.dump([{"k": k, "t": round(s["t"], 2), "e": round(s["e"], 2), "kind": s["kind"], "layout": s["layout"], "at": s["at"]}
           for k, s in enumerate(SHOTS)], open(V / "shot_times.json", "w", encoding="utf8"), indent=1)
print(f"{len(SHOTS)} shots, {len(hosts)} sections, {len(groups) if CAP_ON else 0} caption groups, {len(sfx)} sfx, {END:.1f}s, sound: {SOUND}")
for s in SHOTS: print(f'{s["t"]:7.2f} {s["e"] - s["t"]:5.2f}  {s["layout"]:5} {s["kind"]:7} {s["at"]}')
for m in WARN: print("  ! " + m)
