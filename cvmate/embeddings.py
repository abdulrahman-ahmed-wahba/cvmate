import numpy as np
from google.genai import types

from cvmate.config import EMBEDDING_MODEL


def embed_texts(client, texts, task_type):
    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=texts,
        config=types.EmbedContentConfig(task_type=task_type),
    )
    return np.array([e.values for e in result.embeddings])


def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
