# TTS Service

The TTS Service is responsible for converting text into spoken audio. It receives natural‑language messages from the Decision Service (or any other source) and produces a playable audio file or audio stream. This service provides the actual voice output that the intrusion‑prevention system uses to warn intruders in real time.

## Overview

The TTS Service exposes an HTTP API that accepts text input and returns synthesized speech. It is designed to run standalone or as part of the full system. When integrated, the Decision Service generates the message, and the TTS Service transforms that message into audio that can be played through speakers or streamed to another device.

The service supports multiple voices and can be configured for different speaking styles depending on the scenario.

## Key Features

- Converts text into spoken audio
- Provides an HTTP API for generating speech
- Supports multiple voices and speaking styles
- Fast, low‑latency synthesis suitable for real‑time alerts
- Works independently or as part of the full system
- Fully containerized for consistent deployment

## Purpose in the Bigger Picture

In the full intrusion‑prevention system, the TTS Service acts as the **voice** of the system.
Its purpose is to:

- Deliver real‑time spoken warnings to intruders
- Make the system feel human, present, and authoritative
- Support escalation logic (calm → assertive → aggressive)
- Provide audible feedback for testing and debugging

Without this service, the system would detect people and decide what to say, but it would never actually speak.

## Integration With Other Services

The TTS Service fits into the microservice architecture as follows:

- **Vision Service**
  Detects a person and triggers the Decision Service.

- **Decision Service**
  Generates the natural‑language message.

- **TTS Service**
  Converts the message into audio.

- **Audio Output / Speaker System**
  Plays the synthesized speech.

This modular design keeps responsibilities clean and allows each service to be tested independently.

## Using the TTS Service Separately

The TTS Service can be used completely standalone.
This is useful for:

- Testing different voices
- Verifying audio quality
- Debugging latency
- Integrating speech into other projects

Example standalone usage:

```
curl -X POST http://localhost:8100/speak \
-H "Content-Type: application/json" \
-d '{"text": "Hello, this is a test message."}'
```


The service returns synthesized audio that can be saved or played directly.

## Dependencies

The TTS Service depends on:

- No hardware dependencies
  - Runs on any machine capable of running Docker
- Optional Decision Service
  - Only required when generating speech automatically
- Docker for containerized execution

There are no external cloud dependencies. All synthesis runs locally.

## Air‑Gapped Environments

The TTS Service can run fully in an **air‑gapped environment**.
It does not require:

- Internet access
- External APIs
- Cloud‑based speech services

All synthesis happens locally inside the container.
If building inside an air‑gapped environment, ensure:

- Docker base images are available locally

Once built, the container runs without any network connectivity.

## Build Image

```
docker build . --tag tts-service
```

## Run TTS Service Separately

```
docker run -p 8100:8100 tts-service
```

This exposes the service on port `8100` for local testing or integration with other components.