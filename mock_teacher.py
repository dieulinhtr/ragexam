import time
import httpx
from fastapi import FastAPI, Header
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="Mock Teacher Server")

registered = {}


class RegisterPayload(BaseModel):
    server_url: str


class EvaluateRequest(BaseModel):
    document_received: Optional[bool] = False


SAMPLE_DOC = """
PTIT là Học viện Công nghệ Bưu chính Viễn thông. PTIT được thành lập năm 1997.
RAG là viết tắt của Retrieval-Augmented Generation, nghĩa là sinh câu trả lời có tăng cường truy xuất.
Trong hệ thống RAG, tài liệu được chia thành các chunk, sau đó được embedding và lưu vào vector database.
FAISS là thư viện thường dùng để tìm kiếm vector tương đồng nhanh.
FastAPI là framework Python dùng để xây dựng API nhanh và tiện lợi.
Embedding model trong bài thi là keepitreal/vietnamese-sbert và cần chạy local.
"""

QUESTIONS = [
    {
        "question": "PTIT được thành lập năm nào? A. 1990 B. 1997 C. 2001 D. 2020",
        "answer": "B",
    },
    {
        "question": "RAG là viết tắt của gì? A. Random Answer Generation B. Retrieval-Augmented Generation C. Ranking And Graph D. Read After Generate",
        "answer": "B",
    },
    {
        "question": "FAISS thường dùng để làm gì? A. Dịch máy B. Tìm kiếm vector tương đồng C. Tạo giao diện D. Nén ảnh",
        "answer": "B",
    },
    {
        "question": "Framework Python nào dùng để xây dựng API trong bài? A. FastAPI B. React C. MySQL D. Docker",
        "answer": "A",
    },
    {
        "question": "Model embedding dùng trong bài thi là gì? A. bert-base-uncased B. keepitreal/vietnamese-sbert C. GPT-4 D. ResNet50",
        "answer": "B",
    },
]


@app.post("/api/v1/competition/register")
def register(payload: RegisterPayload, x_student_id: str = Header(...)):
    registered[x_student_id] = payload.server_url.rstrip("/")
    return {
        "message": "Đăng ký thành công!",
        "student_id": x_student_id,
        "server_url": payload.server_url,
    }


@app.post("/api/v1/competition/evaluate")
def evaluate(payload: EvaluateRequest, x_student_id: str = Header(...)):
    if x_student_id not in registered:
        return {
            "message": "Chưa register",
            "final_score": 0,
        }

    server_url = registered[x_student_id]
    score = 0

    with httpx.Client(timeout=120) as client:
        if not payload.document_received:
            up = client.post(
                f"{server_url}/upload",
                json={
                    "doc_id": "mock_doc",
                    "text": SAMPLE_DOC,
                },
            )
            print("UPLOAD:", up.status_code, up.text)

        for q in QUESTIONS:
            start = time.time()
            try:
                res = client.post(
                    f"{server_url}/ask",
                    json={"question": q["question"]},
                    timeout=60,
                )
                elapsed = time.time() - start
                data = res.json()
                pred = data.get("answer")
                ok = pred == q["answer"]
                score += int(ok)
                print(f"Q: {q['question']}")
                print(f"Pred={pred}, Gold={q['answer']}, OK={ok}, time={elapsed:.2f}s")
            except Exception as e:
                print("ASK ERROR:", e)

    return {
        "message": x_student_id,
        "final_score": float(score),
        "total": len(QUESTIONS),
    }


@app.post("/api/v1/competition/reset")
def reset(x_student_id: str = Header(...)):
    return {
        "status": "success",
        "message": f"Đã reset trạng thái thi của sinh viên {x_student_id}",
        "score": 0.0,
    }


@app.get("/api/v1/competition/result")
def result(x_student_id: str = Header(...)):
    return {
        "student_id": x_student_id,
        "score": 0.0,
        "status": "mock",
        "current_question": 0,
    }
