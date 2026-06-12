import sys
import httpx

STUDENT_ID = "B22DCVT310"
# TEACHER_BASE_URL = "http://192.168.50.218:8000/api/v1"
TEACHER_BASE_URL = "http://127.0.0.1:9000/api/v1"

document_received = False
if len(sys.argv) >= 2:
    document_received = sys.argv[1].lower() in ["true", "1", "yes"]

headers = {
    "X-Student-ID": STUDENT_ID,
    "Content-Type": "application/json",
}

payload = {
    "document_received": document_received,
}

url = f"{TEACHER_BASE_URL}/competition/evaluate"

# Evaluate có thể lâu vì thầy gửi document + 100 câu hỏi
res = httpx.post(url, headers=headers, json=payload, timeout=1800)
print(res.status_code)
print(res.text)
