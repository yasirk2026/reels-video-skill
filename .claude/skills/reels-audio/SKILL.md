---
name: reels-audio
description: Prepare Yasir's recorded voice for a reel and make the final soundtrack - put multi-part recordings in the right order, gentle noise reduction, cutting filler sounds ("um", "uh"), fumbled takes, dead air and long pauses, the approved pitch-preserving 1.3x reel pace, a caption spellcheck, then subtle background music mixed under the voice with ducking - without ever changing the voice's pitch or tone. Use when he sends a voiceover, asks to remove noise or fillers, asks for background music, or before the reels-edit and reels-avatar steps.
---

# Voice and music

The voice is his real voice and must stay that way: never pitch-shift, EQ, compress or AI-"enhance" it.
The tools here only reduce steady noise, cut out sounds, change plain volume, and apply the one approved pace change:
a pitch-preserving 1.3x speed (FFmpeg `atempo=1.3`, chosen Dec 21: 1.0x is too slow for Reels, 1.5x slightly too fast).

Needs: Python 3.10+, FFmpeg, `pip install -r requirements.txt` (faster-whisper; the first run downloads the
Whisper model, about 0.5 GB for small.en). Ask him before installing anything.

All commands run from the kit's folder, on a reel folder made by `python tools/new_reel.py reels/<name>`.

## 0. Several recording files? Check the order first
If the voiceover comes in parts (`part-1`, `part-2`, `part-3`), transcribe each part (or listen to its first words in
the transcript) and match it to `script.txt` before joining. Phone exports can be numbered in reverse order. Join in
script order with a short pause between parts (`ffmpeg -f concat`), and tell him the order you used.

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
- Cuts all dead air before the first word, so the hook starts on frame one with no silent first second.
- Shortens every pause over 0.3 s to 0.2 s, including the gaps between takes and before transitions or the CTA
  ("call us" -> "now here's the cool part"), so the avatar never pauses and stares. Use `--keep 0.15` for an even
  tighter cut, `--keep 0.25` for a calmer one; stay inside 0.15-0.25 s.
- Plays the result at the approved 1.3x pace with pitch kept (`--speed 1.3`, the default) and divides every word
  time by 1.3, so the avatar, captions and music made from `voice_final.wav` stay locked. `--speed 1` keeps his
  real pace. Never speed up `voice_final.wav` again afterwards, or anything already made from it.
- Lists spots to check by ear: sounds between words that Whisper didn't write down (often a skipped "uh") and
  doubled words. `--aggressive` cuts the first kind, `--repeats` the second.
- Retakes: read `words.json`, find where he said a line twice, and cut the first try with
  `--cut 12.4-14.1` (seconds in voice.wav; repeat `--cut` for more). Tell him which lines you cut.
- Sets the voice to about -16 LUFS with one plain gain change.
Then tell him in plain words what was cut (count of fillers, pauses, retakes) and the flagged spots to listen to.
You can't hear audio, so ask him to listen to `voice_final.wav` before the avatar is made from it.

## 3b. Spellcheck the captions (always, before build.py)
Captions are made from `audio/words_final.json`, so Whisper's mishearings end up on screen. Read every word and
fix the spelling in place (change `"w"` only, keep the times). Mishearings seen so far:
- "Chachibi", "Chat GPT" or "chat" + "GPT" as two tokens -> one token "ChatGPT" (keep the first token's start and
  the second token's end)
- "low firm" -> "law firm"
- "DM me on it." -> "DM me AUDIT."
- glued tokens such as "you...the" -> split into "you..." and "the" (share the time between them)
- "for days" vs "for this": check against the script
Compare with `script.txt` line by line; when the script and Whisper differ, the script's spelling wins unless he
clearly said something else. Add new mishearings to this list.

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
- `--under 20 --duck 5` worked on the first reel: keep it unless he asks for a change.

## Order matters
parts in order -> voice_raw -> voice.wav -> words.json -> voice_final.wav at 1.3x (+ words_final.json, spellchecked)
-> avatar made from voice_final.wav -> soundtrack.wav.
If he re-records or you change the cuts, the avatar must be re-made from the new voice_final.wav.
