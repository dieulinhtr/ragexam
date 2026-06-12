import sys
import httpx

STUDENT_ID = "B22DCVT310"  # Thay bằng mã số sinh viên của bạn
# TEACHER_BASE_URL = "http://192.168.50.218:8000/api/v1"
TEACHER_BASE_URL = "http://127.0.0.1:9000/api/v1"
if len(sys.argv) < 2:
    print("Usage: python register.py http://<IP_MAY_EM>:8000")
    sys.exit(1)

server_url = sys.argv[1]

headers = {
    "X-Student-ID": STUDENT_ID,
    "Content-Type": "application/json",
}

payload = {
    "server_url": server_url,
}

url = f"{TEACHER_BASE_URL}/competition/register"

res = httpx.post(url, headers=headers, json=payload, timeout=20)
print(res.status_code)
print(res.text)
