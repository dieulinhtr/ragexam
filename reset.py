import httpx

STUDENT_ID = "B22DCVT310"  # Thay bằng mã số sinh viên của bạn
TEACHER_BASE_URL = "http://192.168.50.218:8000/api/v1"

headers = {
    "X-Student-ID": STUDENT_ID,
}

url = f"{TEACHER_BASE_URL}/competition/reset"

res = httpx.post(url, headers=headers, timeout=20)
print(res.status_code)
print(res.text)
