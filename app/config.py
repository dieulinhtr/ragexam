import os

# Đổi MSSV của bạn khi thi
STUDENT_ID = os.getenv("STUDENT_ID", "B22XXXXX")

# Teacher Server base URL, hôm thi lấy theo IP thầy thông báo
TEACHER_BASE_URL = os.getenv(
    "TEACHER_BASE_URL",
    "http://192.168.50.218:8000/api/v1"
)

# Proxy LLM của Teacher Server
PROXY_BASE_URL = os.getenv(
    "PROXY_BASE_URL",
    f"{TEACHER_BASE_URL}/proxy"
)

# Model embedding local
EMBEDDING_MODEL_PATH = os.getenv(
    "EMBEDDING_MODEL_PATH",
    "./models/vietnamese-sbert"
)

VECTOR_DIR = os.getenv("VECTOR_DIR", "./vector_store")
FAISS_INDEX_PATH = os.path.join(VECTOR_DIR, "index.faiss")
CHUNKS_PATH = os.path.join(VECTOR_DIR, "chunks.pkl")

# Config RAG
CHUNK_SIZE_WORDS = int(os.getenv("CHUNK_SIZE_WORDS", "180"))
CHUNK_OVERLAP_WORDS = int(os.getenv("CHUNK_OVERLAP_WORDS", "45"))
TOP_K = int(os.getenv("TOP_K", "8"))
MAX_CONTEXT_CHARS = int(os.getenv("MAX_CONTEXT_CHARS", "6500"))

# Timeout gọi proxy LLM
LLM_TIMEOUT = float(os.getenv("LLM_TIMEOUT", "35"))
