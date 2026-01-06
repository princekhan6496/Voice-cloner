from TTS.api import TTS
import subprocess
import os

# ---- FIXED FFMPEG PATH (from where.exe) ----
FFMPEG_PATH = r"C:\Users\HP\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"

INPUT_AUDIO = "appyspeaker.m4a"
WAV_AUDIO = "appyspeaker.wav"
OUTPUT_AUDIO = "Bcloned_voice.wav"

TEXT = "हैप्पी टू सी यू हियर, आई ऐम रीडिंग दिस टेक्स्ट फॉर वॉइस क्लोनिंग."
if not os.path.exists(INPUT_AUDIO):
    raise FileNotFoundError("speaker.m4a not found in project folder")

# Convert M4A -> WAV
subprocess.run(
    [FFMPEG_PATH, "-y", "-i", INPUT_AUDIO, "-ac", "1", "-ar", "16000", WAV_AUDIO],
    check=True
)

# Load XTTS v2
tts = TTS(
    model_name="tts_models/multilingual/multi-dataset/xtts_v2",
    gpu=False
)

# Voice cloning
tts.tts_to_file(
    text=TEXT,
    speaker_wav=WAV_AUDIO,
    language="hi",
    file_path=OUTPUT_AUDIO
)

print("Voice cloning completed successfully")
print("Output file:", OUTPUT_AUDIO)
