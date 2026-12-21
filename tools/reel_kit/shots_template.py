# Shot plan for one reel. Each shot starts on the FIRST word of its "at" phrase, written exactly as the transcript
# has it (audio/words_final.json). One dict per visual change; something should change every 2-4 s.
# Kinds, layouts and options: tools/reel_kit/KINDS.md. Files are paths inside this reel's assets/ folder.

AVATAR = "avatar.mp4"   # your avatar video in assets/, made from audio/voice_final.wav
FACE_Y = 0.32           # where the face sits in the avatar video (0 = top, 1 = bottom); fix it after the storyboard
CAPTIONS = True

SHOTS = [
    # hook: face + big words, in the first second
    dict(at="first words of your hook", kind="words", lines=[["FIRST", "LINE"]], gold={"LINE"}),
    # dict(at="look at this", kind="screen", src="screens/gsc.png", label="search.google.com/search-console", mark=(120, 300, 500, 80), mark_at="impressions", zoom=1.5),
    # dict(at="so here's the thing", kind="talk", punch_at="thing"),
    # dict(at="want me to check yours", kind="cta", line="Free SEO + AI search audit", button="Link in bio", button_at="link"),
]
