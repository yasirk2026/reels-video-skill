---
name: reels-edit
description: Make a vertical Instagram Reel (1080x1920) in code from Yasir's own recorded voice and an AI avatar of him, with real proof screens (Search Console, ChatGPT and Google answers, screenshots), word-by-word captions and subtle background music, in a live talking-to-camera style, rendered with HyperFrames. Use when he says "make the reel", "edit this reel", "turn this script/voiceover into a video", or drops a voiceover, an avatar video or screenshots for a new reel.
---

# Make a reel

You edit Yasir's reels in code. He talks (his real voice), his avatar is on screen, and real screens prove the point.
The result should feel like a creator talking live to camera with quick proof pop-ups, not an infographic read aloud.

Engine: [HyperFrames](https://github.com/heygen-com/hyperframes) (HTML to MP4, `npx --yes hyperframes@0.8.226`).
`tools/reel_kit/build.py` writes the whole HyperFrames project from `reels/<name>/shots.py`. If HyperFrames or
Node 22+ is missing, stop and send him to its repo; never install it for him without asking.

## Before anything
1. Read `brand/design.md` and `brand/about_me.md`. Every colour, font and rule comes from there.
2. Check what's ready in `reels/<name>/` (`python tools/new_reel.py reels/<name>` makes the folder):
   - `script.txt`: no script yet? Use the `reels-script` skill first.
   - `audio/voice_final.wav` + `audio/words_final.json`: no? Run the `reels-audio` skill (clean, cut fillers).
   - `audio/words_final.json` spellchecked (`reels-audio`, step 3b)? Captions come straight from it.
   - `assets/avatar.mp4` + `audio/avatar_offset.json`: no? Run the `reels-avatar` skill (default: the free coded
     3D presenter, `python tools/make_3d_avatar.py reels/<name>`). It must be made from `voice_final.wav`.
   - `audio/soundtrack.wav`: the voice with music under it (`reels-audio`, step 4). Without it the reel has no music.
   - Screens: ask which screenshots or recordings he has for each proof line (Search Console, ChatGPT, Google,
     his sites). Put them in `assets/screens/` and `assets/pops/`. Ask, never guess, with options (best guess first).
   - Educational reel (not about client results)? You may make clean editorial mockups of generic vs honest
     local-business pages yourself: `python tools/make_mockups.py reels/<name>` writes them to `assets/screens/`
     (next section).
3. Read the script line by line and decide one visual per beat (next section). Show him the plan as a short
   table (line, layout, what's on screen) when anything is unclear.

## Plan the shots (shots.py)
Kinds, layouts and every option: `tools/reel_kit/KINDS.md`. The pattern that gives the live feel:
- **0-1 s hook:** his face plus the hook's own words big (`words`, layout `talk`). No intro, no logo.
- **Face, proof, face:** after every proof screen (`split`), cut back to his face (`talk`). Keep the avatar on screen
  at least 60% of the reel (build.py warns below that). Use `full` (no face) rarely.
- **Something changes every 2-4 s:** a cut, a `punch_at` on the stressed word, a `pop` card, a mark landing.
- **Proof is literal:** show the exact thing the line names: the real Search Console card, the real ChatGPT answer,
  the real Google result. Prefer his real screenshot (`screen`) over a re-drawn one (`gsc`, `chat`, `aio`, `serp`).
- **Real numbers only.** Every number on screen comes from his screenshot or export, or a named source. If a line
  needs a number he hasn't given, ask.
- **His words on screen:** `words` and `sticker` use his exact script words, never a paraphrase. Big-word screens:
  3-4 per reel at most.
- **General across niches:** if a reel shows one niche's example, the next example or the ending widens it
  (dentists, therapists, clinics, law firms, roofers, plumbers...).
- **End:** the call to action (`cta`): his free audit, "Link in bio" or "DM me AUDIT".
- **With the coded 3D avatar:** use `layout="split"` for `words` (size 86-102) and `cta`, so text sits on the cream
  card and never over the avatar's head or eyes. Make sure the hook's words are on screen from the first frame.

The rhythm that worked best on the first reel (14 shots, about 56-65 s, avatar on screen 100% of the time):
`split words` hook at 0.0 s (maroon pill on the stressed word) -> `talk` (punch_at) -> `split chat` (3 real client
questions) -> `talk` -> `split screen` (generic law firm hero, crossed out) -> `split screen` (generic dentist hero,
crossed out) -> `talk` -> `split screen` (honest clinic Q&A page) -> `talk` -> `split chat` (ChatGPT quoting the honest
page) -> `talk` -> `split words` ("20-FIELD FORM? NOPE.") -> `talk` -> `split cta` ("Free SEO, GEO & AEO audit" /
"Link in bio" / "or DM me AUDIT").

## Website mockups (educational reels)
When the reel teaches something rather than showing a client's results, you're authorized to generate editorial
browser mockups of a generic page vs an honest page for local businesses (dentists, law firms, clinics, roofers,
plumbers) with `tools/make_mockups.py`, in his palette (#F7EFE7, #FFF9F3, #EAD9C6, #4A0F14):
- Generic hero: red X / "NO REAL ANSWERS" / "EVERY FIRM SAYS THIS" stamps. Honest page: a clean side-by-side Q&A guide.
- Invented business names and `example.com` addresses only, never a real business or a real competitor's site.
- The mockup is the page only: the `screen` kind already draws the browser window, so a mockup with its own browser
  bar shows two address bars.
- Never invent analytics, Search Console numbers or performance stats, in a mockup or anywhere else.

## Build, check, render
1. `python tools/reel_kit/build.py reels/<name>`: read every `!` warning and fix it (phrases not found, long holds,
   text too wide, missing files, avatar share).
2. `python tools/reel_kit/storyboard.py reels/<name>` and show him `storyboard/storyboard.jpg`. Check yourself
   first: the face is framed well in `split` and `pip` (else change `FACE_Y` in shots.py), no text sits under
   Instagram's buttons, captions don't cover a mark. Wait for his go. Change what he flags, rebuild, show again.
3. Render: `cd reels/<name>/project && npx --yes hyperframes@0.8.226 check && npx --yes hyperframes@0.8.226 render . -o ../renders/<name>_v01.mp4`.
   Never overwrite a render: v02, v03.
4. Check the render before showing it:
   - Grab frames at every cut (`ffmpeg -ss <t> -i render.mp4 -frames:v 1 cut_<t>.png`) and look at them: no blank
     frames, no overlaps, text inside its box, marks on their target, lips moving with the words.
   - `python tools/reel_kit/final_check.py reels/<name> reels/<name>/renders/<name>_v01.mp4`: every word still
     heard over the music, loudness about -14 LUFS, size 1080x1920.
   - Look at the avatar's hands in those stills at phone size: a single raised finger must read as pointing (index
     finger, thumb visible), never as a rude gesture.
   - Then hand it over with what changed. With a realistic avatar (HeyGen, Hedra), remind him to turn on Instagram's
     AI label (see `reels-avatar`).

## Rules
- His voice is never pitch-shifted, EQ'd, compressed or "enhanced". Only noise reduction, cut fillers, plain volume
  and the approved pitch-preserving 1.3x pace from clean_cut.py. Never speed anything up again in the edit.
- Music stays subtle: about 20 dB under the voice. If he says it's too loud or quiet, change `--under` by 2-3 dB.
- No flashy transitions (spins, glitches, star wipes), no shaky cam, no flashing, one thing animating at a time.
- No whoosh on every cut. Sound effects only from his own files in `sfx/`, only on a pop-up.
- Captions stay on (most people watch muted). Keep text out of Instagram's covered areas (KINDS.md, Safe areas).
- Only media he has the rights to: his screenshots and recordings, his avatar, licensed music. Never clips from
  another creator's video.
- Re-drawn screens (`gsc`, `chat`, `aio`, `serp`) are illustrations of his real data. Never put a brand logo on them.

## After his notes
Write each note as a dated rule at the bottom of `brand/design.md` (and `design.json` if a value changed), so the
next reel starts with it. Then rebuild only what changed.
