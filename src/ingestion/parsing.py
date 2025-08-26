from llama_index.core import Document, Settings
from llama_index.core.node_parser import SemanticSplitterNodeParser
from src.config import CHUNK_SIZE

def to_nodes(docs: list[Document]):
    splitter = SemanticSplitterNodeParser(
        embed_model=Settings.embed_model,      # <-- local sentence-transformers now
        buffer_size=CHUNK_SIZE,
        breakpoint_percentile_threshold=95,
        include_metadata=True,
    )
    return splitter.get_nodes_from_documents(docs)
