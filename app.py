from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from TTS.api import TTS
import subprocess
import os
import uuid
import threading
import time

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

FFMPEG_PATH = r"C:\Users\HP\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"

tts = TTS(
    model_name="tts_models/multilingual/multi-dataset/xtts_v2",
    gpu=False
)

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

MAX_AUDIO_MB = 10
MAX_AUDIO_SECONDS = 60


def cleanup_files(files):
    time.sleep(15)
    for f in files:
        if os.path.exists(f):
            os.remove(f)


@app.post("/clone")
async def clone_voice(
    text: str = Form(...),
    language: str = Form(...),
    audio: UploadFile = File(...)
):
    if not audio.filename:
        return JSONResponse({"error": "No audio file"}, status_code=400)

    uid = str(uuid.uuid4())

    input_audio = f"{UPLOAD_DIR}/{uid}_{audio.filename}"
    speaker_wav = f"{UPLOAD_DIR}/{uid}.wav"
    output_audio = f"{OUTPUT_DIR}/{uid}.wav"

    data = await audio.read()

    if len(data) > MAX_AUDIO_MB * 1024 * 1024:
        return JSONResponse(
            {"error": "Audio file too large (max 10MB)"},
            status_code=400
        )

    with open(input_audio, "wb") as f:
        f.write(data)

    subprocess.run(
        [
            FFMPEG_PATH,
            "-y",
            "-i", input_audio,
            "-t", str(MAX_AUDIO_SECONDS),
            "-ac", "1",
            "-ar", "16000",
            speaker_wav
        ],
        check=True
    )

    tts.tts_to_file(
        text=text,
        speaker_wav=speaker_wav,
        language=language,
        file_path=output_audio
    )

    threading.Thread(
        target=cleanup_files,
        args=([input_audio, speaker_wav],),
        daemon=True
    ).start()

    return FileResponse(
        output_audio,
        media_type="audio/wav",
        filename="cloned_voice.wav"
    )
