from cvmate.config import get_client
from cvmate.embeddings import embed_texts, cosine_similarity

client = get_client()

texts = [
    "Electricity load forecasting with LightGBM",
    "Predicting power consumption of factories",
    "Chocolate cake recipe",
]

vectors = embed_texts(client, texts, "RETRIEVAL_DOCUMENT")

print("shape:", vectors.shape)
print("forecasting vs power:", round(float(cosine_similarity(vectors[0], vectors[1])), 3))
print("forecasting vs cake: ", round(float(cosine_similarity(vectors[0], vectors[2])), 3))
