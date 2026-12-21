---
name: reels-brand
description: Set or change the look and rules of Yasir's reels - colours, fonts, captions, music level, pace and his never-list - in brand/design.json and brand/design.md, which the reel engine reads. Use when he wants to change how reels look or sound, when a colour or font is wrong, or when he gives a note that should apply to every future reel.
---

# Reel look and rules

`brand/design.json` holds the values the engine reads; `brand/design.md` explains them in plain words with dates.
They start from his Dec 2026 graphics (maroon and cream, Poppins + Inter). Never invent a style for him and never
copy another creator's look.

## Change something
1. Read both files and show him what's there now for the part he wants to change.
2. Ask one question at a time with 2-4 concrete options, your best guess first. For anything visual, show it:
   build a short test reel or a still (`python tools/reel_kit/build.py` + `storyboard.py`) with each option.
3. Write the choice to `design.json` (exact values) and add a dated line to `design.md` with one line of why.
   Keep the old value in the "Changes" section so the history stays readable.

## Keys the engine reads (design.json)
| Key | What it sets |
|---|---|
| `background`, `panel`, `text`, `accent`, `accent_soft`, `muted` | Page, cards, text and highlight colours |
| `good`, `bad` | Green check and red cross (signals, not brand colours) |
| `caption_text`, `caption_highlight`, `caption_highlight_text` | Caption colour and the pill behind the spoken word |
| `font_title`, `font_body`, `font_mono` | Google Fonts names with weight, e.g. "Poppins ExtraBold" |
| `captions`, `caption_words`, `caption_size` | Captions on/off, words shown at once (2-4), size in px (56-76) |
| `max_hold` | Longest a face or words shot may hold before build.py warns (seconds) |
| `music_under_db` | His preferred music level under the voice, passed to mix_music.py as `--under` |

The coded avatar's look and motion (hair, glasses, beard, shirt colours, spotlight background, eye contact, pointing)
live in `tools/make_3d_avatar.py`; the rules are in `reels-avatar` and `brand/design.md`. Change them there together.

## Checks
- Text on the background needs a contrast of at least 4.5:1; say the number when you suggest a colour.
- Captions must stay readable on top of the avatar: light text with a dark outline, or a solid pill.
- Red is not one of his brand colours.
