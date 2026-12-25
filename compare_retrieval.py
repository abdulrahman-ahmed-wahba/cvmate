from cvmate.config import get_client
from cvmate.cv_data import load_cv
from cvmate.retrieval import build_index, retrieve_balanced
from cvmate.qdrant_store import build_qdrant_store, retrieve_balanced_qdrant

QUERIES = [
    "Machine learning internship using Python",
    "Experience building RAG applications with LLMs",
    "Forecasting and time series models",
]

client = get_client()
chunks, motivation = load_cv()
vectors = build_index(client, chunks)
store = build_qdrant_store(chunks, vectors)

for query in QUERIES:
    old = retrieve_balanced(client, query, chunks, vectors)
    new = retrieve_balanced_qdrant(client, query, store)

    print("\nQuery:", query)
    print("Same result:", old == new)
    for text in new:
        print("  -", text[:60])
        