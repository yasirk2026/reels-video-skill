# Optional first step: gentle noise reduction for a phone recording. Skip it if the voice is already clean.
# usage: python tools/denoise.py reels/<name> [light|medium|off]
#   reads the first audio/voice_raw.* file, writes audio/voice.wav (48 kHz mono)
# light  = rumble cut below 70 Hz + mild FFT noise reduction (default, keeps the voice natural)
# medium = stronger reduction for fan/AC hum (can start to sound "underwater": listen before using it)
# off    = only converts the file to voice.wav
# Pitch, speed and tone are not changed.
import pathlib, subprocess, sys

R = pathlib.Path(sys.argv[1]); mode = sys.argv[2] if len(sys.argv) > 2 else "light"
raw = sorted((R / "audio").glob("voice_raw.*"))
if not raw:
    raise SystemExit(f"put your recording in {R / 'audio'} as voice_raw.m4a (or .mp3/.wav)")
af = {"light": "highpass=f=70,afftdn=nr=10:nf=-30:tn=1",
      "medium": "highpass=f=80,afftdn=nr=18:nf=-28:tn=1",
      "off": "anull"}[mode]
out = R / "audio" / "voice.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw[0]), "-af", af, "-ac", "1", "-ar", "48000", str(out)], check=True)
print(f"{raw[0].name} -> {out} ({mode})")
