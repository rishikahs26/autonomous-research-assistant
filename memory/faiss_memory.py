from tools.vector_store import VectorStore
from utils.helpers import chunk_text

class ResearchMemory:
    def __init__(self):
        self.vector_store = VectorStore()

    def store(self, text):
        chunks = chunk_text(text)
        self.vector_store.add_texts(chunks)

    def retrieve(self, query):
        return self.vector_store.search(query)
