# 🤖 InfoBuddy

[![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)](https://www.python.org/) 
[![LlamaIndex](https://img.shields.io/badge/LlamaIndex-RAG-orange)](https://github.com/jerryjliu/llama_index) 
[![Chainlit](https://img.shields.io/badge/Chainlit-UI-green)](https://docs.chainlit.io) 
[![Gemini](https://img.shields.io/badge/Gemini-LLM-purple)](https://ai.google.dev/)

InfoBuddy is an AI-powered FAQ & Policy Assistant built with **Chainlit**, **LlamaIndex**, **FAISS**, and **Gemini**.  
Upload your company FAQs, policies, or manuals (PDF/TXT), build an index, and get **fast, grounded answers** — only from your docs.

---

## ✨ Features
- 📂 Upload multiple files (PDF/TXT)  
- 🧩 Semantic chunking (smart text splitting for better retrieval)  
- 🔍 FAISS vector search for fast lookups  
- 🧠 Local **sentence-transformers embeddings** (no API quotas)  
- 🤝 Gemini for concise, contextual answers  
- ⚡ Interactive Chainlit UI with file staging & quick prompts  

---

## 📂 Project Structure
```
FAQ-RAG-Bot/
├── src/
│   ├── app/              # Chainlit app (main UI logic)
│   ├── ingestion/        # Index building, parsing
│   ├── llm/              # LLM & embedding settings
│   ├── retrieval/        # Retrieval utilities
│   └── config.py         # Config values
├── storage/              # FAISS index + persistence (ignored in git)
├── data/uploads/         # Uploaded docs (ignored in git)
├── .env                  # API keys (ignored in git)
├── requirements.txt      # Python dependencies
├── chainlit.md           # Sidebar guide
└── README.md             # This file
```

---

## 🚀 Getting Started

### 1. Clone the repo
```bash
git clone https://github.com/your-username/FAQ-RAG-Bot.git
cd FAQ-RAG-Bot
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate   # Mac/Linux
venv\Scripts\activate      # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up environment
Create a `.env` file in the project root:
```
GEMINI_API_KEY=your_api_key_here
```

### 5. Run InfoBuddy
```bash
$env:PYTHONPATH = (Get-Location).Path   # (PowerShell, Windows)
chainlit run src/app/chainlit_app.py -w
```

Then open 👉 `http://localhost:8000` in your browser.

---

## 🖼️ Demo
- **Staging area**: Upload multiple files before building index.  
- **Build Index**: Process staged files into FAISS.  
- **Ask Questions**: InfoBuddy answers only from your uploaded docs.  
- **Quick Prompts**: One-click example questions.  

---

## 📜 License
MIT License — free to use and modify.

---

Made with ❤️ using Chainlit + LlamaIndex.
