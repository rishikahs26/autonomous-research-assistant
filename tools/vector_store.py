import faiss
import numpy as np
from openai import OpenAI
from config.settings import OPENAI_API_KEY, EMBED_MODEL

client = OpenAI(api_key=OPENAI_API_KEY)

class VectorStore:
    def __init__(self, dimension=1536):
        self.index = faiss.IndexFlatL2(dimension)
        self.texts = []

    def add_texts(self, texts):
        embeddings = []

        for text in texts:
            response = client.embeddings.create(
                model=EMBED_MODEL,
                input=text
            )
            embeddings.append(response.data[0].embedding)
            self.texts.append(text)

        vectors = np.array(embeddings).astype("float32")
        self.index.add(vectors)

    def search(self, query, top_k=3):
        response = client.embeddings.create(
            model=EMBED_MODEL,
            input=query
        )

        query_vector = np.array([response.data[0].embedding]).astype("float32")
        distances, indices = self.index.search(query_vector, top_k)

        return [self.texts[i] for i in indices[0] if i < len(self.texts)]
