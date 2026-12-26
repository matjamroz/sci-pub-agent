# Agentic RAG (semantic)

Przy `LLM_SYNTHESIS=true` i `LLM_AGENTIC_RAG=true` (domyślnie) odpowiedź na pytania **semantic** nie jest jednym monolitycznym promptem, tylko **map-reduce**:

1. **Retrieve** — co najmniej `RAG_MIN_SOURCES` (domyślnie 5) trafień z Chroma/SQLite.
2. **Map** — osobne wywołanie LLM (Qwen przez tunel) na każdą publikację z promptem `PER_SOURCE_PROMPT`.
3. **Reduce** — sklejenie sekcji w jedną odpowiedź z krótkim wstępem.

## Format jednej publikacji

```
[n] Tytuł (rok)
O czym: …
W kontekście pytania: …
```

## Konfiguracja (`.env`)

```env
LLM_SYNTHESIS=true
LLM_AGENTIC_RAG=true
RAG_MIN_SOURCES=5
LLM_PER_SOURCE_MAX_TOKENS=200
```

Wyłączenie agentic (jeden duży prompt): `LLM_AGENTIC_RAG=false` — wtedy działa `SYSTEM_PROMPT` z `docs/llm-system-prompt.md`.

## Czas

Ok. 5–10 s na publikację na zdalnym 27B (przy `reasoning_effort: none`). Możliwe są do 3 równoległe żądania do Ollamy; przy jednym GPU Kaggle i tak często kolejkuje.

## Wymaganie

Żywy tunel Kaggle + `LLM_MODEL=qwen3.8:27b`. Bez LLM — tryb reader (`LLM_SYNTHESIS=false`) nadal zwraca bloki abstraktów.