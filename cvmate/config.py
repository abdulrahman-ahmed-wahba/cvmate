import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

GENERATION_MODEL = "gemini-3.5-flash"
EMBEDDING_MODEL = "gemini-embedding-001"


def get_client(api_key=None):
    api_key = api_key or os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "No API key found. Set GEMINI_API_KEY in a .env file, "
            "or pass a key to get_client()."
        )
    return genai.Client(api_key=api_key)
