from cvmate.config import get_client, GENERATION_MODEL

client = get_client()

response = client.models.generate_content(
    model=GENERATION_MODEL,
    contents="Say hello in one short sentence.",
)

print(response.text)
