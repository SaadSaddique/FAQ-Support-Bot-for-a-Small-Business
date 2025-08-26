from typing import List
from llama_index.core import VectorStoreIndex
from llama_index.core.schema import NodeWithScore  # moved here in newer versions
from src.config import TOP_K

def retrieve(index: VectorStoreIndex, query: str) -> List[NodeWithScore]:
    retriever = index.as_retriever(similarity_top_k=TOP_K)
    return retriever.retrieve(query)

def format_sources(nodes: List[NodeWithScore]) -> str:
    """
    Builds a compact 'Sources: ...' string using titles/sections or filenames plus page numbers.
    """
    parts: List[str] = []
    for n in nodes:
        meta = n.node.metadata or {}
        title = meta.get("title") or meta.get("section") or meta.get("file_name") or "Source"
        page = meta.get("page_label") or meta.get("page") or meta.get("page_number")
        if page is not None:
            parts.append(f"{title} (p.{page})")
        else:
            parts.append(title)

    # de-dup while preserving order
    seen = set()
    uniq = [p for p in parts if not (p in seen or seen.add(p))]
    return ", ".join(uniq) if uniq else "—"
