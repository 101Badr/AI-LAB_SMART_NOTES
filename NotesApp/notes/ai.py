import os
import httpx2 as httpx
from django.conf import settings
from google import genai
from google.genai import errors, types


class AIError(Exception):
    pass


def summarize_note(body):
    if settings.AI_PRACTICE_MODE:
        return "This is a practice summary."

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise AIError("The API key is missing.")

    try:
        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=30000)
        )

        response = client.models.generate_content(
            model=settings.AI_MODEL,
            contents=(
                "Summarize the following note clearly and briefly. "
                "Use plain text only. Do not use Markdown formatting."
                f"\n\n{body}"
            )
        )

    except errors.APIError as error:
        if error.code in (400, 401, 403):
            raise AIError("Check your API key and settings.") from error

        if error.code == 429:
            raise AIError("Usage limit reached. Try again later.") from error

        if error.code == 404:
            raise AIError("The AI model is unavailable.") from error

        raise AIError("The AI service has a problem.") from error

    except httpx.TimeoutException as error:
        raise AIError("The AI took too long to respond.") from error

    except httpx.RequestError as error:
        raise AIError("Check your internet connection.") from error

    if not response.text or not response.text.strip():
        raise AIError("The AI returned an empty answer.")

    return response.text