"""Chiamate a Claude, con fallback lato server in caso di rifiuto."""
from __future__ import annotations

import json
import re

import anthropic

_client: anthropic.Anthropic | None = None

# consumo accumulato (per la dashboard): token e ricerche web
USAGE = {"input": 0, "output": 0, "ricerche_web": 0, "chiamate": 0}
PRICE_IN, PRICE_OUT, PRICE_SEARCH = 4 / 1e6, 20 / 1e6, 10 / 1000  # claude-opus-5-5, $ (stima)


def cost_usd() -> float:
    return round(USAGE["input"] * PRICE_IN + USAGE["output"] * PRICE_OUT
                 + USAGE["ricerche_web"] * PRICE_SEARCH, 4)


def reset_usage() -> None:
    for k in USAGE:
        USAGE[k] = 0


def client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic()  # legge ANTHROPIC_API_KEY
    return _client


def ask(model: str, system: str, prompt: str, *, schema: dict | None = None,
        web_search: bool = False, effort: str = "medium", max_tokens: int = 16000) -> str:
    """Restituisce il testo finale della risposta di Claude."""
    kwargs: dict = {
        "model": model,
        "max_tokens": max_tokens,
        "system": system,
        "messages": [{"role": "user", "content": prompt}],
        "thinking": {"type": "adaptive"},
        "output_config": {"effort": effort},
        "betas": ["server-side-fallback-2026-07-01"],
        "fallbacks": "default",
    }
    if schema is not None:
        kwargs["output_config"]["format"] = {"type": "json_schema", "schema": schema}
    if web_search:
        kwargs["tools"] = [{"type": "web_search_20260318", "name": "web_search", "max_uses": 6}]

    with client().beta.messages.stream(**kwargs) as stream:
        msg = stream.get_final_message()

    u = msg.usage
    USAGE["chiamate"] += 1
    USAGE["input"] += (u.input_tokens or 0) + (getattr(u, "cache_read_input_tokens", 0) or 0)
    USAGE["output"] += u.output_tokens or 0
    stu = getattr(u, "server_tool_use", None)
    USAGE["ricerche_web"] += (getattr(stu, "web_search_requests", 0) or 0) if stu else 0
    if msg.stop_reason == "refusal":
        raise RuntimeError("Claude ha rifiutato la richiesta")
    if msg.stop_reason == "max_tokens":
        print(f"Risposta tagliata (max_tokens={max_tokens})")
    return "".join(b.text for b in msg.content if b.type == "text")


def ask_json(model: str, system: str, prompt: str, schema: dict, **kw) -> dict:
    text = ask(model, system, prompt, schema=schema, **kw)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # di solito il ragionamento ha consumato tutti i token: un solo nuovo tentativo con più spazio
        print("Risposta JSON vuota o incompleta: riprovo con più token")
        kw["max_tokens"] = max(kw.get("max_tokens", 16000) * 2, 32000)
        return json.loads(ask(model, system, prompt, schema=schema, **kw))


def extract_json_block(text: str) -> dict:
    """Estrae l'ultimo blocco ```json ... ``` (usato quando c'è la ricerca web)."""
    blocks = re.findall(r"```json\s*(\{.*?\})\s*```", text, re.S)
    if blocks:
        return json.loads(blocks[-1])
    start, end = text.find("{"), text.rfind("}")
    return json.loads(text[start:end + 1])
