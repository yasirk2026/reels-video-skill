# Reels design system (Yasir K)

Started 2026-12-21. Every reel follows this file. When you lock a new rule, add it at the bottom with the date.

## Look
- **Colours:** maroon and cream, from your Dec 2026 graphics. Background #F7EFE7, cards #FFF9F3, text #4A0F14,
  accent #6B1E24, soft accent #EAD9C6. Red is not a brand colour; red crosses and green checks are fine as signals.
  (Check these against yasirk.com and change design.json if the site uses other values.)
- **Fonts:** Poppins ExtraBold for big words and captions, Inter for body text, JetBrains Mono for URLs.
- **Captions:** on, up to 3 words at a time, the spoken word on a maroon pill. Placed where Instagram's buttons
  and caption never cover them.

## Feel
- A person talking live, not a slideshow. Your avatar is on screen most of the reel (aim for 60% or more).
- Real screens are the proof: Search Console, ChatGPT and Google answers, your own sites.
- Something changes every 2-4 seconds: a cut back to your face, a punch-in on a stressed word, a screen pop-up.
- General across all your niches: examples rotate between dentists, therapists, clinics, law firms, roofers,
  plumbers and other local businesses. Never one niche only.

## Sound
- Your own voice, never pitch-shifted, EQ'd, compressed or AI-"enhanced". Only noise reduction, cut fillers, plain
  volume and the pitch-preserving 1.3x pace (see Changes, 2026-12-21).
- Subtle background music about 20 dB under your voice, a little louder in pauses. Calm, no lyrics.
- No whoosh on every cut (Dec 18: it sounded like a harsh breath on each frame change). Sound effects only if you
  add your own files to sfx/, and only on a pop-up.

## Never
- Infographic-style slides read aloud; a whole reel of graphics with no face.
- Numbers that aren't real: every figure on screen comes from your own screenshot, export or a named source.
- Flashy transitions (spins, glitches, star wipes), shaky cam, flashing.
- Clips cut from another creator's video, or music you don't have the rights to.

## Changes
2026-12-21 (learned on the first full reel, ai-answers-honest-pages, v01 to v03):
- **Avatar:** the coded 3D stage-presenter avatar (`tools/make_3d_avatar.py`) is the default, free workflow; HeyGen or
  Hedra stay as a paid option. Look: matched to Yasir's headshot (tapered head and jaw, textured swept-forward dark
  hair, dark rectangular glasses, soft feathered short beard, cream collared shirt under a maroon #4A0F14 / #26070A
  overshirt). No circle or ring behind the head: a warm cream-to-sand spotlight with a soft edge vignette only.
- **Avatar motion:** dead-centre eye contact (yaw 0, gaze 0) on every `talk` shot. On `split` shots the head turns,
  the eyes look up and the hands point up at the proof screen; both hands open on the `cta`. Lips follow the voice's
  loudness at 30 fps, with blinks about every 3.5 s, brow lifts on stressed words, breathing and small nods.
- **Mockups:** educational reels (not client results) may use clean editorial browser mockups of generic vs honest
  local-business pages made with `tools/make_mockups.py`, in this palette (#F7EFE7, #FFF9F3, #EAD9C6, #4A0F14), with
  red X / "NO REAL ANSWERS" / "EVERY FIRM SAYS THIS" stamps on generic heroes. Still never invent analytics, Search
  Console numbers or performance stats.
- **Pace:** pitch-preserving 1.3x speed (FFmpeg atempo) is the default reel pace. 1.0x felt too slow, 1.5x a bit too
  fast. Applied in clean_cut.py before the avatar and music, so lips, captions and music stay locked.
- **No dead air:** the reel starts on the first spoken word. Gaps between sections and before transitions or the CTA
  are tightened to about 0.15-0.25 s (default 0.2 s) with 10 ms fades, so the avatar never pauses and stares.
- **Captions:** spellcheck `audio/words_final.json` before every build (ChatGPT, law firm, DM me AUDIT...).
- **Layouts with the coded avatar:** `words` (size 86-102) and `cta` use `layout="split"`, so text sits on the cream
  card above the avatar's head. CTA text on the cream card is dark (#4A0F14, sub-line #6B1E24), no shadow.
- **Music:** `--under 20 --duck 5`, mix at -14 LUFS, track looped to fit. Kept as is.
