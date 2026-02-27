import requests
import xml.etree.ElementTree as ET
from urllib.parse import quote


def search_arxiv(query, max_results=5):
    try:
        # Encode query properly
        encoded_query = quote(query)

        url = (
            f"http://export.arxiv.org/api/query?"
            f"search_query=all:{encoded_query}&start=0&max_results={max_results}"
        )

        response = requests.get(url, timeout=10)

        # Check if response is XML
        if "xml" not in response.headers.get("Content-Type", ""):
            print("ArXiv returned non-XML response")
            return []

        root = ET.fromstring(response.text)

        papers = []
        namespace = {"atom": "http://www.w3.org/2005/Atom"}

        for entry in root.findall("atom:entry", namespace):
            title = entry.find("atom:title", namespace)
            summary = entry.find("atom:summary", namespace)
            link = entry.find("atom:id", namespace)

            papers.append({
                "title": title.text.strip() if title is not None else "",
                "abstract": summary.text.strip() if summary is not None else "",
                "link": link.text.strip() if link is not None else ""
            })

        return papers

    except Exception as e:
        print("ArXiv Error:", e)
        return []
