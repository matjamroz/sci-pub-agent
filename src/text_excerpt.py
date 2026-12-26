"""Trim long text at sentence/word boundaries — never mid-token garbage."""

from __future__ import annotations

import re


def strip_leading_title(text: str, title: str) -> str:
    flat = " ".join((text or "").split())
    title_flat = " ".join((title or "").split())
    if not flat or not title_flat:
        return flat
    if flat.casefold().startswith(title_flat.casefold()):
        rest = flat[len(title_flat) :].lstrip(" ,;:—-")
        return rest or flat
    return flat


def sentence_bounded_text(text: str, max_chars: int) -> str:
    """Up to max_chars, prefer ending on . ! ?"""
    cleaned = " ".join((text or "").split())
    if not cleaned or max_chars <= 0:
        return cleaned
    if len(cleaned) <= max_chars:
        return cleaned
    window = cleaned[: max_chars + 1]
    best = -1
    for sep in (". ", "! ", "? ", "; "):
        pos = window.rfind(sep)
        if pos > best:
            best = pos
    if best >= int(max_chars * 0.45):
        return window[: best + 1].strip()
    space = window.rfind(" ")
    if space >= int(max_chars * 0.55):
        return window[:space].strip() + "…"
    return window[:max_chars].rstrip() + "…"


def abstract_sentences(
    text: str,
    *,
    max_sentences: int = 3,
    max_chars: int = 3200,
) -> str:
    cleaned = " ".join((text or "").split())
    if not cleaned:
        return ""
    parts = re.split(r"(?<=[.!?])\s+", cleaned)
    kept: list[str] = []
    total = 0
    for part in parts:
        part = part.strip()
        if not part:
            continue
        if total + len(part) + 1 > max_chars and kept:
            break
        kept.append(part)
        total += len(part) + 1
        if len(kept) >= max_sentences:
            break
    if not kept:
        return sentence_bounded_text(cleaned, max_chars)
    out = " ".join(kept)
    if len(kept) < len(parts) and not out.endswith(("…", ".", "!", "?")):
        out = out.rstrip(",;") + "…"
    return out