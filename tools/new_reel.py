# Start a new reel: python tools/new_reel.py reels/<name>
# Makes audio/ (your recording goes here as voice_raw.m4a), assets/ (avatar.mp4, screenshots, recordings),
# renders/, a script.txt and a starter shots.py.
import pathlib, shutil, sys
KIT = pathlib.Path(__file__).resolve().parent / "reel_kit"
R = pathlib.Path(sys.argv[1])
for d in ("audio", "assets/screens", "assets/pops", "renders"): (R / d).mkdir(parents=True, exist_ok=True)
if not (R / "shots.py").exists(): shutil.copy(KIT / "shots_template.py", R / "shots.py")
if not (R / "script.txt").exists(): (R / "script.txt").write_text("", encoding="utf8")
print(f"""ready: {R}
next:
  1. paste the script into {R / 'script.txt'} and put your recording in {R / 'audio'} as voice_raw.m4a
  2. python tools/denoise.py {R}            (skip if the voice is already clean: then use 'off')
  3. python tools/transcribe.py {R}
  4. python tools/clean_cut.py {R}          (1.3x pace), then spellcheck audio/words_final.json
  5. write {R / 'shots.py'}, then python tools/make_3d_avatar.py {R}  (or a HeyGen/Hedra avatar.mp4)
     and python tools/avatar_sync.py {R}
  6. python tools/mix_music.py {R} music/<track>.mp3
  7. educational reel? python tools/make_mockups.py {R}; then build, storyboard, render, final check""")
