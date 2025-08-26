from pathlib import Path
from typing import List

from llama_index.readers.file import PyMuPDFReader
from llama_index.core import Document

def load_all_uploads(upload_dir: Path) -> List[Document]:
    """
    Loads all PDFs and TXTs from the uploads directory.
    Returns a list of LlamaIndex Documents with metadata.
    """
    docs: List[Document] = []

    # PDFs
    pdfs = list(upload_dir.glob("*.pdf"))
    if pdfs:
        pdf_docs = PyMuPDFReader().load_data([str(p) for p in pdfs])
        for d in pdf_docs:
            # ensure a friendly file_name for citations
            fname = None
            if d.metadata:
                fp = d.metadata.get("file_path", "")
                fname = Path(fp).name if fp else None
            d.metadata = d.metadata or {}
            d.metadata.setdefault("file_name", fname or "document.pdf")
        docs.extend(pdf_docs)

    # TXTs
    for t in upload_dir.glob("*.txt"):
        text = t.read_text(encoding="utf-8", errors="ignore")
        docs.append(Document(text=text, metadata={"file_name": t.name, "source": str(t)}))

    return docs
