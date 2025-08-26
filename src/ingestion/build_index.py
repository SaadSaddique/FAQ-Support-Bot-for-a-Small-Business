from typing import Tuple
from pathlib import Path
import faiss

from llama_index.core import VectorStoreIndex, StorageContext, load_index_from_storage, Settings
from llama_index.vector_stores.faiss import FaissVectorStore
from llama_index.core.node_parser import SemanticSplitterNodeParser

from src.config import FAISS_DIR, PERSIST_DIR, UPLOAD_DIR, CHUNK_SIZE
from src.utils import rm_tree
from src.ingestion.reader import load_all_uploads

def reset_index():
    rm_tree(FAISS_DIR)
    rm_tree(PERSIST_DIR)

def _infer_embed_dim() -> int:
    vec = Settings.embed_model.get_text_embedding("dimension probe")
    return len(vec)

def make_index() -> Tuple[VectorStoreIndex, int]:
    docs = load_all_uploads(UPLOAD_DIR)
    if not docs:
        raise RuntimeError("No files found in uploads/. Please upload PDF/TXT before indexing.")

    FAISS_DIR.mkdir(parents=True, exist_ok=True)
    PERSIST_DIR.mkdir(parents=True, exist_ok=True)

    # Build empty FAISS in memory using the true embedding size
    embed_dim = _infer_embed_dim()
    faiss_index = faiss.IndexFlatIP(embed_dim)
    vector_store = FaissVectorStore(faiss_index=faiss_index)
    storage_ctx = StorageContext.from_defaults(vector_store=vector_store)

    splitter = SemanticSplitterNodeParser(
        embed_model=Settings.embed_model,
        buffer_size=CHUNK_SIZE,
        breakpoint_percentile_threshold=95,
        include_metadata=True,
    )

    # Split -> embed (local) -> insert -> persist
    index = VectorStoreIndex.from_documents(
        docs,
        storage_context=storage_ctx,
        transformations=[splitter],
        show_progress=True,
    )

    # Persist vector store and docstore (file vs dir handled by FaissVectorStore)
    try:
        vector_store.persist(persist_path=str(FAISS_DIR))
    except Exception:
        # Fallback to raw faiss file
        faiss.write_index(faiss_index, str(FAISS_DIR / "index.faiss"))

    index.storage_context.persist(persist_dir=str(PERSIST_DIR))

    # best-effort node count (varies by LI version)
    try:
        num_nodes = len(index.docstore.docs)
    except Exception:
        num_nodes = -1

    return index, num_nodes

def load_or_raise() -> VectorStoreIndex:
    # Try dir load, then fallback to single file
    try:
        vector_store = FaissVectorStore.from_persist_dir(str(FAISS_DIR))
    except Exception:
        raw = FAISS_DIR / "index.faiss"
        import faiss as _faiss
        if not raw.exists():
            raise
        vector_store = FaissVectorStore(faiss_index=_faiss.read_index(str(raw)))

    storage_ctx = StorageContext.from_defaults(
        vector_store=vector_store,
        persist_dir=str(PERSIST_DIR),
    )
    return load_index_from_storage(storage_ctx)
