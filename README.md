# RAG Exam Student Server

## 1. Cài môi trường

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Tải embedding model trước khi thi

```bash
python download_model.py
```

Model sẽ được lưu tại:

```text
./models/vietnamese-sbert
```

## 3. Chạy Student Server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 4. Test local RAG

Mở terminal khác:

```bash
.venv\Scripts\activate
python test_local_rag.py
```

## 5. Test như thi thật bằng Mock Teacher

Terminal 1:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Terminal 2:

```bash
uvicorn mock_teacher:app --host 127.0.0.1 --port 9000
```

Sửa `TEACHER_BASE_URL` trong `register.py`, `evaluate.py` thành:

```text
http://127.0.0.1:9000/api/v1
```

Sau đó chạy:

```bash
python register.py http://127.0.0.1:8000
python evaluate.py false
python evaluate.py true
```

## 6. Khi thi thật

Đổi trong các file:

```text
STUDENT_ID = "MSSV_CUA_BAN"
TEACHER_BASE_URL = "http://IP_TEACHER:8000/api/v1"
```

Lấy IP máy bạn:

```bash
ipconfig
```

Register:

```bash
python register.py http://IP_MAY_BAN:8000
```

Evaluate lần đầu:

```bash
python evaluate.py false
```

Evaluate các lần sau nếu đã có vector DB:

```bash
python evaluate.py true
```
