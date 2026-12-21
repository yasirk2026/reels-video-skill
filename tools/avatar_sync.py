# Check that the avatar video's lips line up with your final voice, and find the offset if they don't.
# usage: python tools/avatar_sync.py reels/<name> [assets/avatar.mp4]
#   compares the avatar video's own sound with audio/voice_final.wav and writes audio/avatar_offset.json,
#   which build.py reads so the avatar plays in sync. The avatar's own sound is never used in the reel:
#   the soundtrack (your real voice + music) is.
# Upload audio/voice_final.wav (the cut, cleaned voice) to the avatar tool. If you upload the raw recording,
# the fillers and long pauses are still in the avatar's mouth and nothing will line up.
import json, pathlib, subprocess, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from audio_common import decode, duration, frames_db

R = pathlib.Path(sys.argv[1]); av = R / (sys.argv[2] if len(sys.argv) > 2 else "assets/avatar.mp4")
voice = R / "audio" / "voice_final.wav"
for f in (av, voice):
    if not f.exists(): raise SystemExit(f"missing {f}")
has_audio = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(av)],
                           capture_output=True, text=True).stdout.strip()
vd = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(av)],
                    capture_output=True, text=True).stdout.strip()
da, dv = duration(av), duration(voice)
res = {"offset": 0.0, "avatar_seconds": round(da, 2), "voice_seconds": round(dv, 2), "size": vd}
if not has_audio:
    print("the avatar video has no sound track, so the offset can't be measured: assuming it starts with the voice (offset 0)")
else:
    RATE = 8000
    env = lambda x: frames_db(x, RATE)
    a, b = env(decode(av, RATE)), env(decode(voice, RATE))
    a, b = np.clip(a, -60, 0) + 60, np.clip(b, -60, 0) + 60
    a, b = a - a.mean(), b - b.mean()
    nfft = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    xc = np.fft.irfft(np.fft.rfft(a, nfft) * np.conj(np.fft.rfft(b, nfft)), nfft)
    lim = 300   # search +-3 s
    cand = np.concatenate([xc[:lim], xc[-lim:]]); lags = np.concatenate([np.arange(lim), np.arange(-lim, 0)])
    lag = int(lags[np.argmax(cand)]); off = lag * 0.01
    score = float(cand.max() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))
    res.update(offset=round(off, 3), match=round(score, 2))
    print(f"avatar is {off:+.2f}s against your voice (match {score:.2f}; above 0.5 is a clear match)")
    if score < 0.3: print("  ! weak match: was the avatar made from voice_final.wav? Re-make it from that file.")
if abs(da - dv - res["offset"]) > 0.5:
    print(f"  ! lengths differ: avatar {da:.1f}s, voice {dv:.1f}s. If the avatar is shorter, its last frame will freeze.")
w, h = (int(x) for x in vd.split(",")) if vd else (0, 0)
if w and h and abs(w / h - 9 / 16) > 0.02:
    print(f"  ! the avatar is {w}x{h}, not 9:16. It will be cropped to fit; export 1080x1920 if the tool allows.")
(R / "audio" / "avatar_offset.json").write_text(json.dumps(res, indent=1), encoding="utf8")
print(f"wrote {R / 'audio' / 'avatar_offset.json'}")
