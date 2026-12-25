from cvmate.retrieval import build_index, retrieve_balanced
from cvmate.qdrant_store import build_qdrant_store, retrieve_balanced_qdrant


class NumpyRetriever:
    def __init__(self, client, chunks, vectors):
        self.client = client
        self.chunks = chunks
        self.vectors = vectors

    def search(self, query, k_projects=3, k_other=2):
        return retrieve_balanced(
            self.client, query, self.chunks, self.vectors, k_projects, k_other
        )


class QdrantRetriever:
    def __init__(self, client, chunks, vectors):
        self.client = client
        self.store = build_qdrant_store(chunks, vectors)

    def search(self, query, k_projects=3, k_other=2):
        return retrieve_balanced_qdrant(
            self.client, query, self.store, k_projects, k_other
        )
    