FROM docker.io/nvidia/cuda:12.5.0-devel-ubuntu22.04

RUN apt update && apt install -y \
    python3 python3-pip \
    ffmpeg v4l-utils \
    libsm6 libxext6 libxrender1 \
    && rm -rf /var/lib/apt/lists/*

RUN pip install ultralytics opencv-python pyyaml requests

WORKDIR /app

COPY . /app

# Create photo directory
RUN mkdir -p /photos

COPY start.sh /start.sh
RUN chmod +x /start.sh

CMD ["/start.sh"]