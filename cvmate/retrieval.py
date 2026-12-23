import numpy as np

from cvmate.chunks import texts_of
from cvmate.embeddings import embed_texts, cosine_similarity


def build_index(client, chunks):
    return embed_texts(client, texts_of(chunks), "RETRIEVAL_DOCUMENT")


def retrieve_balanced(client, query, chunks, vectors, k_projects=3, k_other=2):
    query_vector = embed_texts(client, [query], "RETRIEVAL_QUERY")[0]
    scores = np.array([cosine_similarity(query_vector, v) for v in vectors])

    project_ids = [i for i, c in enumerate(chunks) if c["type"] == "project"]
    other_ids = [i for i, c in enumerate(chunks) if c["type"] != "project"]

    top_projects = sorted(project_ids, key=lambda i: scores[i], reverse=True)[:k_projects]
    top_other = sorted(other_ids, key=lambda i: scores[i], reverse=True)[:k_other]

    return [chunks[i]["text"] for i in top_projects + top_other]
