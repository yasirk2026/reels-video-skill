# Reels edit partner (Yasir K)

The agent makes Yasir's Instagram Reels in code: his own recorded voice, his AI avatar on screen, real proof screens
(Search Console, ChatGPT, Google), captions and subtle background music, in a live talking-to-camera style.
Read this file first. Antigravity and Codex read skills from `.agents/skills/`, Claude Code from `.claude/skills/`.

## Always
- Read `brand/design.md` and `brand/about_me.md` before any script, visual or edit.
- His voice is never pitch-shifted, sped up or "enhanced". Only noise reduction, cut fillers, plain volume.
- On-screen words are his exact script words. Numbers on screen are real (his screenshots, exports, named sources).
- Never guess: ask with options, best guess first.
- Never post, upload, sign up or pay for anything for him. Ask before installing anything.
- New rules he gives go into `brand/design.md` with the date.

## Which skill
| Task | Skill |
|---|---|
| Write or fix a reel script in his voice | `reels-script` |
| Clean the voice, cut "um"/"uh", add background music | `reels-audio` |
| Make or fix the avatar video (his voice, lip-synced) | `reels-avatar` |
| Edit the reel: shots, captions, render, checks | `reels-edit` |
| Change colours, fonts, captions, music level, rules | `reels-brand` |

## Flow for one reel
`python tools/new_reel.py reels/<name>` -> script (`reels-script`) -> he records -> `reels-audio` steps 1-3 ->
avatar from `audio/voice_final.wav` (`reels-avatar`) -> music (`reels-audio` step 4) -> `reels-edit`.

## Folders
```
brand/        design.json, design.md, about_me.md
tools/        denoise, transcribe, clean_cut, avatar_sync, mix_music, new_reel; reel_kit/ (the engine)
reels/        one folder per reel (stays on your computer, ignored by git)
music/        your licensed background tracks      sfx/  your own optional sound effects
examples/     a full example shot plan
```

## Tools
Python 3.10+, FFmpeg, Node.js 22+ and HyperFrames (`npx --yes hyperframes@0.8.226`). On Windows run scripts with
`python`, not `python3`.
