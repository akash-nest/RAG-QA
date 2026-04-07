import os
import sys
import pandas as pd
from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# LangGraph and LangChain imports
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import START, MessagesState, StateGraph
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_community.vectorstores import Chroma
from langchain_groq import ChatGroq
from langchain_community.embeddings import HuggingFaceEmbeddings

# Add parent dir to path so we can import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import config

load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))

# --- App Setup ---
app = FastAPI(title="RAG Academic QA API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Initialize Models and DB (once on startup) ---
print("Loading embedding model...")
embeddings = HuggingFaceEmbeddings(model_name=config.EMBEDDING_MODEL_NAME)

print("Loading ChromaDB...")
vectordb = Chroma(
    persist_directory=os.path.join(os.path.dirname(os.path.dirname(__file__)), config.CHROMA_PERSIST_DIRECTORY),
    embedding_function=embeddings
)

print("Loading Groq LLM...")
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.0,
    max_tokens=400
)

# --- LangGraph Workflow ---
def call_model(state: MessagesState):
    system_prompt = (
        "You are an assistant for question-answering tasks. "
        "Use the following pieces of retrieved context to answer the question. "
        "If you don't know the answer, just say that you don't know. "
        "Use three sentences maximum and keep the answer concise."
    )
    messages = [SystemMessage(content=system_prompt)] + state["messages"]
    response = llm.invoke(messages)
    return {"messages": response}

workflow = StateGraph(state_schema=MessagesState)
workflow.add_node("model", call_model)
workflow.add_edge(START, "model")
memory = MemorySaver()
langgraph_app = workflow.compile(checkpointer=memory)

print("✅ All models and DB loaded. API is ready.")

# --- Request / Response Schemas ---
class ChatRequest(BaseModel):
    question: str
    thread_id: str = "default_session"

class ChatResponse(BaseModel):
    answer: str
    source_document: str
    page_numbers: str

# --- Endpoints ---
@app.get("/health")
def health():
    count = vectordb._collection.count()
    return {"status": "ok", "chroma_documents": count}

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        # 1. Retrieve relevant docs
        docs = vectordb.similarity_search_with_score(request.question, k=3)
        df = pd.DataFrame(
            [
                (
                    request.question,
                    doc[0].page_content,
                    doc[0].metadata.get("source", "Unknown"),
                    doc[0].metadata.get("page", "N/A"),
                    doc[1],
                )
                for doc in docs
            ],
            columns=["query", "paragraph", "document", "page_number", "relevant_score"],
        )
        context = "\n\n".join(df["paragraph"])

        # 2. Build message with context
        human_msg = HumanMessage(content=f"Context: {context}\n\nQuestion: {request.question}")

        # 3. Invoke LangGraph
        result = langgraph_app.invoke(
            {"messages": [human_msg]},
            config={"configurable": {"thread_id": request.thread_id}},
        )
        answer = result["messages"][-1].content

        # 4. Extract metadata
        source = df["document"].iloc[0] if not df.empty else "N/A"
        pages = df["page_number"].drop_duplicates().head(3).astype(str).tolist()
        pages_str = ", ".join(pages) if pages else "N/A"

        return ChatResponse(answer=answer, source_document=source, page_numbers=pages_str)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
