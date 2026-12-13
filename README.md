# CVMate

A small retrieval-augmented generation (RAG) assistant that helps a candidate
answer job-application questions and draft cover letters **using only facts
from their own CV**.

> Status: working core pipeline, command-line test scripts and a Streamlit interface.

**Live demo:** https://cvmate-ml.streamlit.app (demo mode with a made-up sample CV; you enter your own Gemini API key)

## Screenshots

![Job description input and application question](docs/cvmate1.png)

![Generated answer and the CV excerpts it was based on](docs/cvmate2.png)

## How it works

1. The CV is split into short chunks (one idea per chunk: a project, skills, a certificate).
2. Each chunk is turned into an embedding (a vector of numbers) with `gemini-embedding-001`.
3. For a question and a job description, the most relevant chunks are retrieved with cosine similarity.
   Retrieval is balanced: the top project chunks plus the top non-project chunks, so projects are not crowded out by generic skill lists.
4. A Gemini model writes the answer from those chunks only, following strict rules (no invented facts, exact status of items, numbers kept as written, banned inflated words).
5. Text inside the job description is treated as data, not instructions (basic prompt-injection protection).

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
cvmate/        config, embeddings, retrieval, generation
data/          sample CV (my_cv.py is git-ignored)
test_*.py      small scripts to check each part
```
