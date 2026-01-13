# Intrusion Prevention System (PoC)

![Status](https://img.shields.io/badge/status-proof--of--concept-blue)
![Docker](https://img.shields.io/badge/docker-compose-blue)
![NVIDIA](https://img.shields.io/badge/NVIDIA-GPU-green)
![License](https://img.shields.io/badge/license-MIT-lightgrey)
![Platform](https://img.shields.io/badge/platform-Ubuntu%2024.04-orange)

---

This project is a **proof-of-concept intrusion-prevention system** built using a modular microservice architecture.  
It demonstrates how a standard webcam, local GPU acceleration, and containerized services can work together to:

- Detect intruders
- Evaluate threat levels
- Capture photo evidence
- Generate natural-language warnings
- Deliver real-time spoken responses

The system is designed to be simple enough for experimentation, yet structured in a way that scales cleanly to **Docker Swarm** or **Kubernetes**.

---

## Architecture Overview

The system is composed of several small, focused microservices:

- **Vision Service** — Detects persons from a live camera feed
- **Decision Service** — Determines threat level and generates natural-language responses
- **Photo Service** — Captures still images for evidence
- **TTS Service** — Converts text into spoken audio
- **NVIDIA NIM** — GPU-accelerated language generation

Each service has a single responsibility and communicates over HTTP, keeping the system modular, testable, and scalable.

### Why this architecture?

- Independent development and testing per component
- GPU-heavy services can run on GPU nodes only
- Easy horizontal scaling (e.g. multiple cameras)
- Works on a single machine or distributed cluster
- Mirrors real-world edge + backend production setups

---

## Architecture Diagram

### High-level component architecture

```mermaid
flowchart LR
    subgraph Edge_Device[Edge Device / Server]
        VS[Vision Service]
        PS[Photo Service]
        TTS[TTS Service]
        DS[Decision Service]
    end

    CAM[(Webcam)]
    SPK[(Speakers)]
    NIM["NVIDIA NIM<br/>Gemma-3-1B-IT"]

    CAM --> VS
    VS -->|Detection Events| DS
    DS --> PS
    PS --> DS
    DS --> NIM
    NIM --> DS
    DS --> TTS
    TTS --> SPK
```

### Sequence Diagram

```mermaid
sequenceDiagram
    participant CAM as Webcam
    participant VS as Vision Service
    participant DS as Decision Service
    participant PS as Photo Service
    participant NIM as NVIDIA NIM
    participant TTS as TTS Service
    participant SPK as Speakers

    CAM->>VS: Video frames
    loop Detection
        VS->>VS: Person detection
        alt Person detected
            VS->>DS: Detection event
            DS->>PS: Capture photo
            PS-->>DS: Photo metadata
            DS->>NIM: Prompt + context
            NIM-->>DS: Generated message
            DS->>TTS: Speak
            TTS->>SPK: Audio output
        end
    end
```

---

## Hardware & Software

- **OS:** Ubuntu 24.04 LTS
- **GPU:** NVIDIA RTX A1000 (tested)
- **Container Runtime:** Docker & Docker Compose
- **GPU Support:** NVIDIA Container Toolkit
- **Camera:** UVC-compatible USB webcam

All inference runs **locally**, no cloud dependency at runtime.

---

## Microservices

### Vision Service
Real-time person detection from a webcam feed. Uses GPU acceleration when available.

### Decision Service
System brain. Evaluates events, decides threat level, and generates responses via NIM.

### Photo Service
Captures still images for evidence and escalation logic.

### TTS Service
Text-to-speech service for real-time spoken warnings.

### NVIDIA NIM
Runs `google/gemma-3-1b-it` for fast, high-quality, on-prem LLM inference.

---

## Quickstart

### Prerequisites

- Ubuntu 24.04 LTS
- NVIDIA GPU (recommended)
- NVIDIA drivers
- Docker
- Docker Compose
- NVIDIA Container Toolkit
- Webcam

### Install Docker

```bash
sudo apt update
sudo apt install -y docker.io
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER"
```

### Install Docker Compose

```bash
sudo apt install -y docker-compose
```

### Install NVIDIA Container Toolkit

```bash
sudo apt install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
```

Verify GPU access:

```bash
docker run --rm --gpus all nvidia/cuda:12.3.0-base nvidia-smi
```

---

## NVIDIA NIM Setup

```bash
docker login nvcr.io
docker pull nvcr.io/nim/gemma-3-1b-it:latest
```

Once pulled, NIM can run fully offline.

---

## Docker Compose

```bash
docker compose build
docker compose up
```

Detached:

```bash
docker compose up -d
```

Stop:

```bash
docker compose down
```

---

## Security Notes

⚠️ **Proof-of-concept only**

- Containers run as root
- No authentication or TLS
- Open internal APIs

Not suitable for public exposure.

---

## Future Improvements

- Authentication & authorization
- Multi-camera support
- Improved detection models
- More natural TTS
- Kubernetes scaling
- Metrics & observability

---

## Summary

This project demonstrates how a **GPU-accelerated, modular intrusion-prevention system** can be built using:

- Webcam input
- Local AI inference
- Containerized microservices
- Natural-language generation
- Real-time audio feedback

Designed for experimentation today and scalability tomorrow.
