import requests
from config.settings import SEMANTIC_SCHOLAR_API_KEY

def search_semantic_scholar(query, limit=5):
    url = "https://api.semanticscholar.org/graph/v1/paper/search"

    headers = {}
    if SEMANTIC_SCHOLAR_API_KEY:
        headers["x-api-key"] = SEMANTIC_SCHOLAR_API_KEY

    params = {
        "query": query,
        "limit": limit,
        "fields": "title,abstract,year"
    }

    response = requests.get(url, headers=headers, params=params)
    data = response.json()

    papers = []
    for paper in data.get("data", []):
        papers.append({
            "title": paper.get("title"),
            "abstract": paper.get("abstract"),
            "year": paper.get("year")
        })

    return papers
