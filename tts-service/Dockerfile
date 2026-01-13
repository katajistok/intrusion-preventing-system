FROM python:3.12-slim

# System dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    wget \
    curl \
    tar \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

# Install Piper from PyPI
RUN pip install --no-cache-dir piper-tts

# Copy Piper models
COPY models /models

# Python dependencies
RUN pip install --no-cache-dir fastapi uvicorn pydantic

# Application
WORKDIR /app
COPY tts_service.py .

EXPOSE 5002

CMD ["uvicorn", "tts_service:app", "--host", "0.0.0.0", "--port", "5002"]