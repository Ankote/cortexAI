import json
import urllib.error
import urllib.request
from django.conf import settings


class LLMError(Exception):
    """The LLM call failed: network, quota, bad key, or a blocked answer."""


def call_llm(system, prompt):
    """The only place that talks to an LLM."""
    if settings.LLM_PROVIDER == "fake":
        return "This is a fake answer. It uses source [1]."

    if settings.LLM_PROVIDER != "openai_compatible":
        raise ValueError(f"Unknown LLM_PROVIDER: {settings.LLM_PROVIDER}")

    url = f"{settings.LLM_BASE_URL}/chat/completions"
    payload = {
        "model": settings.LLM_MODEL,
        "temperature": 0,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
    }
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {settings.LLM_API_KEY}",
            "Content-Type": "application/json",
            "User-Agent": "cortexai/1.0",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.loads(response.read())
        content = data["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")[:300]
        raise LLMError(f"LLM request failed ({error.code}): {detail}") from error
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError, IndexError) as error:
        raise LLMError("LLM request failed or returned an unexpected answer") from error

    if not content:
        raise LLMError("The LLM returned no text.")
    return content