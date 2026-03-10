import os
import requests


API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = "models/gemini-2.5-flash"

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY missing")


def call_gemini(prompt: str) -> str:
    """
    Call Gemini API with a text prompt and return the generated text.
    """

    url = (
        "https://generativelanguage.googleapis.com/v1beta/"
        f"{MODEL}:generateContent?key={API_KEY}"
    )

    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [{"text": prompt}],
            }
        ]
    }

    response = requests.post(
        url,
        json=payload,
        timeout=60
    )
    response.raise_for_status()

    data = response.json()

    return data["candidates"][0]["content"]["parts"][0]["text"]
