# Qwen 3.8 27B na Kaggle → Sci-Pub Agent na PC (bez pobierania modelu)

Model działa **tylko w sesji Kaggle** (darmowe GPU). Twój laptop robi RAG (indeks, embeddingi); **generacja** idzie przez tunel HTTPS do Ollamy na Kaggle.

## Wymagania

- Konto [Kaggle](https://www.kaggle.com) (czasem weryfikacja telefonu pod GPU).
- Notebook **prywatny** (domyślnie — nie publikuj).
- Sesja z **GPU** (np. **T4 ×2** przy 27B Q4) i **Internet: On**.
- ~**18–20 GB** w `/kaggle/working` na model Q4.
- Na PC: działające Sci-Pub Agent (`uvicorn` + opcjonalnie Streamlit).

## Część A — Kaggle (jednorazowo na sesję)

1. **Nowy notebook** na Kaggle (albo wgraj `notebooks/kaggle_ollama_qwen_server.ipynb` z repo).
2. **Settings** (prawy panel):
   - **Accelerator:** GPU T4 ×2 (lub największy dostępny).
   - **Internet:** On.
   - **Persistence:** opcjonalnie, nie jest konieczne.
3. Uruchom komórki **2 → 8** (komórka 1 = GPU). Jeśli w **tej samej sesji** masz już Ollamę i `qwen3.8:27b`, notebook **pominie** instalację i `pull` — i tak uruchom **komórkę 5** (restart `serve` z CUDA).
4. Z logów tunelu skopiuj URL typu  
   `https://xxxx-yyyy.trycloudflare.com`  
   **Nie publikuj go** — traktuj jak hasło do sesji.

   Tunel musi mieć `--http-host-header localhost:11434` (jest w notebooku). Bez tego z PC dostaniesz **403** na `/v1/models`.

## Część B — Twój komputer

1. W `C:\Users\matja\Projects\sci-pub-agent\.env` ustaw (lokalna Ollama wyłączona):

```env
LLM_BASE_URL=https://TWOJ-URL-Z-TUNELU.trycloudflare.com/v1
LLM_API_KEY=ollama
LLM_MODEL=qwen3.8:27b
LLM_FALLBACK_MODELS=
LLM_SYNTHESIS=true
LLM_TEMPERATURE=0
LLM_NUM_CTX=16384
LLM_RAG_MAX_TOKENS=16384
```

2. Sprawdź połączenie:

```powershell
cd C:\Users\matja\Projects\sci-pub-agent
.\.venv\Scripts\python -c "from src.llm.client import LLMClient; print(LLMClient().chat([{'role':'user','content':'Jedno zdanie po polsku: działa.'}]))"
```

3. Uruchom aplikację:

```powershell
.\.venv\Scripts\uvicorn src.api.main:app --reload --host 127.0.0.1 --port 8000
.\.venv\Scripts\streamlit run ui/app.py
```

4. W Streamlit sidebar: **Endpoint API** = `http://127.0.0.1:8000`.

## Bezpieczeństwo (realistycznie)

- Notebook **prywatny** — inni na Kaggle nie widzą URL.
- Tunel to i tak **publiczny link**; bezpieczeństwo = **nikt nie zna URL** + krótka sesja.
- **Nie commituj** URL do gita (zostaje tylko w `.env`).
- Po zakończeniu pracy: **zatrzymaj notebook** — tunel i model znikają.

## Limity Kaggle

- GPU **nie jest 24/7** — quota tygodniowa, kolejki, timeout sesji.
- Po restarcie notebooka **nowy URL tunelu** → aktualizuj `.env`.
- Pierwsze `ollama pull` w sesji trwa długo (~17 GB).

## Gdy 27B nie mieści się na dysku

W notebooku użyj mniejszego wariantu, np. `qwen3.8:14b` lub quant z datasetu GGUF na Kaggle — i tę samą nazwę w `LLM_MODEL`.

## Co idzie na Kaggle

Tylko **prompty do modelu** (pytanie + fragmenty publikacji z RAG). Pełny JSONL zostaje u Ciebie; to ten sam typ wycieku co przy OpenRouterze (publiczne metadane RAD-on).