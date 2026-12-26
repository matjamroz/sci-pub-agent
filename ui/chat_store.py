"""Persist Streamlit conversations so they survive an app restart."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any, Optional

STORE_VERSION = 1


def default_store_path(root: Path) -> Path:
    return root / "data" / "ui" / "chats.json"


def _clean_message(raw: Any) -> Optional[dict]:
    if not isinstance(raw, dict):
        return None
    role = raw.get("role")
    content = raw.get("content")
    if role not in {"user", "assistant"} or not isinstance(content, str):
        return None
    message = {
        "role": role,
        "content": content,
        "sources": raw.get("sources") if isinstance(raw.get("sources"), list) else [],
        "chart": raw.get("chart") if isinstance(raw.get("chart"), dict) else None,
        "intent": raw.get("intent"),
        "rewritten_query": raw.get("rewritten_query"),
        "tool_results": raw.get("tool_results") if isinstance(raw.get("tool_results"), dict) else {},
    }
    if raw.get("_user_q"):
        message["_user_q"] = raw.get("_user_q")
    return message


def _clean_chat(raw: Any) -> Optional[dict]:
    if not isinstance(raw, dict):
        return None
    chat_id = raw.get("id")
    name = raw.get("name")
    if not isinstance(chat_id, str) or not chat_id.strip():
        return None
    messages = []
    for item in raw.get("messages") or []:
        cleaned = _clean_message(item)
        if cleaned:
            messages.append(cleaned)
    parent_id = raw.get("parent_id")
    if parent_id is not None and not isinstance(parent_id, str):
        parent_id = None
    updated_at = raw.get("updated_at")
    try:
        updated_at = float(updated_at) if updated_at is not None else 0.0
    except (TypeError, ValueError):
        updated_at = 0.0
    return {
        "id": chat_id,
        "name": (str(name).strip() if name else "") or "Rozmowa",
        "parent_id": parent_id,
        "updated_at": updated_at,
        "messages": messages,
    }


def load_state(path: Path) -> Optional[dict[str, Any]]:
    if not path.exists():
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(payload, dict):
        return None
    chats = []
    seen = set()
    for raw in payload.get("chats") or []:
        chat = _clean_chat(raw)
        if chat is None or chat["id"] in seen:
            continue
        seen.add(chat["id"])
        chats.append(chat)
    if not chats:
        return None
    active = payload.get("active_chat_id")
    if active not in seen:
        active = chats[0]["id"]
    return {"chats": chats, "active_chat_id": active}


def save_state(path: Path, chats: list[dict], active_chat_id: Optional[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": STORE_VERSION,
        "active_chat_id": active_chat_id,
        "chats": chats,
    }
    fd, tmp_name = tempfile.mkstemp(prefix="chats-", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2, default=str)
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
