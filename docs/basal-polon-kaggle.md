# Grupowanie RAD-on (POL-on) z Basal na Kaggle

Cel: przypisać każdą publikację z `publications.jsonl` do **dziedziny** i **dyscypliny** ze słownika POL-on (API RAD-on), modelem [Remek/basal-1.5-max](https://huggingface.co/Remek/basal-1.5-max) lub **basal-1.5** (4.5B) na Kaggle T4.

**Nie trzeba** ponownie liczyć embeddingów BGE ani przebudowywać Chroma — to osobna warstwa etykiet w SQLite.

## Taksonomia

| Poziom | Liczba | Źródło |
|--------|--------|--------|
| Dziedziny | 10 | `GET …/polon/dictionaries/shared/domains` |
| Dyscypliny | 56 | `GET …/polon/dictionaries/shared/disciplines` |

Basal: **maks. 10 opcji** na jedno pytanie `choice`. Wszystkie dziedziny mieszczą się w jednym kroku. Dwie dziedziny mają **>10** dyscyplin (społeczne: 12, inżynieryjne: 11) — skrypt `fetch_polon_taxonomy.py` dzieli wtedy wybór dyscypliny na **dwa kroki** (drugi krok dopracujesz po pierwszym przebiegu).

Wygeneruj plik taksonomii (PC lub Kaggle):

```bash
python scripts/fetch_polon_taxonomy.py
# → data/processed/polon_taxonomy.json
```

## Przepływ (2 kroki Basal)

```text
publications.jsonl
    → basal_polon_prepare.py          → items_domain.jsonl
    → basal-run (Kaggle)               → answers_domain.jsonl
    → basal_polon_prepare_disciplines.py → items_discipline.jsonl
    → basal-run                          → answers_discipline.jsonl
    → merge (ręcznie / notebook)         → basal_polon_assignments.jsonl
    → import_basal_polon.py              → publication_fields w SQLite
```

## Kaggle — notebook

Użyj `notebooks/kaggle_basal_polon_classify.ipynb` albo skopiuj komórki poniżej.

### Ustawienia notatnika

- **Accelerator:** GPU T4 (×1 wystarczy; ×2 tylko jeśli odpalasz coś drugiego równolegle).
- **Internet:** On.
- **Dane:** dodaj dataset z `publications.jsonl` albo wgraj plik do `/kaggle/input/...`.

### Model na T4 16 GB

| Model | Kaggle |
|-------|--------|
| `Remek/basal-1.5-max` bf16 | zwykle **za duży** |
| `Remek/basal-1.5` + `--mode fp8` lub `fast-nocompile` | **zalecane** |
| `Remek/basal-1.5-mini` | najszybszy pilot |

Instalacja (pierwsza komórka — zgodnie z README Basal, CUDA 12.8):

```bash
pip install -q torch --index-url https://download.pytorch.org/whl/cu128
pip install -q "basal[fp8] @ https://github.com/rkinas/basal/archive/refs/tags/v1.5.0.tar.gz"
```

Serwer (w tle drugiej komórki):

```bash
basal-serve --model Remek/basal-1.5 --mode fp8 --port 8000 &
# pierwszy start: poczekaj na "model ... ready"
```

### Przygotowanie inputu na Kaggle

```bash
cp -r /kaggle/input/sci-pub-agent /kaggle/working/repo  # albo clone
cd /kaggle/working/repo
python scripts/fetch_polon_taxonomy.py
python scripts/basal_polon_prepare.py \
  --jsonl /kaggle/input/publications/publications.jsonl \
  --out /kaggle/working/items_domain.jsonl
```

### Batch (cały zbiór)

```bash
basal-run \
  --input /kaggle/working/items_domain.jsonl \
  --output /kaggle/working/answers_domain.jsonl \
  --url http://127.0.0.1:8000
```

Sesja Kaggle trwa ~9–12 h — **zapisuj wynik na dysk** co przebieg; przy przerwaniu:

```bash
python scripts/basal_polon_prepare.py \
  --jsonl ... \
  --out /kaggle/working/items_domain_resume.jsonl \
  --resume-from /kaggle/working/answers_domain.jsonl
```

Powtórz `basal-run` tylko na resume. Po zakończeniu kroku 1 uruchom `basal_polon_prepare_disciplines.py` i drugi `basal-run`.

### Po Kaggle (PC)

Skopiuj `basal_polon_assignments.jsonl` do `data/processed/basal/` i:

```bash
python scripts/import_basal_polon.py \
  --assignments data/processed/basal/basal_polon_assignments.jsonl \
  --replace-fields
```

Stary `field_assignments.jsonl` (LogReg 6 klas) możesz zostawić jako backup; `--replace-fields` podmienia tylko tabelę `publication_fields`.

## Czas (orientacyjnie, 621 515 rekordów)

- **2 wywołania Basal** na publikację (dziedzina + dyscyplina): ~**3–6 dni** GPU T4 łącznie, w kilku sesjach Kaggle.
- **Pilot 2000:** kilkadziesiąt minut — zrób przed pełnym biegiem.

## Progi pewności

W odpowiedzi Basal jest `confidence` (kalibracja w `CALIBRATION.json`). W pliku wynikowym zostaw rekordy z niską pewnością jako puste lub `domain_unknown` i nie importuj ich (`import_basal_polon` możesz rozszerzyć o `--min-confidence` w JSONL).

## Qwen

Do **masowej** klasyfikacji nie jest potrzebny. Zostaje w agencie do RAG/syntezy.