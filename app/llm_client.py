import re
from typing import List, Tuple

from openai import OpenAI

from app.config import STUDENT_ID, PROXY_BASE_URL, LLM_TIMEOUT, MAX_CONTEXT_CHARS


def extract_options(question: str) -> dict:
    """
    Tách option A/B/C/D nếu câu hỏi có dạng:
    ... A. ... B. ... C. ... D. ...
    """
    pattern = r"(?i)([A-D])\s*[\.\)]\s*"
    matches = list(re.finditer(pattern, question))
    options = {}

    for i, m in enumerate(matches):
        label = m.group(1).upper()
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(question)
        value = question[start:end].strip()
        if label in ["A", "B", "C", "D"]:
            options[label] = value

    return options


def parse_answer(text: str) -> str:
    """
    Ép output về đúng 1 ký tự A/B/C/D.
    """
    if not text:
        return "A"

    s = text.strip().upper()

    # Ưu tiên nếu model trả đúng 1 chữ
    if s in ["A", "B", "C", "D"]:
        return s

    # Bắt các dạng: Đáp án: B, Answer is C, chọn D
    m = re.search(r"\b([ABCD])\b", s)
    if m:
        return m.group(1)

    # Fallback cuối
    return "A"


def build_prompt(question: str, contexts: List[Tuple[str, float]]) -> str:
    context_parts = []
    total = 0

    for i, (chunk, score) in enumerate(contexts, start=1):
        part = f"[Đoạn {i}]\n{chunk.strip()}\n"
        if total + len(part) > MAX_CONTEXT_CHARS:
            break
        context_parts.append(part)
        total += len(part)

    context = "\n".join(context_parts)

    return f"""Bạn là hệ thống làm bài trắc nghiệm dựa trên tài liệu được cung cấp.

QUY TẮC BẮT BUỘC:
- Chỉ sử dụng thông tin trong phần TÀI LIỆU.
- Câu hỏi có 4 lựa chọn A/B/C/D.
- Chỉ trả về đúng 1 ký tự: A hoặc B hoặc C hoặc D.
- Không giải thích, không thêm dấu chấm, không thêm chữ khác.

TÀI LIỆU:
{context}

CÂU HỎI:
{question}

ĐÁP ÁN:"""


def call_proxy_llm(prompt: str) -> str:
    """
    Gọi Proxy LLM của thầy theo chuẩn OpenAI client.
    Khi test local không có Teacher Server, hàm này có thể lỗi,
    main.py sẽ fallback bằng heuristic.
    """
    client = OpenAI(
        base_url=PROXY_BASE_URL,
        api_key=STUDENT_ID,
        timeout=LLM_TIMEOUT,
    )

    res = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "Bạn chỉ trả lời một ký tự A/B/C/D.",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0,
        max_tokens=3,
    )

    return res.choices[0].message.content or ""


def heuristic_answer(question: str, contexts: List[Tuple[str, float]]) -> str:
    """
    Fallback khi Proxy LLM lỗi.
    Chọn option có nhiều từ trùng với context nhất.
    Không thông minh bằng LLM nhưng giúp server không crash.
    """
    options = extract_options(question)
    if not options:
        return "A"

    ctx = " ".join([c for c, _ in contexts]).lower()

    best_label = "A"
    best_score = -1

    for label, opt in options.items():
        words = re.findall(r"\w+", opt.lower())
        words = [w for w in words if len(w) >= 2]
        score = sum(1 for w in words if w in ctx)

        if score > best_score:
            best_score = score
            best_label = label

    return best_label
