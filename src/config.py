from pathlib import Path

# -----------------------------
# Models (Gemini)
# -----------------------------
GEMINI_GENERATION_MODEL = "models/gemini-1.5-flash"
GEMINI_EMBED_MODEL = "text-embedding-004"

# -----------------------------
# Chunking / Retrieval
# -----------------------------
CHUNK_SIZE = 800           # used as buffer for semantic splitter
TOP_K = 4                  # retrieved chunks per question

# -----------------------------
# Paths
# -----------------------------
BASE_DIR = Path(__file__).resolve().parents[1]
UPLOAD_DIR = BASE_DIR / "data" / "uploads"
FAISS_DIR = BASE_DIR / "storage" / "faiss_index"
PERSIST_DIR = BASE_DIR / "storage" / "llamaindex_persist"

# -----------------------------
# Guardrail
# -----------------------------
NOT_FOUND_MSG = "I couldn’t find this in the uploaded FAQs."
