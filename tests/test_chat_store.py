from pathlib import Path

from ui.chat_store import load_state, save_state


def test_roundtrip_keeps_messages_and_active_chat(tmp_path: Path):
    path = tmp_path / "chats.json"
    chats = [
        {
            "id": "aaa",
            "name": "Neutrina",
            "parent_id": None,
            "updated_at": 10.0,
            "messages": [
                {"role": "assistant", "content": "Witaj", "sources": [], "chart": None},
                {"role": "user", "content": "Jakie prace o neutrinach?", "sources": [], "chart": None},
            ],
        },
        {
            "id": "bbb",
            "name": "Autorzy",
            "parent_id": "aaa",
            "updated_at": 20.0,
            "messages": [{"role": "assistant", "content": "Nowa rozmowa", "sources": []}],
        },
    ]
    save_state(path, chats, "bbb")
    loaded = load_state(path)
    assert loaded is not None
    assert loaded["active_chat_id"] == "bbb"
    assert [chat["id"] for chat in loaded["chats"]] == ["aaa", "bbb"]
    assert loaded["chats"][0]["messages"][1]["content"] == "Jakie prace o neutrinach?"
    assert loaded["chats"][1]["parent_id"] == "aaa"


def test_corrupt_file_returns_none(tmp_path: Path):
    path = tmp_path / "chats.json"
    path.write_text("{nie-json", encoding="utf-8")
    assert load_state(path) is None


def test_missing_file_returns_none(tmp_path: Path):
    assert load_state(tmp_path / "brak.json") is None
