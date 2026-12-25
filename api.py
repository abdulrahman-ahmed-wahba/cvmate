from fastapi import FastAPI, Header, HTTPException
from google.genai import errors
from pydantic import BaseModel

from cvmate.chunks import from_strings
from cvmate.config import get_client
from cvmate.generation import answer_question, write_cover_letter
from cvmate.retrieval import build_index
from cvmate.retrievers import QdrantRetriever
from data.sample_cv import CHUNKS, MOTIVATION

app = FastAPI(title="CVMate API")


class AnswerRequest(BaseModel):
    question: str
    job_description: str


class LetterRequest(BaseModel):
    job_description: str
    company: str = "the company"


def make_retriever(client):
    chunks = from_strings(CHUNKS)
    return QdrantRetriever(client, chunks, build_index(client, chunks))


def gemini_error(e):
    return HTTPException(status_code=e.code or 502, detail="Gemini request failed.")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/answer")
def answer(request: AnswerRequest, x_gemini_key: str = Header()):
    try:
        client = get_client(x_gemini_key)
        excerpts, text = answer_question(
            client,
            request.question,
            request.job_description,
            make_retriever(client),
            MOTIVATION,
        )
    except errors.APIError as e:
        raise gemini_error(e)
    return {"answer": text, "excerpts": excerpts}


@app.post("/letter")
def letter(request: LetterRequest, x_gemini_key: str = Header()):
    try:
        client = get_client(x_gemini_key)
        excerpts, text = write_cover_letter(
            client,
            request.job_description,
            make_retriever(client),
            MOTIVATION,
            company=request.company,
        )
    except errors.APIError as e:
        raise gemini_error(e)
    return {"letter": text, "excerpts": excerpts}
