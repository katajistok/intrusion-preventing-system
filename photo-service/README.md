# Photo Service

The Photo Service is responsible for capturing still images from a camera device and storing them as evidence. It is typically triggered by the Decision Service when a person has been detected and the system needs visual confirmation or documentation of the event. The service exposes a simple HTTP API for capturing and retrieving photos.

## Overview

The Photo Service provides an on‑demand interface for taking photos from a connected camera (usually `/dev/video0`). It captures a single frame, saves it to disk, and returns metadata about the stored image. Other services—such as the Decision Service or a gallery UI—can request photos at any time.

This service is designed to be lightweight, fast, and easy to integrate into the larger intrusion‑prevention system.

## Key Features

- Captures still images from a live camera feed
- Saves photos to a local directory for later review
- Provides an HTTP API for triggering captures
- Returns metadata (filename, timestamp, camera ID)
- Works alongside Vision and Decision Services
- Fully containerized for consistent deployment

## Purpose in the Bigger Picture

In the full intrusion‑prevention system, the Photo Service acts as the **evidence generator**.
Its purpose is to:

- Capture visual proof when a person is detected
- Provide the Decision Service with additional context
- Supply the gallery UI with images for review
- Support escalation logic (e.g., repeated detections, suspicious behavior)

Without this service, the system would detect people and respond verbally, but it would not store any visual evidence.

## Integration With Other Services

The Photo Service fits into the microservice architecture as follows:

- **Vision Service**
  Detects a person and triggers the Decision Service.

- **Decision Service**
  Determines whether a photo should be taken and calls the Photo Service API.

- **Photo Service**
  Captures and stores the image, returning metadata.

- **Gallery / UI**
  Displays stored photos for review.

This modular design keeps responsibilities clean and allows each service to evolve independently.

## Dependencies

The Photo Service depends on:

- A video device, typically `/dev/video0`
  - Any UVC‑compatible USB webcam works
- Optional Decision Service
  - Only required when photos are triggered automatically
- Docker for containerized execution

There are no external cloud dependencies. All photo capture and storage happen locally.

## Air‑Gapped Environments

The Photo Service can run fully in an **air‑gapped environment**.
It does not require:

- Internet access
- External APIs
- Cloud storage

All captured photos are stored locally on the host or inside the container volume.
If building inside an air‑gapped environment, ensure:

- Docker base images are available locally

Once built, the container runs without any network connectivity.

## Build Image

```
docker build . --tag photo-service
```


## Run Photo Service Separately

```
docker run -p 8090:8090 \
--device /dev/video0 \
photo-service
```

This exposes the service on port `8090` for local testing or integration with other components.