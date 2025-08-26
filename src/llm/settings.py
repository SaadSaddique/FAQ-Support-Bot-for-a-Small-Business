import os
from dotenv import load_dotenv
from llama_index.core import Settings
from llama_index.llms.gemini import Gemini

# robust import for different LI versions
try:
    from llama_index.embeddings.huggingface import HuggingFaceEmbedding
except Exception:
    from llama_index.embeddings.huggingface_base import HuggingFaceEmbedding  # fallback

from src.config import GEMINI_GENERATION_MODEL

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError("GEMINI_API_KEY is missing. Add it to your .env.")

# LLM stays Gemini
Settings.llm = Gemini(api_key=api_key, model=GEMINI_GENERATION_MODEL)

# Local embeddings (no quotas)
LOCAL_EMBED_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"  # or "BAAI/bge-small-en-v1.5"
Settings.embed_model = HuggingFaceEmbedding(model_name=LOCAL_EMBED_MODEL_NAME)
