---
name: reels-avatar
description: Make the avatar video of Yasir that talks on screen in a reel, lip-synced to his own cleaned voice (never an AI voice) - by default the free coded 3D stage-presenter avatar built by tools/make_3d_avatar.py, or optionally a paid HeyGen/Hedra avatar - then check the sync and frame it. Use when a reel needs his avatar, when he asks how the avatar looks or moves, or when the avatar's lips or framing are off.
---

# Avatar with his own voice

He doesn't show his face on camera yet, so an avatar of him talks on screen. The voice is always his real recording;
the avatar only moves to it. Only make avatars of Yasir himself, never of someone else.

The voice must be final first: `audio/voice_final.wav` and `audio/words_final.json` from the `reels-audio` skill
(fillers and dead air cut, 1.3x pace, captions spellchecked). An avatar made from any other file won't line up.

## Default: the coded 3D stage-presenter avatar (free)
`python tools/make_3d_avatar.py reels/<name>` -> `assets/avatar.mp4` (1080x1920, 30 fps).
It uses only Python's standard library, numpy, Pillow and FFmpeg: no API, no account, no extra pip packages.
It reads `audio/voice_final.wav` for the lips and the shot cue times in `audio/words_final.json` + `shots.py` for the
poses, and muxes `voice_final.wav` into the video so `avatar_sync.py` locks at +0.00 s (match 1.00).

**Look (matched to his headshot). Keep all of these when changing the drawing:**
- Proportions: one `HEAD_SCALE` constant (1.14) sizes the whole head group; shoulders about 2x head width.
- 3D directional shading on a gently tapered head and jaw, a short tapered neck with a soft under-jaw shadow.
- Hair: one solid swept-forward shape (low crown, short tapered sides, pointed fringe locks) with thin curved
  highlight strands and a soft forehead shadow. Never round "cloud" blobs or a flat dome.
- Short tapered sideburns behind visible ears (never tall bars that look like headphones).
- Sleek dark rectangular glasses with a subtle lens sheen.
- A soft, short contoured beard in the hair's dark brown, feathered along the jaw, with a skin gap under the
  mustache. Never a grey patch or a blocky half circle.
- Crisp cream collared button-down shirt under a maroon jacket (#4A0F14 / #26070A) with real shoulders, open
  over the shirt and running off the bottom of the frame: framed from the waist up like a creator on camera, no
  legs or feet (a full body would shrink the face on a phone). Arms are tapered sleeves attached at the shoulders with a soft blurred inner shadow and cream
  cuffs; a resting arm sits behind the body, a pointing arm in front. Never arms floating beside the body.
- Background: a warm cream-to-sand studio spotlight with a soft edge vignette. No circle or ring behind the head.

**Motion and eye contact:**
- `talk` shots: dead-centre eye contact (yaw 0.0, gaze_x 0.0). He never looks off to the side while addressing
  the viewer.
- `split` shots (`chat`, `screen`, `words`, `list`, `versus`): a smooth parallax head turn, eyes up (gaze_y < 0) and
  arms and hands pointing up at the proof screen above him.
- `cta`: both hands open and welcoming.
- Lips follow the voice's loudness (RMS) frame by frame at 30 fps: closed smile, slightly open, wide open with tongue.
  Natural blinks about every 3.5 s, brow lifts on stressed syllables, light breathing and nods.
- Pose changes follow the shot cue times read from `words_final.json`, so rebuild the avatar whenever shots.py's
  cues or the voice change.
- Hands: a raised hand must read as pointing at phone size: index finger up with the thumb visible and the other
  fingers curled. Check the storyboard stills; a lone finger in the middle of a fist can read as a rude gesture.

**Framing:** `FACE_Y = 0.32` in shots.py works for both `talk` and `split` with this avatar. With it, use
`layout="split"` for `words` and `cta` so text never covers the head or eyes (see `reels-edit`).

## Optional, paid: HeyGen or Hedra
For a realistic avatar from his photo or a short video of him:
1. In the tool, make a video from the audio file `voice_final.wav`, not from a typed script, and not with an AI voice.
   - **HeyGen**: photo avatar or personal avatar; upload audio as the script. First video free, paid plans after.
   - **Hedra**: animates a photo of him to an uploaded audio file.
   He chooses and pays; never sign up or pay for him. Check current plans on their sites.
2. Export 9:16, 1080x1920, same length as the voice, plain or softly blurred background, head and shoulders, face
   in the upper third, looking at camera. Save as `reels/<name>/assets/avatar.mp4`.
3. Set `FACE_Y` to where the face sits (usually 0.25-0.4) and check it in the storyboard.

## Check the sync (both ways)
`python tools/avatar_sync.py reels/<name>` compares the avatar's sound with `voice_final.wav` and writes
`audio/avatar_offset.json`, which build.py uses. It warns when the match is weak (made from another file: re-make it),
the lengths differ (a short avatar freezes on its last frame), or the video isn't 9:16. The coded avatar should
always show +0.00 s, match 1.00. The avatar's own sound is never used: the reel plays the soundtrack.

## Instagram's AI label
Since December 2026 Instagram limits recommendations of realistic AI content that isn't labeled. Clearly stylized
work like the coded cartoon presenter is exempt. With a realistic HeyGen or Hedra avatar, remind him to turn on the
AI label when he posts (the label itself doesn't reduce reach). Never post for him.
