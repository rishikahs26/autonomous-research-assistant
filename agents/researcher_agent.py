from tools.arxiv_tool import search_arxiv
from tools.semantic_scholar_tool import search_semantic_scholar

def run_researcher_agent(topic):
    arxiv_results = search_arxiv(topic)
    semantic_results = search_semantic_scholar(topic)

    return {
        "arxiv": arxiv_results,
        "semantic_scholar": semantic_results
    }
