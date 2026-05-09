from anthropic import Anthropic

from ..config import settings
from ..prompts import build_system_prompt

_client: Anthropic | None = None


def _get_client() -> Anthropic:
    global _client
    if _client is None:
        if not settings.anthropic_api_key:
            raise RuntimeError("ANTHROPIC_API_KEY is not set")
        _client = Anthropic(api_key=settings.anthropic_api_key)
    return _client


def answer(doc_text: str, history: list[dict], user_message: str) -> str:
    """Call Claude Haiku with the document as system prompt + chat history.

    History: list of {"role": "user"|"assistant", "content": str} ordered oldest-first.
    Prompt caching is applied to the system block since doc_text is reused
    across many turns of the same session.
    """
    client = _get_client()
    system_text = build_system_prompt(doc_text)

    messages = [{"role": m["role"], "content": m["content"]} for m in history]
    messages.append({"role": "user", "content": user_message})

    resp = client.messages.create(
        model=settings.anthropic_model,
        max_tokens=512,
        system=[
            {
                "type": "text",
                "text": system_text,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=messages,
    )

    parts = [b.text for b in resp.content if getattr(b, "type", None) == "text"]
    return "".join(parts).strip() or "(no response)"
