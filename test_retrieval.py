from cvmate.config import get_client
from cvmate.cv_data import load_cv
from cvmate.retrieval import build_index, retrieve_balanced

client = get_client()
chunks, motivation = load_cv()
vectors = build_index(client, chunks)

job_description = """
Junior ML Engineer at a startup building forecasting tools.
Requirements: Python, basic ML knowledge, interest in time series.
"""

query = "Why do you want this job?" + "\n" + job_description
results = retrieve_balanced(client, query, chunks, vectors)

for r in results:
    print("-", r[:80])
    