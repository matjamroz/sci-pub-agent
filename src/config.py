from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT: Path = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    data_dir: Path = ROOT / "data"
    sqlite_path: Path = ROOT / "data" / "processed" / "publications.db"
    chroma_path: Path = ROOT / "data" / "processed" / "chroma"
    models_dir: Path = ROOT / "models" / "topic_model"
    embedding_model: str = "BAAI/bge-m3"
    reranker_model: str = "BAAI/bge-reranker-v2-m3"

    llm_base_url: str = "http://localhost:11434/v1"
    llm_api_key: str = "ollama"
    llm_model: str = "llama3.2:3b"
    llm_fallback_models: str = ""
    llm_synthesis: bool = True
    # Hosted APIs: floor when max_tokens omitted (reasoning models).
    llm_min_output_tokens: int = 4096
    # Full RAG answer + reasoning headroom (Ollama / OpenRouter / Kaggle tunnel).
    llm_rag_max_tokens: int = 16384
    llm_temperature: float = 0.2
    # Prompt context window (Ollama num_ctx).
    llm_num_ctx: int = 16384
    # Mniejsze okno przy syntezie RAG — szybszy prefill na zdalnym 27B.
    llm_synthesis_num_ctx: int = 8192
    llm_synthesis_max_tokens: int = 1024
    llm_keep_alive: str = "30m"
    # Agentic RAG: osobne wywołanie LLM na każdą publikację (semantic + synteza).
    llm_agentic_rag: bool = True
    rag_min_sources: int = 5
    llm_per_source_max_tokens: int = 320

    retrieval_top_k: int = 10
    # Abstrakt do LLM/rerank — jeśli dłuższy niż limit, obcięcie na granicy zdania.
    rag_abstract_chars: int = 3200
    retrieval_rerank_chars: int = 512
    llm_agentic_workers: int = 1
    llm_per_source_num_ctx: int = 8192
    chunk_max_chars: int = 3200
    chunk_overlap_chars: int = 200


@lru_cache
def get_settings() -> Settings:
    return Settings()
