# Credits

This kit is built on **[ytb-edit-kit](https://github.com/Mohcen56/ytb-edit-kit)** by Mo, MIT licence
(copyright notice kept in LICENSE).

Taken or adapted from it:
- The way of working: skills plus small Python tools, a word-cued shot plan (`shots.py`), storyboard before render,
  the agent checking its own render, and notes saved as dated rules.
- `tools/transcribe.py` (word timings with faster-whisper), the pause-shortening and timestamp-remapping idea in
  `tools/clean_cut.py` (from `tighten.py`), the phrase matching, section split and HyperFrames project layout in
  `tools/reel_kit/build.py`, the Google Fonts download in `theme.py`, `storyboard.py` and `final_check.py`.

New here: vertical 1080x1920 layouts, the avatar track and its sync check, word-by-word captions, the reel shot kinds
(Search Console, ChatGPT, Google, AI Overview, list, versus, stat, pop-up, call to action), filler cutting,
voice-safe loudness, music mixing with ducking, and skills written for Yasir's reels.

Rendering: [HyperFrames](https://github.com/heygen-com/hyperframes) by HeyGen (Apache 2.0), installed separately.
Animation in the rendered pages: GSAP, loaded from its CDN.
