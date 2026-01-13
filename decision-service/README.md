# Decision Service

The Decision Service is responsible for interpreting events from the Vision Service and determining how the system should react. It evaluates whether a detected person represents a potential threat, selects the appropriate response level, and produces natural‑language text describing what should be said. This service outputs **text only**; audio generation is handled by downstream components.

## Overview

The Decision Service receives structured events from the Vision Service (or any compatible source) and applies rule‑based or model‑based logic to decide how the system should respond. It determines:

- Whether the event represents a threat
- How aggressive or calm the response should be
- What message should be spoken by the audio subsystem

The service exposes a simple HTTP API and is designed to run standalone or as part of the full intrusion‑prevention system.

## Key Features

- Receives person‑detection events from the Vision Service
- Evaluates threat level based on configurable logic
- Generates natural‑language text responses
- Supports multiple escalation levels (calm → assertive → aggressive)
- Integrates with NIM for high‑quality language generation
- Stateless and easy to scale horizontally
- Fully containerized for consistent deployment

## NIM Integration

The Decision Service uses **NVIDIA NIM** as its language‑generation backend. NIM provides a fast, containerized inference runtime optimized for NVIDIA GPUs. The Decision Service sends a compact prompt to NIM, and NIM returns the final natural‑language message that will be spoken to the intruder.

This integration allows the Decision Service to produce:

- Human‑like, natural responses
- Context‑aware escalation levels
- Consistent phrasing across different threat scenarios

### Why Gemma‑3‑1B‑IT?

The system uses **google/gemma‑3‑1b‑it**, which is a small, instruction‑tuned model that performs well on limited GPU resources. It is a good match for the testing hardware (NVIDIA RTX A1000) because:

- The model is lightweight and fits comfortably in GPU memory
- It provides fast inference even on mid‑range GPUs
- It delivers surprisingly strong instruction‑following and conversational quality for its size
- It keeps latency low, which is important for real‑time security responses

This makes it ideal for on‑premise, low‑power, air‑gapped deployments.

## Integration With Other Services

The Decision Service is designed to work closely with:

- **NIM** — for generating natural‑language responses
- **Photo Service** — provides visual context and evidence that can influence escalation logic
- **TTS Service** — converts the generated text into spoken audio for real‑time warnings

Together, these services form a pipeline:

Vision → Decision → TTS (and optionally Photo)

This modular design keeps each component simple, testable, and replaceable.

## Purpose in the Bigger Picture

In the full intrusion‑prevention system, the Decision Service acts as the **brain** of the operation.
Its purpose is to:

- Interpret raw detection events
- Decide how serious the situation is
- Produce a human‑like message that feels natural and authoritative
- Coordinate with other services to escalate appropriately

Without this service, the system would only detect people — it would not know *how* to respond.

## Dependencies

The Decision Service has minimal dependencies:

- No hardware dependencies
- Optional Vision Service (for real detection events)
- Optional Photo Service (for context)
- Optional TTS Service (for audio output)
- NIM (for language generation)
- Docker for containerized execution

There are no external cloud dependencies. All logic runs locally.

## Air‑Gapped Environments

The Decision Service can run fully in an **air‑gapped environment**.
It does not require:

- Internet access
- External APIs
- Cloud‑based inference

All decision logic and NIM inference run locally.
If building inside an air‑gapped environment, ensure:

- Docker base images are available locally
- NIM containers are available locally

Once built, the container runs without any network connectivity.

## Build Image

```
docker build . --tag decision-service
```


## Run Decision Service Separately

```
docker run -p 8080:8080 decision-service
```

This exposes the service on port `8080` for local testing or integration with other components.