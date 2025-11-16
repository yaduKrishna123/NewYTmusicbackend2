# from pytubefix import YouTube
# import ssl
# import sys

# ssl.get_default_verify_paths()
# import platform

# from pytubefix import YouTube

# def get_audio_download_url(url):
#     yt = YouTube(url)
#     audio = yt.streams.filter(only_audio=True).first()
#     return audio.url

# url = input("Enter YouTube URL: ").strip()
# print(get_audio_download_url('https://youtu.be/nNUYfQu7vCY?si=DfiHvQN8yhsfejzS'))

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from pytubefix import YouTube
import os
import subprocess
import uuid

app = FastAPI()

def download_as_mp3(url):
    yt = YouTube(url)
    audio = yt.streams.filter(only_audio=True).first()

    if not audio:
        raise RuntimeError("No audio stream available.")

    temp_name = f"temp_{uuid.uuid4()}"
    mp3_name = f"output_{uuid.uuid4()}.mp3"

    out_file = audio.download(filename=temp_name)

    subprocess.run([
        "ffmpeg",
        "-y",
        "-i", out_file,
        "-vn",
        "-acodec", "libmp3lame",
        "-ab", "192k",
        mp3_name
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    os.remove(out_file)

    return mp3_name


@app.post("/convert")
async def convert_audio(url: str, background_tasks: BackgroundTasks):
    try:
        mp3_file = download_as_mp3(url)

        # schedule deletion AFTER the response is sent
        background_tasks.add_task(os.remove, mp3_file)

        return FileResponse(
            mp3_file,
            media_type="audio/mpeg",
            filename="audio.mp3"
        )

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
