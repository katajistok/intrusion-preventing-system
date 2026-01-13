FROM python:3.11-slim

RUN apt update && apt install -y \
    libjpeg62-turbo-dev \
    && rm -rf /var/lib/apt/lists/*

RUN pip install fastapi uvicorn pillow

WORKDIR /app
COPY app.py /app/app.py

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]