import requests
import os

NIM_BASE_URL = os.getenv("NIM_BASE_URL", "http://nim-llm:8000/v1")
MODEL = os.getenv("NIM_MODEL", "google/gemma-3-1b-it")

def call_nim(system_prompt: str, user_prompt: str) -> str:
    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt.strip()
            },
            {
                "role": "user",
                "content": user_prompt.strip()
            }
        ],
        "temperature": 0.1,
        "max_tokens": 200,

        # Safe to include – ignored if NIM doesn't support it
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "intrusion_response",
                "schema": {
                    "type": "object",
                    "properties": {
                        "summary": { "type": "string" },
                        "spoken_message": { "type": "string" },
                        "recommended_action": {
                            "type": "string",
                            "enum": ["warn", "escalate"]
                        }
                    },
                    "required": [
                        "summary",
                        "spoken_message",
                        "recommended_action"
                    ],
                    "additionalProperties": False
                }
            }
        }
    }

    response = requests.post(
        f"{NIM_BASE_URL}/chat/completions",
        json=payload,
        timeout=30
    )

    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]