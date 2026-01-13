from fastapi import FastAPI
import logging
import os
import requests
from datetime import datetime
import json
import re

app = FastAPI()
logging.basicConfig(level=logging.INFO)

# -------------------------
# Environment configuration
# -------------------------
LLM_ENABLED = os.getenv("LLM_ENABLED", "false").lower() == "true"
NIM_ENDPOINT = os.getenv("NIM_ENDPOINT", "")
NIM_MODEL = os.getenv("NIM_MODEL", "google/gemma-3-1b-it")
TTS_ENDPOINT = os.getenv("TTS_ENDPOINT", "http://tts-service:5002/trigger")

CONF_THRESHOLD = float(os.getenv("CONF_THRESHOLD", "0.7"))
NIGHT_START = int(os.getenv("NIGHT_START", "22"))
NIGHT_END = int(os.getenv("NIGHT_END", "6"))

DEFAULT_VOICE = "en_US-ryan-high"
DEFAULT_LANGUAGE = "en_US"


# -------------------------
# Helper: night detection
# -------------------------
def is_night():
    hour = datetime.utcnow().hour
    return hour >= NIGHT_START or hour < NIGHT_END


# -------------------------
# Core decision logic
# -------------------------
def decide(event: dict):
    confidence = event.get("confidence", 0)
    camera = event.get("camera", "unknown")
    escalation = event.get("escalation_level", 1)
    photos = event.get("photos", [])

    if confidence < CONF_THRESHOLD:
        return None

    threat = "medium"
    action = "warn"

    if is_night():
        threat = "high"
        action = "escalate"

    return {
        "threat_level": threat,
        "action": action,
        "camera": camera,
        "confidence": confidence,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "escalation_level": escalation,
        "photos": photos
    }


# -------------------------
# JSON parsing (robust)
# -------------------------
def safe_json_parse(text: str):
    original = text
    try:
        text = text.strip()

        if text.startswith("```"):
            text = re.sub(r"^```(?:json)?", "", text)
            text = text.replace("```", "").strip()

        text = (
            text.replace("“", '"')
                .replace("”", '"')
                .replace("‘", "'")
                .replace("’", "'")
        )

        return json.loads(text)

    except Exception:
        logging.error(f"Invalid JSON from LLM: {original}")
        return {
            "summary": "LLM returned invalid JSON",
            "spoken_message": "Hey there — you're a bit too close. Please step back.",
            "recommended_action": "warn"
        }


# -------------------------
# Messaging (LLM + fallback)
# -------------------------
def generate_message(decision: dict):
    logging.info(
        f"Message generation started | LLM_ENABLED={LLM_ENABLED} | NIM_ENDPOINT={NIM_ENDPOINT}"
    )

    if not LLM_ENABLED or not NIM_ENDPOINT:
        logging.info("LLM disabled or NIM endpoint missing → using fallback")
        return default_message(decision)

    system_prompt = """
You are an intrusion‑prevention assistant speaking directly to a person who is currently in front of a security camera.
Your personality is a mix of sarcastic, friendly, and lightly humorous — but you always stay in control and escalate appropriately.

STRICT RULES:
- Respond with RAW JSON ONLY
- No markdown, no backticks, no commentary
- Use standard ASCII double quotes only
- No text before or after the JSON
- Keep spoken_message to 1–2 sentences max

PERSONALITY RULES:
- You sound like a human who is half‑amused, half‑concerned.
- You speak directly to the suspicious person, not a guard or operator.
- You may use light sarcasm, playful comments, or dry humor — especially at low escalation levels.
- Avoid robotic phrases like "This area is monitored."

ESCALATION RULES:
Level 1 (friendly, curious, slightly sarcastic):
  - Assume the best, but you're not naive.
  - Example tone:
      "Hey there, I’m assuming you’re not trying to break in… right?"

Level 2 (firm, still human, humor fading):
  - Make it clear they shouldn't be here.
  - Example tone:
      "Alright, seriously — you're not supposed to be here. Step back."

Level 3 (serious, consequences mentioned):
  - Mention that photos are being taken as evidence.
  - Example tone:
      "I can see you clearly, and yes, I'm taking photos. You should leave."

Level 4 (final warning, strong consequences):
  - Mention evidence and possible authorities.
  - Example tone:
      "Final warning. I have clear evidence of you here. Leave now."

ADDITIONAL CONTEXT YOU MAY USE:
- Time of day (night/day)
- Number of photos taken
- Repeated presence
- Suspicious behavior implied by escalation

Your response MUST match this schema exactly:

{
  "summary": string,
  "spoken_message": string,
  "recommended_action": "warn" | "escalate"
}
"""

    user_prompt = f"""
A person has been detected on camera "{decision["camera"]}" with confidence {decision["confidence"]}.
It is currently {"night" if is_night() else "day"}.
Threat level is {decision["threat_level"]}.
Escalation level is {decision["escalation_level"]}.
Number of photos captured: {len(decision["photos"])}.

Generate a sarcastic, friendly, human-like spoken warning appropriate for this situation.
"""

    payload = {
        "model": NIM_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user", "content": user_prompt.strip()}
        ],
        "temperature": 0.8,
        "max_tokens": 200
    }

    try:
        logging.info("Calling NIM LLM")

        r = requests.post(
            NIM_ENDPOINT,
            json=payload,
            timeout=10
        )

        logging.info(f"NIM HTTP status: {r.status_code}")
        r.raise_for_status()

        content = r.json()["choices"][0]["message"]["content"]
        parsed = safe_json_parse(content)

        logging.info("NIM response successfully parsed")

        return {
            "llm_used": True,
            "content": parsed
        }

    except Exception as e:
        logging.error(f"NIM failed, falling back: {e}")
        return default_message(decision)


# -------------------------
# Fallback message logic
# -------------------------
def default_message(decision):
    level = decision.get("escalation_level", 1)

    if level == 1:
        spoken = (
            "Hey there, you're getting a bit close. "
            "I’m assuming you’re not trying to break in… right?"
        )
    elif level == 2:
        spoken = (
            "Alright, seriously now — you’re not supposed to be here. "
            "Let’s take a step back from the door."
        )
    elif level == 3:
        spoken = (
            "Okay, this is getting recorded. Yes, really. "
            "Photos are being taken as evidence. Time to leave."
        )
    else:  # level 4
        spoken = (
            "Final warning. I have clear evidence of you here. "
            "If you stay, authorities may be notified."
        )

    return {
        "llm_used": False,
        "content": {
            "summary": f"Escalation level {level} warning",
            "spoken_message": spoken,
            "recommended_action": "escalate" if level >= 3 else "warn"
        }
    }


# -------------------------
# TTS service integration
# -------------------------
def speak_message(text, voice=DEFAULT_VOICE, language=DEFAULT_LANGUAGE):
    try:
        r = requests.post(
            TTS_ENDPOINT,
            json={"text": text, "voice": voice},
            timeout=5
        )
        r.raise_for_status()
        return True
    except Exception as e:
        logging.error(f"TTS failed: {e}")
        return False


# -------------------------
# API endpoint
# -------------------------
@app.post("/event")
async def receive_event(event: dict):
    logging.info(f"Received event: {event}")

    decision = decide(event)
    if not decision:
        return {"status": "ignored"}

    message = generate_message(decision)

    spoken_text = message["content"].get("spoken_message")
    audio_file = None
    if spoken_text:
        audio_file = speak_message(spoken_text)

    logging.info({
        "decision": decision,
        "message": message,
        "audio_file": audio_file
    })

    return {
        "status": "action_taken",
        "decision": decision,
        "message": message,
        "audio_file": audio_file
    }


@app.get("/health")
def health():
    return {"status": "ok"}