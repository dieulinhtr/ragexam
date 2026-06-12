# Terminal 1: Chạy Student Server

# Sau khi clone:

# cd rag_exam_full_code

# python -m venv .venv
# .venv\Scripts\activate

# pip install -r requirements.txt

# python download_model.py

# Sau đó chạy server:

# uvicorn app.main:app --host 0.0.0.0 --port 8000

# Giữ nguyên cửa sổ này.

# Nếu thấy:

# Uvicorn running on http://0.0.0.0:8000

# là OK.

# Terminal 2: Register + Evaluate

# Mở PowerShell mới:

# cd rag_exam_full_code
# .venv\Scripts\activate

# Lấy IP:

# ipconfig

# Ví dụ:

# IPv4 Address: 192.168.50.123

# Register:

# python register.py http://192.168.50.123:8000

# Nếu ra:

# {
#   "message": "Đăng ký thành công!"
# }

# thì OK.

# Evaluate lần đầu
# python evaluate.py false

# Ý nghĩa:

# document_received = false

# Teacher sẽ gửi document.

# Server bạn:

# chunking
# embedding
# FAISS
# save vector DB
# Evaluate lần sau
# python evaluate.py true

# Teacher không upload document nữa.

# Chỉ hỏi 100 câu.

# Nhanh hơn rất nhiều.

# Thứ mình sẽ làm ngày thi

# Mình sẽ ghi ra giấy hoặc Notepad:

# 1. git clone ...
# 2. cd rag_exam_full_code

# 3. python -m venv .venv
# 4. .venv\Scripts\activate

# 5. pip install -r requirements.txt

# 6. python download_model.py

# 7. uvicorn app.main:app --host 0.0.0.0 --port 8000

# (Terminal mới)

# 8. ipconfig

# 9. python register.py http://IP_CUA_MINH:8000

# 10. python evaluate.py false

# 11. python evaluate.py true

# Có 2 nhóm cần sửa khi muốn kéo điểm:

# 1. Sửa để “không chết” nếu JSON hơi khác mẫu

# Hiện tại code của bạn đúng theo schema slide, nhưng nếu thầy gửi khác tên biến một chút thì có thể lỗi. Nên sửa /upload và /ask cho mềm hơn.

# Trong app/main.py, nên thay bằng bản nhận dict linh hoạt:

# from fastapi import FastAPI, Request

# Sửa /upload:

# @app.post("/upload")
# async def upload_flexible(request: Request):
#     data = await request.json()

#     text = (
#         data.get("text")
#         or data.get("document")
#         or data.get("content")
#         or data.get("data")
#         or ""
#     )

#     doc_id = (
#         data.get("doc_id")
#         or data.get("document_id")
#         or data.get("id")
#         or None
#     )

#     if not text:
#         return {
#             "status": "error",
#             "doc_id": doc_id,
#             "chunks": 0,
#         }

#     doc_id, num_chunks = rag_store.build_from_text(
#         text=text,
#         doc_id=doc_id,
#     )

#     return {
#         "status": "success",
#         "doc_id": doc_id,
#         "chunks": num_chunks,
#     }

# Sửa /ask:

# @app.post("/ask")
# async def ask_flexible(request: Request):
#     data = await request.json()

#     question = (
#         data.get("question")
#         or data.get("query")
#         or data.get("prompt")
#         or data.get("text")
#         or ""
#     )

#     if not question:
#         return {
#             "answer": "A",
#             "sources": [],
#         }

#     contexts = rag_store.retrieve(question)

#     if not contexts:
#         return {
#             "answer": "A",
#             "sources": [],
#         }

#     prompt = build_prompt(question, contexts)

#     try:
#         raw = call_proxy_llm(prompt)
#         answer = parse_answer(raw)
#     except Exception as e:
#         print(f"[WARN] Proxy LLM lỗi, dùng heuristic fallback: {e}")
#         answer = heuristic_answer(question, contexts)

#     sources = [chunk for chunk, score in contexts[:3]]

#     return {
#         "answer": answer,
#         "sources": sources,
#     }

# Như vậy nếu thầy gửi:

# {"text": "..."}

# hoặc:

# {"document": "..."}

# vẫn chạy.

# Nếu thầy gửi:

# {"question": "..."}

# hoặc:

# {"query": "..."}

# vẫn chạy.

# Tuy nhiên theo slide chuẩn thì vẫn là text và question.

# 2. Sửa để điểm tốt hơn

# Các chỗ nên chỉnh nhất là trong app/config.py.

# Đổi:

# CHUNK_SIZE_WORDS = 180
# CHUNK_OVERLAP_WORDS = 45
# TOP_K = 8
# MAX_CONTEXT_CHARS = 6500

# thành:

# CHUNK_SIZE_WORDS = 90
# CHUNK_OVERLAP_WORDS = 25
# TOP_K = 12
# MAX_CONTEXT_CHARS = 8000

# Lý do:

# chunk nhỏ hơn → tìm đúng đoạn hơn
# overlap vừa đủ → không mất thông tin
# top_k cao hơn → LLM có nhiều bằng chứng hơn
# 3. Sửa prompt để chọn đáp án tốt hơn

# Trong app/llm_client.py, sửa build_prompt thành kiểu này:

# def build_prompt(question: str, contexts: List[Tuple[str, float]]) -> str:
#     context_parts = []
#     total = 0

#     for i, (chunk, score) in enumerate(contexts, start=1):
#         part = f"[Đoạn {i}]\n{chunk.strip()}\n"
#         if total + len(part) > MAX_CONTEXT_CHARS:
#             break
#         context_parts.append(part)
#         total += len(part)

#     context = "\n".join(context_parts)

#     return f"""Bạn là hệ thống trả lời câu hỏi trắc nghiệm dựa trên tài liệu.

# NHIỆM VỤ:
# Chọn đúng một đáp án A, B, C hoặc D cho câu hỏi.

# QUY TẮC:
# 1. Chỉ dùng thông tin trong TÀI LIỆU.
# 2. Ưu tiên đáp án có nội dung xuất hiện trực tiếp hoặc được diễn đạt tương đương trong TÀI LIỆU.
# 3. Nếu câu hỏi hỏi năm, số liệu, tên riêng, định nghĩa, viết tắt: đối chiếu thật kỹ với TÀI LIỆU.
# 4. Nếu không chắc, chọn đáp án phù hợp nhất với TÀI LIỆU, không bỏ trống.
# 5. Chỉ trả về đúng 1 ký tự: A hoặc B hoặc C hoặc D.
# 6. Không giải thích.

# TÀI LIỆU:
# {context}

# CÂU HỎI:
# {question}

# ĐÁP ÁN:"""
# 4. Sửa parse answer chắc hơn

# Trong app/llm_client.py, thay parse_answer bằng:

# def parse_answer(text: str) -> str:
#     if not text:
#         return "A"

#     s = text.strip().upper()

#     if s in ["A", "B", "C", "D"]:
#         return s

#     patterns = [
#         r"ĐÁP ÁN\s*[:\-]?\s*([ABCD])",
#         r"ANSWER\s*[:\-]?\s*([ABCD])",
#         r"CHỌN\s*[:\-]?\s*([ABCD])",
#         r"\b([ABCD])\s*[\.\)]",
#         r"\b([ABCD])\b",
#     ]

#     for p in patterns:
#         m = re.search(p, s)
#         if m:
#             return m.group(1)

#     return "A"
# 5. Lỡ JSON khác mẫu thì code có hoạt động không?

# Với code hiện tại:

# Nếu /upload không có text → dễ lỗi 422 hoặc không xử lý được
# Nếu /ask không có question → dễ lỗi 422

# Với bản flexible mình đưa ở trên:

# Nếu thầy đổi text thành document/content → vẫn chạy
# Nếu thầy đổi question thành query/prompt/text → vẫn chạy

# Nhưng nếu thầy đổi hoàn toàn kiểu dữ liệu, ví dụ:

# {
#   "documents": [
#     {"text": "..."}
#   ]
# }

# thì cần sửa thêm. Tuy nhiên khả năng này thấp, vì slide đã chốt schema /upload là doc_id + text, /ask là question.

# 6. Sửa quan trọng nhất mình khuyên làm ngay

# Làm 3 sửa này:

# 1. /upload và /ask flexible hơn
# 2. chunk_size = 90, overlap = 25, top_k = 12
# 3. prompt tốt hơn

# Sau đó test lại:

# python register.py http://127.0.0.1:8000
# python evaluate.py false
# python evaluate.py true

# Nếu vẫn 5.0/5 thì commit lên GitHub.

# 1. Khi thi không dùng 127.0.0.1

# Register phải là IP LAN máy bạn:

# python register.py http://192.168.xx.xx:8000

# Không dùng:

# python register.py http://127.0.0.1:8000
# 2. Server phải chạy 0.0.0.0
# uvicorn app.main:app --host 0.0.0.0 --port 8000

# Nếu chạy 127.0.0.1 thì Teacher không gọi được máy bạn.

# 3. Teacher URL phải là IP thầy

# Trong register.py, evaluate.py, app/config.py:

# TEACHER_BASE_URL = "http://IP_THAY:8000/api/v1"

# Không để mock:

# http://127.0.0.1:9000/api/v1
# 4. Khi bị ngắt internet vẫn chạy được không?

# Chạy được nếu bạn đã cài xong thư viện và tải xong model trước khi bị ngắt mạng.

# Cần có sẵn:

# .venv/
# models/vietnamese-sbert/

# Kiểm tra model:

# dir models\vietnamese-sbert

# Nếu có file model rồi thì embedding chạy local được.

# Lưu ý: sau khi ngắt internet, bạn không thể:

# pip install ...
# python download_model.py

# nữa.

# 5. Windows Firewall

# Lần đầu chạy uvicorn, Windows có thể hỏi cho phép truy cập mạng. Chọn:

# Allow access
# Private networks

# Nếu không, Teacher Server có thể không gọi được /upload và /ask.

# Test nhanh ngay trước khi thầy ngắt mạng

# Chạy:

# curl http://127.0.0.1:8000/health

# Nếu được:

# {"status":"ok",...}

# là server local OK.

# Sau register, nếu Teacher gọi được bạn thì terminal server sẽ hiện:

# POST /upload 200 OK
# POST /ask 200 OK

# Kết luận: code của bạn đủ điều kiện chạy offline, miễn là trước lúc mất mạng bạn đã pip install, download_model.py, và register đúng IP LAN.

# Dưới đây là checklist lỗi có thể gặp trong phòng thi và cách xử lý nhanh.

# 1. Không clone được GitHub

# Dấu hiệu:

# git clone bị timeout / không vào được GitHub

# Cách fix:

# git clone LINK_REPO

# thử lại trước khi thầy ngắt mạng. Nếu vẫn lỗi, dùng nút Download ZIP trên GitHub rồi giải nén.

# Nên chuẩn bị sẵn link repo trong Notepad.

# 2. Không tạo được venv

# Dấu hiệu:

# python is not recognized

# Fix:

# py -3.11 -m venv .venv

# hoặc:

# py -3.10 -m venv .venv

# Nếu vẫn lỗi, kiểm tra:

# where python
# py --list
# 3. Cài thư viện lỗi faiss-cpu

# Dấu hiệu:

# No matching distribution found for faiss-cpu==...

# Fix: bỏ version trong requirements.txt, để:

# faiss-cpu

# rồi:

# pip install -r requirements.txt

# Nếu vẫn lỗi:

# pip install faiss-cpu
# 4. Cài thư viện quá lâu

# Fix ưu tiên:

# pip install fastapi uvicorn[standard] sentence-transformers faiss-cpu numpy httpx openai

# Đủ để chạy bài.

# 5. Tải model lỗi

# Dấu hiệu:

# Could not download model

# Fix khi còn internet:

# python download_model.py

# Nếu vẫn lỗi, thử lại vài lần. Sau khi tải xong kiểm tra:

# dir models\vietnamese-sbert

# Phải thấy các file model.

# 6. Mất mạng rồi mới phát hiện thiếu model

# Dấu hiệu:

# Không tìm thấy model local

# Fix duy nhất: xin kết nối lại trong thời gian chuẩn bị hoặc dùng bản model đã có sẵn trong máy. Nếu không có model thì embedding không chạy được.

# 7. Uvicorn không chạy

# Dấu hiệu:

# No module named uvicorn

# Fix:

# .venv\Scripts\activate
# pip install uvicorn[standard]
# 8. Sai thư mục chạy server

# Dấu hiệu:

# ModuleNotFoundError: No module named 'app'

# Fix: phải đứng ở thư mục chứa folder app:

# cd D:\IR\cuoiky\rag_exam_full_code
# uvicorn app.main:app --host 0.0.0.0 --port 8000
# 9. Port 8000 bị chiếm

# Dấu hiệu:

# Address already in use

# Fix:

# netstat -ano | findstr :8000
# taskkill /PID <PID> /F

# hoặc đổi port:

# uvicorn app.main:app --host 0.0.0.0 --port 8001

# Nếu đổi port thì register cũng phải đổi:

# python register.py http://IP_MAY_BAN:8001
# 10. Register bị timeout

# Dấu hiệu:

# httpx.ConnectTimeout

# Nguyên nhân thường là TEACHER_BASE_URL sai.

# Fix: mở register.py, kiểm tra:

# TEACHER_BASE_URL = "http://IP_THAY:8000/api/v1"

# Không để:

# http://127.0.0.1:9000/api/v1
# 11. Register thành công nhưng Teacher không gọi được mình

# Dấu hiệu:

# Teacher báo không gửi được document

# Fix kiểm tra 3 thứ:

# Bạn có chạy server bằng:

# uvicorn app.main:app --host 0.0.0.0 --port 8000

# Không phải 127.0.0.1.

# Register phải dùng IP LAN:

# python register.py http://192.168.xx.xx:8000

# Không dùng:

# http://127.0.0.1:8000

# Nếu Windows hỏi firewall, chọn Allow access.

# 12. Không biết IP máy mình

# Chạy:

# ipconfig

# Tìm dòng:

# IPv4 Address

# Dùng IP cùng dải với Teacher, ví dụ Teacher là 192.168.50.218 thì IP bạn thường là:

# 192.168.50.xxx
# 13. Evaluate lần đầu bị báo upload timeout

# Thầy đã nói trường hợp này có thể xảy ra vì embedding lâu.

# Fix: nhìn terminal server của bạn. Nếu vẫn đang chạy embedding thì chờ. Sau khi upload xong, chạy lại:

# python evaluate.py true

# Không chạy lại false nếu vector DB đã tạo xong.

# 14. Evaluate báo “Chưa register”

# Fix:

# python register.py http://IP_MAY_BAN:8000
# python evaluate.py false

# Nếu đã có vector rồi:

# python evaluate.py true
# 15. Evaluate quá 5 lần

# Thầy nói giới hạn 5 lần. Fix: đừng bấm thử quá nhiều. Nên làm:

# Lần 1: false để nhận document
# Lần 2: true sau khi sửa prompt
# Lần 3: true sau khi sửa config

# Giữ lại 2 lần dự phòng.

# 16. /upload trả lỗi 422

# Nguyên nhân: JSON Teacher gửi khác schema hoặc thiếu text.

# Fix nhanh: đổi /upload sang nhận Request flexible như mình đã gửi. Nếu chưa sửa, sửa ngay trong app/main.py.

# 17. /ask trả lỗi 422

# Nguyên nhân: JSON không có question.

# Fix nhanh: đổi /ask sang nhận Request flexible. Hoặc kiểm tra Teacher gửi đúng schema không.

# 18. /ask trả quá lâu

# Nguyên nhân:

# top_k quá cao
# context quá dài
# Proxy LLM chậm

# Fix trong app/config.py:

# TOP_K = 6
# MAX_CONTEXT_CHARS = 4000

# Nếu vẫn chậm, trong app/main.py tạm đổi dùng heuristic:

# USE_LLM = False

# Điểm có thể thấp hơn nhưng tránh timeout.

# 19. Proxy LLM không gọi được

# Dấu hiệu:

# Proxy LLM lỗi, dùng heuristic fallback

# Fix kiểm tra app/config.py:

# PROXY_BASE_URL = "http://IP_THAY:8000/api/v1/proxy"
# STUDENT_ID = "B22DCVT310"

# Nếu vẫn lỗi nhưng /ask vẫn trả A/B/C/D nhờ fallback thì server không chết.

# 20. LLM trả “Đáp án là B” thay vì “B”

# Code đã có parse_answer, nên vẫn ép về:

# B

# Nếu chưa chắc, kiểm tra response /ask phải là:

# {"answer":"B","sources":[...]}
# 21. answer không phải A/B/C/D

# Fix trong parse_answer hoặc cuối /ask thêm:

# if answer not in ["A", "B", "C", "D"]:
#     answer = "A"
# 22. Vector DB không lưu

# Dấu hiệu sau upload không có:

# vector_store/index.faiss
# vector_store/chunks.pkl

# Fix kiểm tra quyền ghi thư mục. Chạy lại:

# python evaluate.py false
# 23. Tắt server bật lại mất vector

# Fix kiểm tra:

# curl http://127.0.0.1:8000/health

# Nếu:

# "vector_loaded": false

# mà bạn đã upload rồi, kiểm tra có thư mục:

# vector_store/

# Nếu không có thì phải evaluate lại:

# python evaluate.py false
# 24. Muốn sửa prompt để tăng điểm

# Sửa file:

# app/llm_client.py

# Chủ yếu sửa hàm:

# build_prompt()

# Sau khi sửa, restart server:

# Ctrl + C
# uvicorn app.main:app --host 0.0.0.0 --port 8000

# Sau đó chạy:

# python evaluate.py true
# 25. Muốn sửa chunk/top_k để tăng điểm

# Sửa:

# app/config.py

# Các biến:

# CHUNK_SIZE_WORDS
# CHUNK_OVERLAP_WORDS
# TOP_K
# MAX_CONTEXT_CHARS

# Nếu sửa chunk size thì phải tạo lại vector DB:

# python evaluate.py false

# Nếu chỉ sửa prompt/top_k thì dùng:

# python evaluate.py true
# 26. Điểm thấp do retrieve sai

# Fix nhanh:

# Trong /ask, in log context:

# print(req.question)
# for chunk, score in contexts[:5]:
#     print(score, chunk[:300])

# Nếu context sai, sửa:

# TOP_K = 12
# CHUNK_SIZE_WORDS = 80
# CHUNK_OVERLAP_WORDS = 20

# rồi evaluate lại false.

# 27. Không đủ thời gian upload vì document dài

# Fix giảm số chunk:

# CHUNK_SIZE_WORDS = 150
# CHUNK_OVERLAP_WORDS = 30

# rồi evaluate lại false.

# Chunk lớn hơn sẽ embed ít hơn, nhanh hơn nhưng retrieve có thể kém hơn.

# 28. Máy lag/CPU yếu

# Fix:

# CHUNK_SIZE_WORDS = 160
# CHUNK_OVERLAP_WORDS = 30
# TOP_K = 6
# MAX_CONTEXT_CHARS = 3500

# Ưu tiên chạy ổn hơn điểm cao.

# 29. Server crash giữa lúc evaluate

# Fix:

# uvicorn app.main:app --host 0.0.0.0 --port 8000
# python register.py http://IP_MAY_BAN:8000
# python evaluate.py true

# Nếu vector mất thì:

# python evaluate.py false
# 30. Nhầm mock Teacher với Teacher thật

# Trước khi thi kiểm tra tất cả file:

# TEACHER_BASE_URL

# Thi thật phải là:

# http://IP_THAY:8000/api/v1

# Mock ở nhà mới là:

# http://127.0.0.1:9000/api/v1
# 31. Lệnh chuẩn cuối cùng khi thi

# Terminal 1:

# cd THU_MUC_PROJECT
# .venv\Scripts\activate
# uvicorn app.main:app --host 0.0.0.0 --port 8000

# Terminal 2:

# cd THU_MUC_PROJECT
# .venv\Scripts\activate
# ipconfig
# python register.py http://IP_MAY_BAN:8000
# python evaluate.py false
# python evaluate.py true

# Quy tắc nhớ nhanh:

# false = lần đầu nhận document
# true = lần sau dùng vector DB cũ