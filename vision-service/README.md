# Vision Service

This is the Vision Service. It is responsible for detecting persons from a live video stream. The service reads frames from a webcam, performs real‑time inference, and emits events when a person is confidently detected. It can run standalone or as part of the full intrusion‑prevention system.

## Overview

The Vision Service continuously processes frames from a camera device (usually `/dev/video0`) and runs them through an optimized detection model. When a person is detected, the service logs the event and can optionally send a webhook to the Decision Service or any other HTTP endpoint.

The detection logic is configurable and designed to minimize false positives. GPU acceleration is used automatically when available; otherwise, the service falls back to CPU processing.

## Key Features

- Real‑time person detection from a live camera feed
- GPU acceleration (CUDA) with automatic CPU fallback
- Configurable detection thresholds
  - `PERSON_FRAMES_REQUIRED` – consecutive frames required
  - `CONF_THRESHOLD` – minimum confidence
  - `COOLDOWN_SECONDS` – cooldown between events
- Optional webhook integration for sending detection events
- Camera identification via `CAMERA_ID`
- Runtime logging of FPS, confidence, and detection events
- Fully containerized and easy to deploy

## Dependencies

The Vision Service depends on:

- A video device, typically `/dev/video0`
  - Any UVC‑compatible USB webcam works
- Optional GPU support
  - NVIDIA GPU + drivers + CUDA runtime
- Optional Decision Service
  - Only required when `WEBHOOK_ENABLED=true`
- Docker for containerized execution

There are no external cloud dependencies. All inference runs locally.

## Air‑Gapped Environments

The Vision Service can run fully in an air‑gapped environment.
It does not require:

- Internet access
- External APIs
- Cloud model downloads

All models and logic are bundled inside the container.
If building inside an air‑gapped environment, ensure:

- Docker base images are available locally
- GPU drivers (if needed) are installed on the host

Once built, the container runs without any network connectivity.

## Build Image

```
docker build . --tag vision-service
```

## Test‑Run Vision Service

```
docker run --gpus all \
--device /dev/video0 \
-e WEBHOOK_ENABLED=true \
-e PERSON_FRAMES_REQUIRED=3 \
-e COOLDOWN_SECONDS=5 \
-e CONF_THRESHOLD=0.65 \
-e CAMERA_ID=front-door \
--add-host=host.docker.internal:host-gateway \
-e EVENT_WEBHOOK_URL=http://host.docker.internal:8080/event \
vision-service
```