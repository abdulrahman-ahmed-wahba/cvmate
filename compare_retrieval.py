from cvmate.config import get_client
from cvmate.cv_data import load_cv
from cvmate.retrieval import build_index
from cvmate.retrievers import NumpyRetriever, QdrantRetriever

QUERIES = [
    "Machine learning internship using Python",
    "Experience building RAG applications with LLMs",
    "Forecasting and time series models",
]

client = get_client()
chunks, motivation = load_cv()
vectors = build_index(client, chunks)

numpy_retriever = NumpyRetriever(client, chunks, vectors)
qdrant_retriever = QdrantRetriever(client, chunks, vectors)

for query in QUERIES:
    old = numpy_retriever.search(query)
    new = qdrant_retriever.search(query)

    print("\nQuery:", query)
    print("Same result:", old == new)
    for text in new:
        print("  -", text[:60])
        