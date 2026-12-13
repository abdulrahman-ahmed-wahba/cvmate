import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

GENERATION_MODEL = "gemini-3.5-flash"
EMBEDDING_MODEL = "gemini-embedding-001"


def get_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY was not found. Create a .env file in the project "
            "root with a line like: GEMINI_API_KEY=your_key_here"
        )
    return genai.Client(api_key=api_key)
