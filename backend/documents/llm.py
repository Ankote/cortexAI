from django.conf import settings


def call_llm(system, prompt):
    """The only place that talks to an LLM."""
    if settings.LLM_PROVIDER == "fake":
        return "This is a fake answer. It uses source [1]."

    raise NotImplementedError("Real LLM not connected yet.")