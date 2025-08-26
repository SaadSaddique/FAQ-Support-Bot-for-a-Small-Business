import chainlit as cl
from pathlib import Path
from typing import List, Tuple, Optional

# Boot LLM/embeddings (Gemini LLM + local sentence-transformers embeddings)
import src.llm.settings as _gemini_boot  # noqa: F401

from src.config import UPLOAD_DIR, NOT_FOUND_MSG, CHUNK_SIZE
from src.utils import clear_and_copy_uploads
from src.ingestion.build_index import reset_index, make_index, load_or_raise
from src.retrieval.retriever import retrieve, format_sources
from llama_index.core import Settings

APP_NAME = "InfoBuddy"

SYSTEM_PROMPT = (
    "You are a support assistant. Answer ONLY using the supplied context.\n"
    "If the answer is not present, say exactly: \"I couldn’t find this in the uploaded FAQs.\""
)

# ---------- helpers ----------
def _fmt_size(n):
    try:
        n = float(n or 0)
    except Exception:
        return "-"
    units = ["B", "KB", "MB", "GB"]
    i = 0
    while n >= 1024 and i < len(units) - 1:
        n /= 1024.0
        i += 1
    return f"{n:.1f} {units[i]}"

def _read_file_bytes(f) -> Optional[Tuple[str, bytes]]:
    name = getattr(f, "name", "upload.bin")
    if hasattr(f, "content") and isinstance(getattr(f, "content"), (bytes, bytearray)):
        return (name, f.content)
    p = Path(getattr(f, "path", ""))
    if p.is_file():
        return (name, p.read_bytes())
    return None

def _stage_files(staged: List[Tuple[str, bytes]], new_files) -> List[Tuple[str, bytes]]:
    for f in new_files:
        got = _read_file_bytes(f)
        if got:
            staged.append(got)
    return staged

async def _render_banner():
    await cl.Message(
        content=(
            f"# 🤖 **{APP_NAME}**\n"
            "Your smart FAQ & policy assistant.\n\n"
            "1) **Add More Files** as many times as you want (PDF/TXT)\n"
            "2) Press **Build Index** when you’re ready\n"
            "3) Ask questions—InfoBuddy answers *only* from your uploads\n"
        )
    ).send()

async def _render_upload_status():
    staged: List[Tuple[str, bytes]] = cl.user_session.get("staged_files", [])
    if not staged:
        await cl.Message(
            content=(
                "**No files staged yet.**\n"
                "Use the buttons below to add files. When ready, click **Build Index**."
            )
        ).send()
        return
    lines = [f"- {name} ({_fmt_size(len(data))})" for name, data in staged]
    await cl.Message(content="**Staged files:**\n" + "\n".join(lines)).send()

def A(name: str, label: str, value: Optional[str] = None):
    # some Chainlit builds require payload={}
    return cl.Action(name=name, value=value or name, label=label, payload={})

async def _render_actions_initial():
    await cl.Message(
        content="### Actions",
        actions=[
            A("add_files", "➕ Add More Files"),
            A("build_index", "⚙️ Build Index"),
            A("reset_uploads", "🗑️ Reset Uploads"),
        ],
    ).send()

async def _render_actions_post_index():
    await cl.Message(
        content="### Quick Prompts",
        actions=[
            A("ask_refund", "💬 What's your refund policy?"),
            A("ask_shipping", "🚚 Shipping timelines"),
            A("ask_warranty", "🛡️ Warranty length"),
            A("add_files", "➕ Add More Files"),
            A("rebuild_index", "♻️ Rebuild Index"),
        ],
    ).send()

# ---------- chat lifecycle ----------
@cl.on_chat_start
async def start():
    cl.user_session.set("staged_files", [])     # list[(name, bytes)]
    cl.user_session.set("index", None)

    # Brand the chat title (works on newer Chainlit; harmless otherwise)
    try:
        await cl.ChatSettings(name=APP_NAME).send()
    except Exception:
        pass

    await _render_banner()
    await _render_upload_status()
    await _render_actions_initial()

@cl.action_callback("add_files")
async def on_add_files(action):
    new_files = await cl.AskFileMessage(
        content="Drop files here or click to browse (PDF/TXT).",
        accept=["application/pdf", "text/plain"],
        max_size_mb=50,
        max_files=10,
        timeout=600,
        raise_on_timeout=False,
    ).send()

    if not new_files:
        await cl.Message(content="No files selected.").send()
        await _render_actions_initial()
        return

    staged: List[Tuple[str, bytes]] = cl.user_session.get("staged_files", [])
    staged = _stage_files(staged, new_files)
    cl.user_session.set("staged_files", staged)

    await _render_upload_status()
    await _render_actions_initial()

@cl.action_callback("reset_uploads")
async def on_reset_uploads(action):
    cl.user_session.set("staged_files", [])
    await cl.Message(content="✅ Cleared staged files.").send()
    await _render_upload_status()
    await _render_actions_initial()

@cl.action_callback("build_index")
async def on_build_index(action):
    staged: List[Tuple[str, bytes]] = cl.user_session.get("staged_files", [])
    if not staged:
        await cl.Message(content="❗ No files staged. Click **Add More Files** first.").send()
        await _render_actions_initial()
        return

    # Persist staged files to uploads/
    clear_and_copy_uploads(UPLOAD_DIR, staged)

    await cl.Message(content="⏳ Building your knowledge base…").send()
    try:
        reset_index()
        index, num_chunks = make_index()
        cl.user_session.set("index", index)
        await cl.Message(
            content=(
                f"✅ **{APP_NAME} is ready**\n"
                f"- Files: **{len(staged)}**\n"
                f"- Chunks indexed: **{num_chunks}**\n"
                f"- Embeddings: local sentence-transformers\n"
                f"- Chunking: semantic splitter (buffer {CHUNK_SIZE})\n\n"
                f"Ask a question or use a quick prompt below."
            )
        ).send()
        await _render_actions_post_index()
    except Exception as e:
        await cl.Message(content=f"❌ Index build failed: `{e}`").send()
        await _render_actions_initial()

@cl.action_callback("rebuild_index")
async def on_rebuild_index(action):
    staged: List[Tuple[str, bytes]] = cl.user_session.get("staged_files", [])
    if not staged:
        await cl.Message(content="❗ No files staged. Click **Add More Files** first.").send()
        await _render_actions_initial()
        return
    clear_and_copy_uploads(UPLOAD_DIR, staged)

    await cl.Message(content="🔁 Rebuilding index…").send()
    try:
        reset_index()
        index, num_chunks = make_index()
        cl.user_session.set("index", index)
        await cl.Message(content=f"✅ Rebuilt. Chunks: **{num_chunks}**").send()
        await _render_actions_post_index()
    except Exception as e:
        await cl.Message(content=f"❌ Rebuild failed: `{e}`").send()
        await _render_actions_initial()

# Quick prompt buttons
@cl.action_callback("ask_refund")
async def on_ask_refund(action):
    await on_message(cl.Message(content="What’s your refund policy?"))

@cl.action_callback("ask_shipping")
async def on_ask_shipping(action):
    await on_message(cl.Message(content="What are the shipping timelines?"))

@cl.action_callback("ask_warranty")
async def on_ask_warranty(action):
    await on_message(cl.Message(content="How long is the warranty?"))

@cl.on_message
async def on_message(msg: cl.Message):
    index = cl.user_session.get("index")
    if index is None:
        await cl.Message(content="ℹ️ No index yet. Add files and click **Build Index** first.").send()
        await _render_actions_initial()
        return

    nodes = retrieve(index, msg.content)
    if not nodes:
        await cl.Message(content=NOT_FOUND_MSG).send()
        return

    context_blocks = [f"[{i}] {nw.node.get_content()}" for i, nw in enumerate(nodes, start=1)]
    prompt = (
        f"{SYSTEM_PROMPT}\n\n"
        f"User question:\n{msg.content}\n\n"
        f"Context:\n" + "\n\n".join(context_blocks) + "\n\n"
        f"Answer concisely:"
    )

    try:
        llm = Settings.llm
        completion = await llm.acomplete(prompt)
        answer = completion.text.strip()
    except Exception as e:
        answer = f"LLM error: {e}"

    sources = format_sources(nodes)
    await cl.Message(content=f"{answer}\n\n**Sources:** {sources}").send()
