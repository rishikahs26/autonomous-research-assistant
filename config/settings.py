import os
from dotenv import load_dotenv

load_dotenv()

HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY")
SEMANTIC_SCHOLAR_API_KEY = os.getenv("SEMANTIC_SCHOLAR_API_KEY")

HF_MODEL = "mistralai/Mistral-7B-Instruct-v0.1"
EMBED_MODEL = "text-embedding-3-small"