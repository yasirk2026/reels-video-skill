---
name: reels-audio
description: Prepare Yasir's recorded voice for a reel and make the final soundtrack - gentle noise reduction, cutting filler sounds ("um", "uh"), fumbled takes and long pauses, plain loudness, then subtle background music mixed under the voice with ducking - without ever changing the voice's pitch, speed or tone. Use when he sends a voiceover, asks to remove noise or fillers, asks for background music, or before the reels-edit and reels-avatar steps.
---

# Voice and music

The voice is his real voice and must stay that way: never pitch-shift, speed up, EQ, compress or "enhance" it.
The tools here only reduce steady noise, cut out sounds, and change plain volume.

Needs: Python 3.10+, FFmpeg, `pip install -r requirements.txt` (faster-whisper; the first run downloads the
Whisper model, about 0.5 GB for small.en). Ask him before installing anything.

All commands run from the kit's folder, on a reel folder made by `python tools/new_reel.py reels/<name>`.

## 1. Clean (optional)
His recording goes in `reels/<name>/audio/voice_raw.m4a` (any format).
`python tools/denoise.py reels/<name> light` -> `audio/voice.wav`.
Use `off` if the voice is already clean (it only converts), `medium` for fan or AC hum. Medium can start to sound
"underwater": say so and let him listen before using it.

## 2. Transcribe
`python tools/transcribe.py reels/<name>` -> `audio/words.json` (every word with its time, fillers kept).
`script.txt` helps it spell names and terms. For a strong accent or fast speech: `WHISPER_MODEL=medium.en`.
If it warns about a gap of more than 4 s, transcribe that slice on its own and merge the words.

## 3. Cut fillers, fumbles and long pauses
`python tools/clean_cut.py reels/<name>` -> `audio/voice_final.wav`, `audio/words_final.json`, `audio/cut_report.txt`.
- Cuts every "um", "uh", "erm", "hmm" Whisper wrote down, snapping each cut into the nearby quiet so no syllable
  is clipped, with 10 ms fades so there are no clicks.
- Shortens pauses over 0.35 s to 0.25 s (`--keep 0.3` for a calmer pace, `--keep 0.2` for faster).
- Lists spots to check by ear: sounds between words that Whisper didn't write down (often a skipped "uh") and
  doubled words. `--aggressive` cuts the first kind, `--repeats` the second.
- Retakes: read `words.json`, find where he said a line twice, and cut the first try with
  `--cut 12.4-14.1` (seconds in voice.wav; repeat `--cut` for more). Tell him which lines you cut.
- Sets the voice to about -16 LUFS with one plain gain change.
Then tell him in plain words what was cut (count of fillers, pauses, retakes) and the flagged spots to listen to.
You can't hear audio, so ask him to listen to `voice_final.wav` before the avatar is made from it.

## 4. Background music
Ask him which track (or offer 2-3 choices from free libraries; see `music/README.md` for where and the licence rules).
Put it in `music/`, then:
`python tools/mix_music.py reels/<name> music/<track>.mp3` -> `audio/soundtrack.wav` + `audio/mix_report.txt`.
- The music loops (crossfaded) or is trimmed to fit, fades in 1.5 s and out 2.5 s, and sits `--under 20` dB under
  his voice while he talks, rising `--duck 5` dB in his pauses. The report says the level it really measured.
- Too loud: `--under 23`. Barely there: `--under 17`. Skip a slow intro: `--start 12`.
- The whole mix ends at about -14 LUFS (Instagram's usual level) with a peak limiter that only touches the loudest
  peaks. The voice itself is unchanged.
- No music: `--none` (voice only, at -14 LUFS).
- Music must be calm and without lyrics. Don't add music in Instagram too, or the reel gets two tracks.

## Order matters
voice_raw -> voice.wav -> words.json -> voice_final.wav (upload this one to the avatar tool) -> soundtrack.wav.
If he re-records or you change the cuts, the avatar must be re-made from the new voice_final.wav.
