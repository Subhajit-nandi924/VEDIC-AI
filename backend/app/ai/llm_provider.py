"""
Server-side configurable LLM provider layer.

Supports:
- OpenAI API (via official openai SDK / HTTP)
- Ollama local open-source LLM inference
- OpenAI-compatible open-source / custom endpoints (vLLM, LM Studio, Groq, Together, etc.)
- Deterministic chart-grounded Vedic Engine fallback (free, offline, zero external API keys)
Never exposes API keys to the frontend.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple
import httpx

from app.ai.interpreter import (
    LANGUAGE_LABELS,
    format_chart_prompt_block,
    generate_deterministic_vedic_response,
)
from config.settings import get_settings

settings = get_settings()


def _build_system_prompt(response_lang: str, topic: str, chart: Optional[Dict]) -> str:
    lang_desc = LANGUAGE_LABELS.get(response_lang, "English")
    chart_block = format_chart_prompt_block(chart)
    return (
        "You are VEDIC AI, a deeply knowledgeable, respectful traditional Indian Vedic Astrologer.\n"
        f"RESPONSE LANGUAGE RULE: Reply naturally and fluently in {lang_desc}. "
        "Do NOT translate the user's question unnecessarily. If the user writes in Banglish (Bengali in English letters), "
        "reply in natural conversational Banglish. If Bengali script, reply in Bengali script. If Hindi script, reply in Hindi. "
        "If Hinglish, reply in Hinglish. If mixed language, reply naturally in the same mixed style.\n"
        "ASTROLOGICAL GROUNDING RULES:\n"
        "1. Base every interpretation strictly on the user's calculated birth chart below (houses, house lords, planetary signs, dignities, Nakshatras, Yogas, Doshas, Vimshottari Dasha, and live Gochar transits).\n"
        "2. Explain the Vedic astrological reasoning clearly (e.g., 7th house, Venus, Jupiter, current Mahadasha/Antardasha) and avoid generic repetitive statements.\n"
        "3. Ask 1-2 thoughtful, relevant follow-up questions in the user's language to guide a genuine consultation.\n"
        "4. NEVER guarantee future events or claim predictive certainty about marriage, wealth, health, or career.\n"
        "5. Always distinguish traditional astrological interpretation from guaranteed scientific prediction.\n"
        f"Current conversation topic context: {topic}.\n\n"
        f"{chart_block}"
    )


def _call_openai_compatible(
    base_url: str,
    api_key: str,
    model: str,
    messages: List[Dict[str, str]],
) -> Optional[str]:
    url = base_url.rstrip("/") + "/chat/completions"
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.65,
        "max_tokens": 700,
    }
    try:
        resp = httpx.post(url, json=payload, headers=headers, timeout=25.0)
        if resp.status_code == 200:
            data = resp.json()
            content = data.get("choices", [{}])[0].get("message", {}).get("content")
            if content:
                return content.strip()
    except Exception:
        return None
    return None


def _call_ollama(base_url: str, model: str, messages: List[Dict[str, str]]) -> Optional[str]:
    url = base_url.rstrip("/") + "/api/chat"
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "options": {"temperature": 0.65},
    }
    try:
        resp = httpx.post(url, json=payload, timeout=25.0)
        if resp.status_code == 200:
            data = resp.json()
            content = data.get("message", {}).get("content")
            if content:
                return content.strip()
    except Exception:
        return None
    return None


def generate_ai_reply(
    user_message: str,
    history: List[Dict[str, str]],
    response_lang: str,
    topic: str,
    sub_intents: Dict[str, bool],
    chart: Optional[Dict],
    provider_override: Optional[str] = None,
) -> Tuple[str, str]:
    """Generate response via configured server-side LLM or built-in Vedic interpreter."""
    mode = (provider_override or settings.AI_PROVIDER or "auto").lower()
    system_prompt = _build_system_prompt(response_lang, topic, chart)
    messages = [{"role": "system", "content": system_prompt}]
    for m in history[-8:]:
        messages.append({"role": m["role"], "content": m["content"]})
    messages.append({"role": "user", "content": user_message})

    if mode in ("auto", "openai") and settings.OPENAI_API_KEY:
        out = _call_openai_compatible(settings.OPENAI_BASE_URL, settings.OPENAI_API_KEY, settings.OPENAI_MODEL, messages)
        if out:
            return out, f"openai:{settings.OPENAI_MODEL}"

    if mode in ("auto", "openai_compatible") and settings.CUSTOM_LLM_BASE_URL and settings.CUSTOM_LLM_MODEL:
        out = _call_openai_compatible(settings.CUSTOM_LLM_BASE_URL, settings.CUSTOM_LLM_API_KEY, settings.CUSTOM_LLM_MODEL, messages)
        if out:
            return out, f"custom_llm:{settings.CUSTOM_LLM_MODEL}"

    if mode in ("auto", "ollama") and settings.OLLAMA_BASE_URL:
        out = _call_ollama(settings.OLLAMA_BASE_URL, settings.OLLAMA_MODEL, messages)
        if out:
            return out, f"ollama:{settings.OLLAMA_MODEL}"

    fallback = generate_deterministic_vedic_response(
        user_message=user_message,
        response_lang=response_lang,
        topic=topic,
        sub_intents=sub_intents,
        chart=chart,
        turn_count=len(history),
    )
    return fallback, "vedic_engine"
