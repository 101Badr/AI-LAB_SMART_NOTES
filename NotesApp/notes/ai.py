import os
from django.conf import settings
from google import genai


def summarize_note(body):
    if settings.AI_PRACTICE_MODE:
        return "This is a practice summary."

    client = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY")
    )

    response = client.models.generate_content(
        model=settings.AI_MODEL,
        contents=(
            "Summarize the following note clearly and briefly. "
            "Use plain text only. Do not use Markdown formatting."
            f"\n\n{body}"
        )
    )

    return response.text