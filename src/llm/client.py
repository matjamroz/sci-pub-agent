from __future__ import annotations

import time
from typing import Optional

from openai import APIConnectionError, APITimeoutError, InternalServerError, OpenAI

from src.config import get_settings


class LLMClient:
    def __init__(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
    ):
        settings = get_settings()
        self.model = model or settings.llm_model
        self.temperature = (
            settings.llm_temperature if temperature is None else temperature
        )
        self.num_ctx = settings.llm_num_ctx
        self.keep_alive = settings.llm_keep_alive
        resolved_url = base_url or settings.llm_base_url
        api_key_val = api_key or settings.llm_api_key
        # Kaggle/remote tunnel uses https + LLM_API_KEY=ollama — still Ollama options.
        self.is_ollama = (
            "11434" in resolved_url
            or "ollama" in resolved_url.lower()
            or api_key_val.strip().lower() == "ollama"
        )
        self.is_openrouter = "openrouter.ai" in resolved_url
        self.min_output_tokens = settings.llm_min_output_tokens
        self.fallback_models = [
            m.strip() for m in settings.llm_fallback_models.split(",") if m.strip()
        ]
        timeout = 300.0
        self.client = OpenAI(
            base_url=resolved_url,
            api_key=api_key_val,
            timeout=timeout,
        )

    def _extra_body(self) -> dict:
        # keep_alive / options are Ollama-only; hosted APIs may reject them.
        if not self.is_ollama:
            if self.is_openrouter and self.fallback_models:
                # OpenRouter tries these in order when the primary model errors (e.g. 429).
                return {"models": [self.model, *self.fallback_models]}
            return {}
        body: dict = {
            "keep_alive": self.keep_alive,
            "options": {
                "num_ctx": self.num_ctx,
                "num_predict": 160,
            },
        }
        # Qwen3 przez Ollama /v1: bez tego model „myśli” w ukrytym polu → pusta treść i minuty.
        if "qwen" in self.model.lower():
            body["reasoning_effort"] = "none"
            body["think"] = False
        return body

    @staticmethod
    def _message_text(message: object) -> str:
        content = getattr(message, "content", None) or ""
        if str(content).strip():
            return str(content)
        dump: dict = {}
        if hasattr(message, "model_dump"):
            dump = message.model_dump()  # type: ignore[assignment]
        for key in ("reasoning_content", "reasoning"):
            alt = dump.get(key) or getattr(message, key, None)
            if alt and str(alt).strip():
                return str(alt)
        return str(content)

    def _max_tokens(self, max_tokens: Optional[int]) -> Optional[int]:
        # Hosted reasoning models spend hidden tokens before the answer; the small
        # limits tuned for a local 3B model would leave the visible content empty.
        if self.is_ollama:
            return max_tokens
        if max_tokens is None:
            return self.min_output_tokens
        return max(max_tokens, self.min_output_tokens)

    def chat(
        self,
        messages: list[dict],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        num_ctx: Optional[int] = None,
    ) -> str:
        max_tokens = self._max_tokens(max_tokens)
        extra = self._extra_body()
        if "options" in extra:
            if max_tokens is not None:
                extra["options"]["num_predict"] = max_tokens
            if num_ctx is not None:
                extra["options"]["num_ctx"] = num_ctx
        last_exc: Optional[Exception] = None
        for attempt in range(3):
            try:
                resp = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=self.temperature if temperature is None else temperature,
                    max_tokens=max_tokens,
                    extra_body=extra or None,
                )
                text = self._message_text(resp.choices[0].message).strip()
                if text:
                    return text
                last_exc = RuntimeError("pusta odpowiedź modelu")
            except (APITimeoutError, APIConnectionError, InternalServerError) as exc:
                last_exc = exc
            if attempt < 2:
                time.sleep(1.5 * (attempt + 1))
        if last_exc:
            raise last_exc
        return ""

    def chat_stream(
        self,
        messages: list[dict],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        num_ctx: Optional[int] = None,
    ):
        max_tokens = self._max_tokens(max_tokens)
        extra = self._extra_body()
        if "options" in extra:
            if max_tokens is not None:
                extra["options"]["num_predict"] = max_tokens
            if num_ctx is not None:
                extra["options"]["num_ctx"] = num_ctx
        stream = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature if temperature is None else temperature,
            max_tokens=max_tokens,
            stream=True,
            extra_body=extra or None,
        )
        got = False
        for chunk in stream:
            if not chunk.choices:
                continue
            delta_obj = chunk.choices[0].delta
            delta = getattr(delta_obj, "content", None) or ""
            if not delta:
                dump = delta_obj.model_dump() if hasattr(delta_obj, "model_dump") else {}
                delta = dump.get("reasoning_content") or dump.get("reasoning") or ""
            if delta:
                got = True
                yield delta
        if not got:
            text = self.chat(
                messages,
                temperature=temperature,
                max_tokens=max_tokens,
                num_ctx=num_ctx,
            )
            if text:
                yield text

    def available(self) -> bool:
        try:
            self.client.models.list()
            return True
        except Exception:
            return False
