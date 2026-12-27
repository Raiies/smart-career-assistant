# Smart Career Assistant

Upload a PDF CV, get ranked job matches, skill gaps and a learning roadmap.

## Run (Windows PowerShell)

    powershell -ExecutionPolicy Bypass -File .\run.ps1

The first run installs the packages and downloads the embedding model, so it needs internet.
Open http://localhost:8501. API documentation is at http://127.0.0.1:8000/docs.

## Test and evaluate

    .\.venv\Scripts\python.exe -m pytest
    .\.venv\Scripts\python.exe evaluate.py

`data/demo_labels.csv` is a tiny made-up example. Replace it with your own manually
labelled pairs (relevance 0-3) before reporting any results.

## Scoring

Skills 45%, semantic similarity 30%, experience 15%, education 10% (see `app/matcher.py`).
These weights are a starting choice and have not been tuned.

## Limits

- English, text-based PDFs only. Scanned CVs need OCR.
- Skills are found using the list in `app/skills.py`; add your own there.
- `data/jobs.csv` holds invented sample jobs. Replace it with a public dataset,
  then delete `career.db` so it reloads.
- No user accounts. Run it locally; do not expose it to the internet as is.
- If the embedding model cannot load, the app falls back to TF-IDF and says so.
