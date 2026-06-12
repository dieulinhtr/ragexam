from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.schemas import UploadRequest, UploadResponse, AskRequest, AskResponse, HealthResponse
from app.rag import RAGStore
from app.llm_client import build_prompt, call_proxy_llm, parse_answer, heuristic_answer

app = FastAPI(title="Student RAG Server", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

rag_store = RAGStore()

# Khi server bật lại, tự load vector DB cũ nếu có
try:
    rag_store.load()
except Exception as e:
    print(f"[WARN] Không load được vector DB cũ: {e}")


@app.get("/health", response_model=HealthResponse)
def health():
    return {
        "status": "ok",
        "vector_loaded": rag_store.is_ready(),
        "chunks": len(rag_store.chunks),
    }


@app.post("/upload", response_model=UploadResponse)
def upload(req: UploadRequest):
    doc_id, num_chunks = rag_store.build_from_text(
        text=req.text,
        doc_id=req.doc_id,
    )
    return {
        "status": "success",
        "doc_id": doc_id,
        "chunks": num_chunks,
    }


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    contexts = rag_store.retrieve(req.question)

    # Nếu chưa có tài liệu, vẫn trả A để không crash schema
    if not contexts:
        return {
            "answer": "A",
            "sources": [],
        }

    prompt = build_prompt(req.question, contexts)

    # try:
    #     raw = call_proxy_llm(prompt)
    #     answer = parse_answer(raw)
    # except Exception as e:
    #     print(f"[WARN] Proxy LLM lỗi, dùng heuristic fallback: {e}")
    #     answer = heuristic_answer(req.question, contexts)

    # LOCAL TEST: không gọi Proxy LLM, chỉ dùng heuristic
    # Khi thi thật thì đổi USE_LLM = True
    USE_LLM = False

    if USE_LLM:
        try:
            raw = call_proxy_llm(prompt)
            answer = parse_answer(raw)
        except Exception as e:
            print(f"[WARN] Proxy LLM lỗi, dùng heuristic fallback: {e}")
            answer = heuristic_answer(req.question, contexts)
    else:
        answer = heuristic_answer(req.question, contexts)
    #hết test


    sources = [chunk for chunk, score in contexts[:3]]

    return {
        "answer": answer,
        "sources": sources,
    }
