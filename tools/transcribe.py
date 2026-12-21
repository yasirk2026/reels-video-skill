# Word-by-word timing of the voiceover, keeping filler sounds ("um", "uh") in the transcript so clean_cut.py can find them.
# Based on ytb-edit-kit's tools/transcribe.py by Mo (MIT). Changes: filler-keeping prompt, model choice, reel folder input.
#
# usage:  python tools/transcribe.py reels/<name> [input file inside audio/]
#   reads  reels/<name>/audio/voice.wav (or the file you name) and reels/<name>/script.txt if it exists
#   writes reels/<name>/audio/words.json = [{start, end, text, words: [{w, s, e}]}]
# Model: small.en by default. For a strong accent or fast speech, set WHISPER_MODEL=medium.en (slower, more accurate).
import json, os, pathlib, sys
from faster_whisper import WhisperModel
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from audio_common import decode

R = pathlib.Path(sys.argv[1])
src = R / "audio" / (sys.argv[2] if len(sys.argv) > 2 else "voice.wav")
if not src.exists():
    raise SystemExit(f"no voice file at {src}: put your recording there (any format FFmpeg reads), or run tools/denoise.py first")
pcm = decode(src, 16000)

# Whisper normally drops "um" and "uh". Starting the prompt with them makes it write them down, with timings.
FILLER_PROMPT = "Umm, so, uh, I was like, hmm, you know... Uh, okay. Um, right."
script = (R / "script.txt").read_text(encoding="utf8")[:600] if (R / "script.txt").exists() else ""
prompt = FILLER_PROMPT + " " + script

model = WhisperModel(os.environ.get("WHISPER_MODEL", "small.en"), device="cpu", compute_type="int8")
segs, _ = model.transcribe(pcm, word_timestamps=True, initial_prompt=prompt, vad_filter=False, beam_size=5,
                           condition_on_previous_text=False)
out = []
for s in segs:
    ws = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for w in s.words if w.word.strip()]
    if ws:
        out.append({"start": ws[0]["s"], "end": ws[-1]["e"], "text": s.text.strip(), "words": ws})
(R / "audio" / "words.json").write_text(json.dumps(out, indent=1), encoding="utf8")
dur = len(pcm) / 16000.0
n = sum(len(s["words"]) for s in out)
print(f"{len(out)} segments, {n} words ({dur:.1f}s audio) -> {R / 'audio' / 'words.json'}")
for a, b in zip(out, out[1:]):
    if b["start"] - a["end"] > 4.0:
        print(f"  ! {b['start'] - a['end']:.1f}s gap ({a['end']:.1f}s -> {b['start']:.1f}s): Whisper may have skipped speech. "
              "Cut that slice with ffmpeg, transcribe it alone and merge the words (add the slice start to each time).")
if not out:
    print("  ! 0 words transcribed")
elif dur - out[-1]["end"] > 5.0:
    print(f"  ! transcript ends at {out[-1]['end']:.1f}s but the audio is {dur:.1f}s: Whisper may have skipped the end")
