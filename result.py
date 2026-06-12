import httpx

STUDENT_ID = "B22XXXXX"
TEACHER_BASE_URL = "http://192.168.50.218:8000/api/v1"

headers = {
    "X-Student-ID": STUDENT_ID,
}

url = f"{TEACHER_BASE_URL}/competition/result"

res = httpx.get(url, headers=headers, timeout=20)
print(res.status_code)
print(res.text)
