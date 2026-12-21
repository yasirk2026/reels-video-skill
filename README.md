# reels-video-skill

**Give it your voice. Get back a vertical Reel with your avatar, real proof screens, captions and subtle music.**

Skills and tools that let Antigravity, Claude Code or Codex edit Instagram Reels in code, for an SEO and AI-search
creator: your own recorded voice (never changed), your AI avatar talking on screen, Search Console / ChatGPT /
Google proof screens, word-by-word captions and background music sitting quietly under your voice.
Built on [ytb-edit-kit](https://github.com/Mohcen56/ytb-edit-kit) by Mo (MIT), see [CREDITS.md](CREDITS.md).

## How one reel gets made
| Step | What happens | Skill |
|---|---|---|
| 1. Script | A 30-60 s script in your talking voice, with `[SHOW: ...]` cues for proof screens | `reels-script` |
| 2. Record | You record on your phone; it goes in `reels/<name>/audio/voice_raw.m4a` | |
| 3. Clean | Noise down, "um"/"uh" and fumbled takes cut, long pauses shortened, plain volume | `reels-audio` |
| 4. Avatar | The free coded 3D presenter, lip-synced to your cleaned voice (or HeyGen/Hedra), sync checked | `reels-avatar` |
| 5. Music | A licensed calm track about 20 dB under your voice, louder in pauses | `reels-audio` |
| 6. Edit | Shot plan, storyboard first, render with HyperFrames, the agent checks its own render | `reels-edit` |

## Install
1. **Python 3.10+**, **FFmpeg** (Windows: `winget install Gyan.FFmpeg`), **Node.js 22+**.
2. **HyperFrames**, the free engine that renders the video: see [github.com/heygen-com/hyperframes](https://github.com/heygen-com/hyperframes).
   The kit runs it with `npx --yes hyperframes@0.8.226`.
3. In this folder: `pip install -r requirements.txt` (faster-whisper downloads its speech model on first use).
4. Open the folder in **Antigravity** (it reads `.agents/skills/`; tell it to read `GEMINI.md` first),
   **Claude Code** (`.claude/skills/`) or **Codex** (`AGENTS.md`), and say: `make a reel from this script`.

Changed a skill? Edit it in `.agents/skills/`, then run `python tools/sync_skills.py` so Claude Code gets the same.

## What it can put on screen
Your avatar full screen, or under a proof screen, or in a small round bubble · big words on your exact spoken words ·
your screenshots and screen recordings with one marked spot and a zoom · a re-drawn Search Console card with your real
numbers · a ChatGPT-style chat · Google results and AI Overview · checklists · before/after · a counting number ·
pop-up proof cards · the free-audit ending. All in your colours. Details: [tools/reel_kit/KINDS.md](tools/reel_kit/KINDS.md).
A full example plan: [examples/general-hook/shots.py](examples/general-hook/shots.py).

## Rules it follows
- Your voice is never pitch-shifted or "enhanced"; the only pace change is a pitch-preserving 1.3x.
- Your words on screen, real numbers only.
- Your avatar on screen most of the time, so it feels like you talking, not a slideshow.
- Only media you have the rights to. Turn on Instagram's AI label when you post an avatar reel.

MIT licence, see [LICENSE](LICENSE).
