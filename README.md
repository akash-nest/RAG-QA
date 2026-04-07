# Academic QA RAG Assistant

A full-stack Retrieval-Augmented Generation (RAG) application that allows you to chat with your documents. It features a robust Python/FastAPI backend powered by LangChain and Groq, and a sleek, modern React frontend.

## 🚀 Features
- **Retrieval-Augmented Generation**: Combines the precision of search (ChromaDB) with the generative power of LLMs (Groq `llama-3.1-8b-instant`).
- **Semantic Search**: Powered by `intfloat/multilingual-e5-large` embeddings for highly accurate document retrieval.
- **Source Citations**: AI responses explicitly cite the exact source document and reference page numbers.
- **FastAPI Backend**: A lightweight, high-performance REST API.
- **React Frontend**: A premium dark-glassmorphism themed chat UI built with Vite.

## 🛠️ Tech Stack
**Backend**: Python, FastAPI, LangChain, LangGraph, ChromaDB, Groq, HuggingFace  
**Frontend**: React, Vite, Vanilla CSS

---

## ⚙️ Getting Started

### 1. Prerequisites
- **Python 3.11+**
- **Node.js 18+**
- A [Groq API Key](https://console.groq.com/)

### 2. Global Setup
Clone the repository and set up your environment variables:
Create a `.env` file in the root directory and add your Groq API key:
```env
GROQ_API_KEY="your_groq_api_key_here"
```

### 3. Backend Setup & Ingestion
Create a virtual environment and install dependencies:
```bash
python -m venv .venv
# Activate the environment
# Windows:
.\.venv\Scripts\activate
# Mac/Linux:
source .venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

**Ingest your documents:**
1. Place your PDF files into the `data/` folder.
2. Run the ingestion script to process the documents and create ChromaDB embeddings:
```bash
python ingest.py
```
*Note: This step may take a few minutes depending on the size of your PDFs and your system, as it downloads and runs a large embedding model locally.*

### 4. Running the Application
You will need two terminal windows to run both the frontend and the backend.

**Terminal 1 (Backend - FastAPI):**
```bash
# Ensure your virtual environment is activated
python -m uvicorn backend.main:app --reload --port 8000
```

**Terminal 2 (Frontend - React):**
```bash
cd frontend
npm install
npm run dev -- --port 5173 
```

### 5. Start Chatting
Open your browser and navigate to:
👉 **http://localhost:5173**

---

## 📁 Project Structure
```text
RAG-main/
├── backend/          # FastAPI server endpoints
│   └── main.py
├── frontend/         # React + Vite application
│   ├── src/
│   │   ├── components/ # Chat UI components
│   │   └── index.css   # Dark glassmorphism styles
├── data/             # Your source PDF files go here
├── docs/chroma/      # Persistent ChromaDB vector database
├── config.py         # App configuration settings
├── ingest.py         # Script to parse PDFs and vectorize them
├── requirements.txt  # Python dependencies
└── .env              # Secrets (Not tracked in git)
```
