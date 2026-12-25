from cvmate.chunks import from_strings
from cvmate.config import get_client
from cvmate.retrieval import build_index
from cvmate.retrievers import NumpyRetriever, QdrantRetriever
from data.eval_cv import CHUNKS, QUESTIONS

APP_K = {"project": 3, "other": 2}


def find_rank(results, keyword):
    for rank, text in enumerate(results, start=1):
        if keyword in text:
            return rank


def evaluate(name, retriever, chunks):
    n_projects = sum(c["type"] == "project" for c in chunks)
    n_other = len(chunks) - n_projects
    hit1 = hit3 = app_hits = 0
    total_score = 0

    print(f"\n=== {name} ===")
    for question, keyword in QUESTIONS:
        results = retriever.search(question, k_projects=n_projects, k_other=n_other)
        is_project = any(
            keyword in c["text"] and c["type"] == "project" for c in chunks
        )
        group = "project" if is_project else "other"
        group_texts = results[:n_projects] if is_project else results[n_projects:]
        rank = find_rank(group_texts, keyword)

        hit1 += rank <= 1
        hit3 += rank <= 3
        app_hits += rank <= APP_K[group]
        total_score += 1 / rank
        print(f"rank {rank} ({group}) - {question}")

    n = len(QUESTIONS)
    print(f"Hit@1: {hit1 / n:.2f}")
    print(f"Hit@3: {hit3 / n:.2f}")
    print(f"MRR:   {total_score / n:.2f}")
    print(f"Reaches the app: {app_hits}/{n}")


client = get_client()
chunks = from_strings(CHUNKS)
vectors = build_index(client, chunks)

evaluate("NumPy", NumpyRetriever(client, chunks, vectors), chunks)
evaluate("Qdrant", QdrantRetriever(client, chunks, vectors), chunks)
