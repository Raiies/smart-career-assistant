# Smart Career Assistant

**Upload a PDF CV, get ranked job matches, see your skill gaps, and follow a learning roadmap.**

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B)
![GitHub stars](https://img.shields.io/github/stars/Raiies/smart-career-assistant)

Smart Career Assistant is a local web app that reads a CV, extracts the candidate's
skills, education and years of experience, and ranks a list of jobs by how well they
fit. Every match explains *why* it scored the way it did, and every missing skill comes
with a learning resource and a practice project.

It runs entirely on your machine: no accounts, no cloud, no external API keys.

---

## Features

- **CV parsing** - reads English, text-based PDFs (up to 5 MB) and pulls out skills,
  education, experience, projects and certifications.
- **Skill detection** - matches against a catalogue of 40 skills with word-boundary
  matching, so `JavaScript` does not trigger `Java` and `digital` does not trigger `Git`.
- **Weighted job matching** - combines skill overlap, semantic similarity, experience
  and education into a single 0-100 score (see [Scoring](#scoring)).
- **Explainable results** - each job shows its score breakdown, matched and missing
  skills, strengths and weaknesses.
- **Learning roadmap** - for a target job, lists the missing skills in a step-by-step
  plan with a free resource and a hands-on project for each one.
- **Progress tracking** - mark skills as learned and watch your match scores update.
- **Custom jobs** - add your own job postings from the web UI or the API.
- **Delete your data** - remove your uploaded CV from the local database with one click.
- **Graceful fallback** - if the embedding model cannot be loaded, matching falls back
  to TF-IDF keyword similarity and says so in the UI.

---

## Quick start

### Option A - Double-click (Windows, no Python install needed)

1. Download or clone this repository.
2. Double-click **`SmartCareerAssistant.exe`** (keep it in the project folder).
3. If Windows shows *"Windows protected your PC"*, click **More info > Run anyway**
   (the launcher is not code-signed).
4. The first start downloads a portable Python 3.12 runtime, the packages and the
   embedding model into `.runtime/`. This **needs internet** and can take several
   minutes. Later starts are much faster.
5. Your browser opens **http://127.0.0.1:8766**. Close the black window to stop the app.

The launcher starts the API on `127.0.0.1:8765` and the web UI on `127.0.0.1:8766`.

### Option B - `run.ps1` (Windows, Python 3.10+ installed)

```powershell
powershell -ExecutionPolicy Bypass -File .\run.ps1
```

This creates a `.venv`, installs `requirements.txt` on first run, starts the API on
`http://127.0.0.1:8000` in a new window, and the web UI on `http://localhost:8501`.

- Web UI: <http://localhost:8501>
- API docs (Swagger): <http://127.0.0.1:8000/docs>

### Option C - Manual (any OS)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt

# Terminal 1 - backend
uvicorn app.api:app --port 8000

# Terminal 2 - frontend
streamlit run frontend/streamlit_app.py
```

Set `SCA_API` if the backend runs somewhere other than `http://127.0.0.1:8000`.

---

## Usage

1. **Upload your CV** in the sidebar (PDF only) and click **Analyze CV**.
2. **Profile** tab - review the name, skills, experience, education and other sections
   that were extracted.
3. **Job matches** tab - see the top 10 jobs as a bar chart and expand any job for its
   score breakdown, strengths and weaknesses.
4. **Skill gaps & roadmap** tab - pick a target job, see the missing skills and a
   learning roadmap. Tick skills you have learned and click **Save progress** to
   re-score your matches.
5. **Add a job** tab - add your own posting (title, company, description, required
   skills, minimum years, minimum education).

---

## How it works

1. **Parse** - `pymupdf` extracts text from the PDF. Headings such as *Education*,
   *Experience*, *Skills*, *Projects* and *Certifications* split the text into
   sections. Years of experience come from merged date ranges plus any
   "N years of experience" statements.
2. **Match** - the profile is compared with every job in the database.
3. **Explain** - matched/missing skills and score components are returned with each job.
4. **Plan** - missing skills are mapped to learning resources and projects from the
   skill catalogue.

### Scoring

| Component  | Weight | How it is calculated |
|------------|--------|----------------------|
| Skills     | 45%    | Share of the job's required skills found in the CV (plus skills marked as learned) |
| Semantic   | 30%    | Cosine similarity between CV text and job text (`all-MiniLM-L6-v2` sentence embeddings, averaged over 150-word CV chunks) |
| Experience | 15%    | `min(1, CV years / required years)`; 1.0 if the job requires none |
| Education  | 10%    | `min(1, CV level / required level)`; 1.0 if the job requires none |

Education levels: `0` none, `1` diploma, `2` bachelor's, `3` master's, `4` PhD.
The final score is `100 * sum(weight * component)`.

The weights are a starting choice and have not been tuned.

Semantic similarity falls back to TF-IDF (scikit-learn) if the embedding model is
unavailable or `SCA_USE_TFIDF=1` is set.

### Skill catalogue

The catalogue lives in `app/skills.py` and currently covers 40 skills across
Programming, Data, AI, Web, Mobile, Tools and Soft skills. Each entry has aliases
(for detection), a learning resource URL and a practice project. Add your own skills
there.

---

## API

Interactive documentation is available at `/docs` while the backend is running.

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`    | `/health` | Health check |
| `POST`   | `/candidates` | Upload a CV as multipart form data (`file`, PDF, max 5 MB) and get the parsed profile |
| `GET`    | `/candidates/{id}/matches` | Ranked jobs with scores, breakdowns, strengths and weaknesses |
| `GET`    | `/candidates/{id}/jobs/{job_id}/roadmap` | Learning roadmap for the missing skills of a job |
| `PUT`    | `/candidates/{id}/learned` | Mark skills as learned (`{"skills": ["Docker", "SQL"]}`) |
| `DELETE` | `/candidates/{id}` | Delete a candidate and their CV data |
| `GET`    | `/jobs` | List all jobs |
| `POST`   | `/jobs` | Add a job (`title`, `company`, `description`, `skills`, `min_years`, `education_level`) |

Example:

```bash
curl -F "file=@my_cv.pdf" http://127.0.0.1:8000/candidates
curl http://127.0.0.1:8000/candidates/1/matches
```

---

## Configuration

| Variable | Default | Purpose |
|----------|---------|---------|
| `SCA_DB` | `career.db` in the project root | Path to the SQLite database |
| `SCA_USE_TFIDF` | unset | Set to `1` to force TF-IDF matching instead of embeddings |
| `SCA_API` | `http://127.0.0.1:8000` | Backend URL used by the Streamlit frontend |

`launch.ps1` also sets `HF_HOME`, `UV_CACHE_DIR` and `UV_PYTHON_INSTALL_DIR` inside
`.runtime/` so the portable runtime stays self-contained.

The SQLite database stores jobs and uploaded candidate profiles. It is created on
first run from `data/jobs.csv` and is excluded from Git.

---

## Project structure

```
smart-career-assistant/
├── app/
│   ├── api.py            # FastAPI routes
│   ├── database.py       # SQLite storage
│   ├── matcher.py        # scoring, explanations, roadmap
│   ├── parser.py         # PDF text -> structured profile
│   └── skills.py         # 40-skill catalogue (aliases, resources, projects)
├── frontend/
│   └── streamlit_app.py  # Streamlit web UI
├── data/
│   ├── jobs.csv          # 12 sample jobs (invented)
│   └── demo_labels.csv   # 48 toy labelled pairs for evaluate.py
├── launcher/
│   └── launcher.c        # Source of SmartCareerAssistant.exe
├── tests/
│   └── test_app.py       # End-to-end API and parser tests
├── evaluate.py           # Embedding vs TF-IDF comparison script
├── launch.ps1            # Portable launcher used by the .exe
├── run.ps1               # Dev launcher (creates .venv)
├── requirements.txt
├── pytest.ini
├── START HERE.txt
└── SmartCareerAssistant.exe
```

---

## Testing and evaluation

Using the `.venv` created by `run.ps1`:

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe evaluate.py
```

If you used the `.exe` launcher, use `.\.runtime\venv\Scripts\python.exe` instead.

`evaluate.py [labels.csv]` compares embedding matching with a TF-IDF baseline and
prints Precision@5 and NDCG@5. `data/demo_labels.csv` is a tiny **made-up** example:
replace it with your own manually labelled pairs (relevance 0-3) before reporting any
results.

---

## Limitations

- **English, text-based PDFs only.** Scanned CVs need OCR and are rejected with a
  clear message.
- **Skill detection is catalogue-based.** Skills outside `app/skills.py` are not
  recognised; add them there.
- **Sample data is invented.** `data/jobs.csv` holds 12 made-up jobs. Replace it with
  a real dataset, then delete `career.db` so the database reloads.
- **Weights are untuned** starting values.
- **Local use only.** There are no user accounts or authentication; do not expose the
  app to the internet as is.

---

## Tech stack

FastAPI, Streamlit, sentence-transformers (`all-MiniLM-L6-v2`), scikit-learn, PyMuPDF,
pandas, Plotly, SQLite.
