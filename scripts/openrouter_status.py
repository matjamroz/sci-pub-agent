"""OpenRouter: limity konta i szybki test modelu z .env."""
from __future__ import annotations

import sys
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import get_settings  # noqa: E402
from src.llm.client import LLMClient  # noqa: E402


def main() -> None:
    settings = get_settings()
    if not settings.llm_api_key or settings.llm_api_key.startswith("WKLEJ"):
        print("Brak klucza w .env (LLM_API_KEY).")
        sys.exit(1)

    key_resp = httpx.get(
        "https://openrouter.ai/api/v1/key",
        headers={"Authorization": f"Bearer {settings.llm_api_key}"},
        timeout=30,
    )
    key_resp.raise_for_status()
    data = key_resp.json().get("data") or {}
    free = data.get("free_model_daily_requests") or {}

    print("=== Limity (GET /api/v1/key) ===")
    print(f"Model w .env:     {settings.llm_model}")
    print(f"Fallbacki:        {settings.llm_fallback_models or '(brak)'}")
    print(f"Temperatura:      {settings.llm_temperature}")
    print(f"Darmowe dziś:     {free.get('used', '?')} / {free.get('limit', '?')} "
          f"(zostało: {free.get('remaining', '?')})")
    print(f"Usage dzisiaj:    {data.get('usage_daily', 0)} (kredyty, gł. płatne modele)")
    print(f"Usage łącznie:    {data.get('usage', 0)}")
    print(f"RAG max tokens:   {settings.llm_rag_max_tokens} (retry do 8000 gdy pusta odp.)")
    print(f"Min out tokens:   {settings.llm_min_output_tokens} (proste zapytania)")

    print("\n=== Test modelu (jedno krótkie zapytanie) ===")
    client = LLMClient()
    try:
        text = client.chat(
            [{"role": "user", "content": "Odpowiedz jednym słowem: OK"}],
            temperature=0,
            max_tokens=50,
        )
        print(f"Użyty model:      {client.model}")
        print(f"Odpowiedź:        {text!r}")
        print("Status:           działa")
    except Exception as exc:
        print(f"Status:           BŁĄD — {exc}")

    print("\n=== Test RAG (długi kontekst, jak w aplikacji) ===")
    rag_ctx = "\n\n".join(
        f"[{i}] Tytuł pracy {i} ({2018 + i})\nAbstrakt: opis matematyki i nauczania, cytat numer {i}."
        for i in range(1, 6)
    )
    rag_msgs = [
        {
            "role": "system",
            "content": "Odpowiadaj tylko na podstawie źródeł. Cytuj [n].",
        },
        {
            "role": "user",
            "content": (
                f"Pytanie: prace o matematyce\n\nŹRÓDŁA:\n{rag_ctx}\n\n"
                "Napisz 2–3 zdania po polsku."
            ),
        },
    ]
    rag_cap = settings.llm_rag_max_tokens
    try:
        for label, mt in [("rag", rag_cap), ("retry", 8000)]:
            if label == "retry":
                print(f"  (pusta przy {rag_cap} — próba 8000)")
            raw = client.chat(rag_msgs, temperature=0, max_tokens=mt)
            if raw.strip():
                print(f"Status RAG ({label}, max={mt}): OK, {len(raw)} znaków")
                print(f"  Fragment: {raw[:160]!r}…")
                break
        else:
            print("Status RAG: PUSTA odpowiedź — podnieś LLM_RAG_MAX_TOKENS w .env")
    except Exception as exc:
        print(f"Status RAG: BŁĄD — {exc}")

    fallbacks = [m.strip() for m in settings.llm_fallback_models.split(",") if m.strip()]
    if fallbacks:
        print("\n=== Opcjonalnie: ping fallbacków (bez łańcucha models) ===")
        oa = client.client
        for m in fallbacks:
            try:
                r = oa.chat.completions.create(
                    model=m,
                    messages=[{"role": "user", "content": "Jednym słowem: OK"}],
                    temperature=0,
                    max_tokens=800,
                )
                out = (r.choices[0].message.content or "").strip()[:40]
                print(f"  OK   {m} -> {r.model} | {out!r}")
            except Exception as exc:
                print(f"  FAIL {m} -> {str(exc)[:100]}")


if __name__ == "__main__":
    main()