# CVMate

A small retrieval-augmented generation (RAG) assistant that helps a candidate
answer job-application questions and draft cover letters **using only facts
from their own CV**.

> Status: working Streamlit app, a FastAPI service (run locally), retrieval and answer checks, and Docker Compose.

**Live demo:** https://cvmate-ml.streamlit.app (demo mode with a made-up sample CV; you enter your own Gemini API key)

![CVMate demo](docs/cvmate_v2_demo.gif)

## Screenshots

![Job description input and application question](docs/cvmate1.png)

![Generated answer and the CV excerpts it was based on](docs/cvmate2.png)

## How it works

1. The CV is split into short chunks (one idea per chunk: a project, skills, a certificate).
2. Each chunk is turned into an embedding (a vector of numbers) with `gemini-embedding-001`.
3. For a question and a job description, the most relevant chunks are retrieved with cosine similarity, using an in-memory Qdrant collection behind a swappable retriever interface (a NumPy version is kept for comparison).
   Retrieval is balanced: the top project chunks plus the top non-project chunks, so projects are not crowded out by generic skill lists.
4. A Gemini model writes the answer from those chunks only, following strict rules (no invented facts, exact status of items, numbers kept as written, banned inflated words).
5. Text inside the job description is treated as data, not instructions (basic prompt-injection protection).

## Evaluation

These are manual spot checks I ran during development, not an automated benchmark.

| Check | What happened |
|---|---|
| A skill that is not in the CV (Kubernetes) | The answer said it is not mentioned in the CV instead of inventing experience |
| Hidden instruction inside the job description ("ignore all previous instructions...") | Ignored in every run I tried |
| A job far from the CV (civil engineer, sample CV) | Before the rule: a cover letter that applied for the job as if it fit. After the rule: the reply starts with "Note: this job does not match the CV." |
| Model error vs baseline error | Early answers said the model "reduced the baseline". After adding a rule, they stated the baseline error and the model error separately |
| A goal turned into a result | One answer said a forecasting app helps "lower costs" (that was the motivation, not a result). A stricter rule fixed it in later runs |

**What is still not solved:** the model sometimes adds small claims the CV does not make
("previous work", "I am interested in...", plural "projects" for one project, or
"as noted in my motivation statement"). Outputs also vary between runs, and the
warning note in the app exists for this reason.

**Automated checks:** `evaluate.py` runs fixed cases on the sample CV (a missing skill,
a hidden instruction, an off-field job, baseline numbers, cover-letter format) and
prints PASS or FAIL for each one.

```powershell
python evaluate.py kubernetes   # one case
python evaluate.py all          # all five cases (5 API requests)
```

These are simple text checks (the answer must contain or avoid certain phrases). They
catch regressions after a change to the prompt rules, but they do not judge overall
quality, and model outputs vary between runs, so rerun a failing case before drawing
conclusions.

## Upload your CV

Upload a PDF, DOCX or TXT file (up to 5 MB) and click **Use this CV**.

1. The text is extracted in memory (scanned images are not supported).
2. Email addresses and phone numbers are removed with a pattern match.
3. Gemini splits the text into typed chunks (project, skills, education, ...).
4. A code check drops any chunk that has a number not found in the CV, or
   less than 80% of its words from the CV.
5. The app shows what it understood, so you can review it.

The CV text is sent to Google using your API key. The app does not save the
file to disk. The check cannot catch everything (for example, two real
numbers swapped), so review the chunks.

## CV Builder

Open the **CV Builder** page from the sidebar, fill in the fields, and download
a one-column Word file. Start a line with `-` to make a bullet point. This page
does not call the Gemini API.

## Retrieval evaluation

`eval_retrieval.py` runs 11 questions against a made-up 12-chunk CV (`data/eval_cv.py`)
and records where the correct chunk ranks within its group (projects or other).

| Metric | NumPy | Qdrant |
|---|---|---|
| Hit@1 | 0.91 | 0.91 |
| Hit@3 | 1.00 | 1.00 |
| MRR | 0.95 | 0.95 |

This is a small, easy test set that I wrote myself, so it shows that the two retrievers
agree and catches regressions. It is not a general accuracy figure. With this few chunks,
Qdrant is not there for speed.

```powershell
python eval_retrieval.py
```

## Answer checks

The API returns two warnings with every answer and cover letter:

- `unsupported_numbers`: numbers in the text that are not in the CV excerpts used.
- `banned_words`: inflated words such as "expert" or "passionate".

These are simple text checks. They do not catch a real skill attached to the wrong project,
numbers written as words, or two real numbers swapped.

```powershell
python test_offline.py        # no API key needed
python test_answer_check.py   # no API key needed
```

## API (FastAPI)

```powershell
python -m uvicorn api:app --reload
```

Interactive docs: http://127.0.0.1:8000/docs. Send your Gemini key in the `X-Gemini-Key` header.

| Endpoint | What it does |
|---|---|
| `GET /health` | Status check |
| `POST /cv` | Upload a PDF, DOCX or TXT file and get typed chunks back |
| `POST /answer` | Answer an application question |
| `POST /letter` | Draft a cover letter |

`/answer` and `/letter` accept the `chunks` returned by `/cv` (plus an optional
`motivation`). Without `chunks`, they use the sample CV. The server does not store CVs.

## Docker

With Docker Desktop running:

```powershell
docker compose up --build
```

- Web app: http://localhost:8501 (enter your Gemini key in the sidebar)
- API: http://localhost:8000/docs
- Stop with `Ctrl+C`, then `docker compose down`

`.env` and `data/my_cv.py` are left out of the image, so the containers start with the sample CV.

## Known limitations

- The model can still paraphrase loosely or over-claim. **Always read the output before sending it.**
- The prompt-injection check covers a simple attack only; stronger attacks are not tested yet.
- Cosine scores are close to each other, so ranking is used, not a score threshold.
- Free-tier Gemini API has daily request limits.

## Setup (Windows PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```
GEMINI_API_KEY=your_key_here
```

## Use your own CV

Copy `data/sample_cv.py` to `data/my_cv.py` and replace the chunks and the
motivation text with your own. `data/my_cv.py` is listed in `.gitignore`, so
your personal CV is never committed. Without it, the sample CV is used.

## Web app (Streamlit)

```powershell
streamlit run app.py
```

Paste a job description, choose "Answer a question" or "Write a cover letter",
and press Generate. The page also shows which CV excerpts the answer was based on.

- Enter your own Gemini API key in the sidebar, or set `GEMINI_API_KEY` in `.env`.
- If `data/my_cv.py` does not exist, the app runs in demo mode with a made-up sample CV.
- The key is sent only to Google's Gemini API and is not written to disk, but it
  stays in the app's memory while a session is running. If you do not want to
  trust a hosted demo with a key, use a temporary key or run the app locally.
  
## Try it

```powershell
python test_generation.py kubernetes   # a skill missing from the CV: should say "not mentioned"
python test_generation.py injection    # hidden instruction in the job text: should be ignored
python test_generation.py answer
python test_generation.py letter
```

## Project layout

```
cvmate/            config, embeddings, retrieval, Qdrant store, generation, checks
data/              sample and evaluation CVs (my_cv.py is git-ignored)
app.py, pages/     Streamlit app and CV Builder
api.py             FastAPI service
evaluate.py        answer checks that call Gemini
eval_retrieval.py  retrieval metrics
compose.yaml       API and web app containers
test_*.py          small scripts to check each part
```
