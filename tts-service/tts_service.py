from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from queue import Queue
import subprocess
import time
import json
import os

app = FastAPI()

MODELS_DIR = "/models"
DEFAULT_VOICE = "en_US-ryan-high"

# Queue for incoming TTS requests
queue = Queue()


class TTSRequest(BaseModel):
    text: str
    voice: str | None = DEFAULT_VOICE


# ---------------------------------------------------------
# Load sample rate from Piper model config
# ---------------------------------------------------------
def get_sample_rate(voice: str) -> int:
    cfg_path = os.path.join(MODELS_DIR, f"{voice}.onnx.json")
    try:
        with open(cfg_path, "r") as f:
            cfg = json.load(f)
        return cfg.get("audio", {}).get("sample_rate", 22050)
    except Exception:
        return 22050  # safe fallback


# ---------------------------------------------------------
# WAV header for infinite streaming
# ---------------------------------------------------------
def wav_header(sample_rate=22050, bits_per_sample=16, channels=1):
    byte_rate = sample_rate * channels * bits_per_sample // 8
    block_align = channels * bits_per_sample // 8

    header = b"RIFF" + (0xFFFFFFFF).to_bytes(4, "little")
    header += b"WAVEfmt " + (16).to_bytes(4, "little")
    header += (1).to_bytes(2, "little")  # PCM
    header += (channels).to_bytes(2, "little")
    header += (sample_rate).to_bytes(4, "little")
    header += (byte_rate).to_bytes(4, "little")
    header += (block_align).to_bytes(2, "little")
    header += (bits_per_sample).to_bytes(2, "little")
    header += b"data" + (0xFFFFFFFF).to_bytes(4, "little")
    return header


# ---------------------------------------------------------
# Piper generator (raw PCM)
# ---------------------------------------------------------
def piper_generate(text: str, voice: str):
    cmd = [
        "piper",
        "--model", f"{MODELS_DIR}/{voice}.onnx",
        "--config", f"{MODELS_DIR}/{voice}.onnx.json",
        "--output_raw"
    ]

    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    proc.stdin.write(text.encode("utf-8"))
    proc.stdin.close()

    while True:
        chunk = proc.stdout.read(4096)
        if not chunk:
            break
        yield chunk

    proc.wait()


# ---------------------------------------------------------
# Persistent audio stream
# ---------------------------------------------------------
def audio_stream():
    sample_rate = get_sample_rate(DEFAULT_VOICE)

    # Send WAV header once
    yield wav_header(sample_rate=sample_rate)

    silence = b"\x00\x00" * int(sample_rate * 0.01)  # 10ms silence

    while True:
        if queue.empty():
            yield silence
            time.sleep(0.01)
            continue

        req = queue.get()
        for chunk in piper_generate(req.text, req.voice):
            yield chunk


# ---------------------------------------------------------
# API endpoints
# ---------------------------------------------------------

@app.post("/trigger")
async def trigger(req: TTSRequest):
    queue.put(req)
    return {"status": "queued"}


@app.get("/stream")
async def stream():
    return StreamingResponse(audio_stream(), media_type="audio/wav")