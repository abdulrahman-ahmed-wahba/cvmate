from fastapi import FastAPI, Header, HTTPException
from google.genai import errors
from pydantic import BaseModel

from cvmate.chunks import from_strings
from cvmate.config import get_client
from cvmate.generation import answer_question
from cvmate.retrieval import build_index
from cvmate.retrievers import QdrantRetriever
from data.sample_cv import CHUNKS, MOTIVATION

app = FastAPI(title="CVMate API")


class AnswerRequest(BaseModel):
    question: str
    job_description: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/answer")
def answer(request: AnswerRequest, x_gemini_key: str = Header()):
    try:
        client = get_client(x_gemini_key)
        chunks = from_strings(CHUNKS)
        retriever = QdrantRetriever(client, chunks, build_index(client, chunks))
        excerpts, text = answer_question(
            client,
            request.question,
            request.job_description,
            retriever,
            MOTIVATION,
        )
    except errors.APIError as e:
        raise HTTPException(status_code=e.code or 502, detail="Gemini request failed.")
    return {"answer": text, "excerpts": excerpts}
