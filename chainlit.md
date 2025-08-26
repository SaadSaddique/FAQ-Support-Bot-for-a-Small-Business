# 🤖 InfoBuddy
Your smart FAQ & policy assistant — powered by LlamaIndex + local embeddings.

---

## 🚀 Quick Start
1. **➕ Add More Files** (PDF/TXT) — upload as many as you like.
2. **⚙️ Build Index** — prepares a knowledge base from your uploads.
3. Ask questions! InfoBuddy answers **only** from your files.

---

## 🧠 What InfoBuddy Does
- **Semantic chunking** (smart splits for better retrieval)  
- **Local sentence-transformers embeddings** (no API limits)  
- **FAISS vector search** (fast, scalable)  
- **Gemini for generation** (concise, grounded answers)

---

## 💡 Pro Tips
- Prefer clear, well-structured PDFs or clean TXT exports.
- Group related documents and build once for best results.
- Ask focused questions: *“What’s the refund window for holiday orders?”*

---

## 🧩 Buttons Guide
- **➕ Add More Files** — stage new uploads (no indexing yet).  
- **⚙️ Build Index** — index everything you’ve staged.  
- **🗑️ Reset Uploads** — clear staged files.  
- **♻️ Rebuild Index** — re-index after adding more files.  
- **Quick Prompts** — one-tap example questions.

---

## 📚 Example Questions
- *What’s your refund policy?*  
- *Do you offer international shipping?*  
- *How long is the warranty and what’s covered?*  

---

## 🔧 Tech Stack
- **UI:** Chainlit  
- **Retrieval:** LlamaIndex + FAISS  
- **Embeddings:** `sentence-transformers/all-MiniLM-L6-v2`  
- **LLM:** Google Gemini (generation only)

---

<details>
<summary>⚠️ Troubleshooting</summary>

**“Index build failed (429)”**  
You’re hitting an embedding quota. InfoBuddy uses **local embeddings**, so this shouldn’t happen now. If you switched back to Gemini embeddings, either raise your quota or return to local embeddings.

**“Nothing found”**  
Try rephrasing the question, or ensure the document actually contains that policy/section.

**Uploads not indexing**  
Make sure you pressed **Build Index** after staging files.
</details>

---

Made with ❤️ for fast, grounded answers.
