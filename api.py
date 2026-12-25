from fastapi import FastAPI, File, Header, HTTPException, UploadFile
from google.genai import errors
from pydantic import BaseModel, Field
from cvmate.answer_check import check_banned_words, check_numbers

from cvmate.chunker import chunk_cv
from cvmate.chunks import from_strings
from cvmate.config import get_client
from cvmate.cv_reader import CVReadError, extract_text
from cvmate.generation import answer_question, write_cover_letter
from cvmate.retrieval import build_index
from cvmate.retrievers import QdrantRetriever
from data.sample_cv import CHUNKS, MOTIVATION

app = FastAPI(title="CVMate API")


class Chunk(BaseModel):
    type: str
    text: str


class CVRequest(BaseModel):
    job_description: str
    chunks: list[Chunk] | None = Field(default=None, min_length=1)
    motivation: str = ""


class AnswerRequest(CVRequest):
    question: str


class LetterRequest(CVRequest):
    company: str = "the company"


def load_request_cv(client, request):
    if request.chunks is None:
        chunks, motivation = from_strings(CHUNKS), MOTIVATION
    else:
        chunks = [c.model_dump() for c in request.chunks]
        motivation = request.motivation
    retriever = QdrantRetriever(client, chunks, build_index(client, chunks))
    return retriever, motivation


def gemini_error(e):
    return HTTPException(status_code=e.code or 502, detail="Gemini request failed.")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/answer")
def answer(request: AnswerRequest, x_gemini_key: str = Header()):
    try:
        client = get_client(x_gemini_key)
        retriever, motivation = load_request_cv(client, request)
        excerpts, text = answer_question(
            client,
            request.question,
            request.job_description,
            retriever,
            motivation,
        )
    except errors.APIError as e:
        raise gemini_error(e)
    return {
        "answer": text,
        "excerpts": excerpts,
        "unsupported_numbers": check_numbers(text, excerpts),
        "banned_words": check_banned_words(text),
    }


@app.post("/letter")
def letter(request: LetterRequest, x_gemini_key: str = Header()):
    try:
        client = get_client(x_gemini_key)
        retriever, motivation = load_request_cv(client, request)
        excerpts, text = write_cover_letter(
            client,
            request.job_description,
            retriever,
            motivation,
            company=request.company,
        )
    except errors.APIError as e:
        raise gemini_error(e)
    return {
        "letter": text,
        "excerpts": excerpts,
        "unsupported_numbers": check_numbers(text, excerpts),
        "banned_words": check_banned_words(text),
    }


@app.post("/cv")
def upload_cv(file: UploadFile = File(), x_gemini_key: str = Header()):
    try:
        text = extract_text(file.file.read(), file.filename)
        client = get_client(x_gemini_key)
        chunks, warnings = chunk_cv(client, text)
    except CVReadError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except ValueError:
        raise HTTPException(status_code=502, detail="Could not process the CV.")
    except errors.APIError as e:
        raise gemini_error(e)
    if not chunks:
        raise HTTPException(status_code=422, detail="No usable information found.")
    return {"chunks": chunks, "warnings": warnings}
