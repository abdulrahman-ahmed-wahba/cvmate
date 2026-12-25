from qdrant_client import QdrantClient, models

from cvmate.embeddings import embed_texts

COLLECTION = "cv_chunks"


def build_qdrant_store(chunks, vectors):
    store = QdrantClient(":memory:")
    store.create_collection(
        collection_name=COLLECTION,
        vectors_config=models.VectorParams(
            size=len(vectors[0]), distance=models.Distance.COSINE
        ),
    )
    points = [
        models.PointStruct(id=i, vector=v.tolist(), payload=c)
        for i, (c, v) in enumerate(zip(chunks, vectors))
    ]
    store.upsert(collection_name=COLLECTION, points=points)
    return store


def retrieve_balanced_qdrant(client, query, store, k_projects=3, k_other=2):
    query_vector = embed_texts(client, [query], "RETRIEVAL_QUERY")[0].tolist()
    is_project = models.FieldCondition(
        key="type", match=models.MatchValue(value="project")
    )

    def search(query_filter, k):
        result = store.query_points(
            collection_name=COLLECTION,
            query=query_vector,
            query_filter=query_filter,
            limit=k,
        )
        return [p.payload["text"] for p in result.points]

    projects = search(models.Filter(must=[is_project]), k_projects)
    others = search(models.Filter(must_not=[is_project]), k_other)
    return projects + others
