---
name: reels-avatar
description: Get an AI avatar video of Yasir that lip-syncs to his own cleaned voice (never an AI voice), in 9:16 for a reel, check it lines up with the voice, and frame it. Use when a reel needs his avatar, when he asks which avatar tool to use or how to make one, or when the avatar's lips don't match.
---

# Avatar with his own voice

He doesn't show his face on camera yet, so an AI avatar of him talks on screen. The voice is always his real
recording; the avatar tool only moves the lips to it. Only make avatars of Yasir himself, never of someone else.

## Make it
1. The voice must be final first: `audio/voice_final.wav` from the `reels-audio` skill (fillers and pauses cut).
   If the raw recording is uploaded, the avatar's mouth keeps the fillers and nothing will line up.
2. In his avatar tool, make a video from that audio file, not from a typed script, and not with an AI voice. Tools
   that do this (check current plans and prices on their sites; he chooses and pays, you never sign up for him):
   - **HeyGen**: a photo avatar or a personal avatar from a short video of him; you upload audio as the script.
     First video free, paid plans after.
   - **Hedra**: animates a photo of him to an uploaded audio file.
   - Any tool that takes "photo + audio in, talking video out" works the same way.
3. Export settings: **9:16, 1080x1920**, the same length as the voice, a plain or softly blurred background (the
   edit crops it; busy backgrounds fight the screens). Head and shoulders, face in the upper third, looking at camera.
4. Save it as `reels/<name>/assets/avatar.mp4`.

## Check it
`python tools/avatar_sync.py reels/<name>` compares the avatar's sound with `voice_final.wav` and writes
`audio/avatar_offset.json`; build.py uses it so the lips stay in sync. It warns when:
- the match is weak (the avatar wasn't made from voice_final.wav: re-make it),
- the lengths differ (a short avatar freezes on its last frame),
- the video isn't 9:16 (it gets cropped).
The avatar's own sound is never used: the reel plays the soundtrack (his voice + music).

## Frame it
Set `FACE_Y` in shots.py to where his face sits in the avatar video (0 = top, 1 = bottom; usually 0.25-0.4).
After the storyboard, check the face is whole and well placed in `split` (bottom half) and `pip` (the round
bubble); nudge `FACE_Y` by 0.03-0.05 and rebuild if not.

## Instagram's AI label
Since December 2026 Instagram limits recommendations of realistic AI content that isn't labeled, and stops
recommending profiles that keep posting it unlabeled. The label itself doesn't reduce reach. When he posts a reel
with his avatar, remind him to turn on the AI label in the post settings. Never post for him.
