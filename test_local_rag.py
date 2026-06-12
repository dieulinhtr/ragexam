import httpx

BASE = "http://127.0.0.1:8000"

doc = """
PTIT là Học viện Công nghệ Bưu chính Viễn thông. PTIT được thành lập năm 1997.
RAG là viết tắt của Retrieval-Augmented Generation, nghĩa là sinh câu trả lời có tăng cường truy xuất.
Trong hệ thống RAG, tài liệu được chia thành các chunk, sau đó được embedding và lưu vào vector database.
FAISS là thư viện thường dùng để tìm kiếm vector tương đồng nhanh.
FastAPI là framework Python dùng để xây dựng API nhanh và tiện lợi.
Embedding model trong bài thi là keepitreal/vietnamese-sbert và cần chạy local.
"""

questions = [
    # PTIT
    "PTIT được thành lập năm nào? A.1990 B.1997 C.2001 D.2020",
    "Năm thành lập của PTIT là? A.1990 B.1997 C.2001 D.2020",
    "Học viện Công nghệ Bưu chính Viễn thông được thành lập năm nào? A.1990 B.1997 C.2001 D.2020",
    "PTIT ra đời năm nào? A.1990 B.1997 C.2001 D.2020",
    "PTIT được thành lập vào năm nào? A.1990 B.1997 C.2001 D.2020",
    "Năm thành lập PTIT là? A.1990 B.1997 C.2001 D.2020",
    "PTIT thành lập năm nào? A.1990 B.1997 C.2001 D.2020",
    "Học viện PTIT được thành lập khi nào? A.1990 B.1997 C.2001 D.2020",
    "PTIT được thành lập năm bao nhiêu? A.1990 B.1997 C.2001 D.2020",
    "PTIT có từ năm nào? A.1990 B.1997 C.2001 D.2020",

    # RAG
    "RAG là viết tắt của gì? A.Random Answer Generation B.Retrieval-Augmented Generation C.Ranking And Graph D.Read After Generate",
    "Tên đầy đủ của RAG là gì? A.Random Answer Generation B.Retrieval-Augmented Generation C.Ranking And Graph D.Read After Generate",
    "RAG mở rộng thành cụm từ nào? A.Random Answer Generation B.Retrieval-Augmented Generation C.Ranking And Graph D.Read After Generate",
    "RAG nghĩa là gì? A.Random Answer Generation B.Retrieval-Augmented Generation C.Ranking And Graph D.Read After Generate",
    "Thuật ngữ RAG là viết tắt của? A.Random Answer Generation B.Retrieval-Augmented Generation C.Ranking And Graph D.Read After Generate",
    "RAG được viết đầy đủ là gì? A.Random Answer Generation B.Retrieval-Augmented Generation C.Ranking And Graph D.Read After Generate",
    "Cụm từ đầy đủ của RAG? A.Random Answer Generation B.Retrieval-Augmented Generation C.Ranking And Graph D.Read After Generate",
    "Viết đầy đủ RAG? A.Random Answer Generation B.Retrieval-Augmented Generation C.Ranking And Graph D.Read After Generate",
    "RAG tương ứng với cụm từ nào? A.Random Answer Generation B.Retrieval-Augmented Generation C.Ranking And Graph D.Read After Generate",
    "RAG là từ viết tắt của cụm nào? A.Random Answer Generation B.Retrieval-Augmented Generation C.Ranking And Graph D.Read After Generate",

    # FAISS
    "FAISS thường dùng để làm gì? A.Dịch máy B.Tìm kiếm vector tương đồng C.Tạo giao diện D.Nén ảnh",
    "Mục đích chính của FAISS là gì? A.Dịch máy B.Tìm kiếm vector tương đồng C.Tạo giao diện D.Nén ảnh",
    "FAISS hỗ trợ tác vụ nào? A.Dịch máy B.Tìm kiếm vector tương đồng C.Tạo giao diện D.Nén ảnh",
    "FAISS dùng để làm gì trong RAG? A.Dịch máy B.Tìm kiếm vector tương đồng C.Tạo giao diện D.Nén ảnh",
    "FAISS được sử dụng cho việc gì? A.Dịch máy B.Tìm kiếm vector tương đồng C.Tạo giao diện D.Nén ảnh",
    "Chức năng của FAISS là gì? A.Dịch máy B.Tìm kiếm vector tương đồng C.Tạo giao diện D.Nén ảnh",
    "FAISS hỗ trợ tìm kiếm gì? A.Dịch máy B.Tìm kiếm vector tương đồng C.Tạo giao diện D.Nén ảnh",
    "FAISS thường được dùng cho? A.Dịch máy B.Tìm kiếm vector tương đồng C.Tạo giao diện D.Nén ảnh",
    "FAISS là thư viện để? A.Dịch máy B.Tìm kiếm vector tương đồng C.Tạo giao diện D.Nén ảnh",
    "FAISS phục vụ mục đích nào? A.Dịch máy B.Tìm kiếm vector tương đồng C.Tạo giao diện D.Nén ảnh",

    # FastAPI
    "FastAPI là gì? A.Framework Python xây dựng API B.Vector DB C.OCR Engine D.Trình duyệt",
    "FastAPI dùng để làm gì? A.Framework Python xây dựng API B.Vector DB C.OCR Engine D.Trình duyệt",
    "FastAPI thuộc loại nào? A.Framework Python xây dựng API B.Vector DB C.OCR Engine D.Trình duyệt",
    "FastAPI là framework cho mục đích gì? A.Framework Python xây dựng API B.Vector DB C.OCR Engine D.Trình duyệt",
    "FastAPI được dùng để? A.Framework Python xây dựng API B.Vector DB C.OCR Engine D.Trình duyệt",
    "Vai trò của FastAPI là gì? A.Framework Python xây dựng API B.Vector DB C.OCR Engine D.Trình duyệt",
    "FastAPI hỗ trợ xây dựng gì? A.Framework Python xây dựng API B.Vector DB C.OCR Engine D.Trình duyệt",
    "FastAPI thường dùng cho? A.Framework Python xây dựng API B.Vector DB C.OCR Engine D.Trình duyệt",
    "FastAPI thuộc hệ sinh thái nào? A.Framework Python xây dựng API B.Vector DB C.OCR Engine D.Trình duyệt",
    "FastAPI phục vụ tác vụ nào? A.Framework Python xây dựng API B.Vector DB C.OCR Engine D.Trình duyệt",

    # Embedding model
    "Embedding model trong bài thi là gì? A.bert-base B.keepitreal/vietnamese-sbert C.gpt-4 D.all-MiniLM",
    "Model embedding được yêu cầu là gì? A.bert-base B.keepitreal/vietnamese-sbert C.gpt-4 D.all-MiniLM",
    "Tên embedding model cần sử dụng? A.bert-base B.keepitreal/vietnamese-sbert C.gpt-4 D.all-MiniLM",
    "Embedding model của đề thi? A.bert-base B.keepitreal/vietnamese-sbert C.gpt-4 D.all-MiniLM",
    "Model nào được dùng để embedding? A.bert-base B.keepitreal/vietnamese-sbert C.gpt-4 D.all-MiniLM",
    "Tên đầy đủ model embedding? A.bert-base B.keepitreal/vietnamese-sbert C.gpt-4 D.all-MiniLM",
    "Model vector hóa văn bản là gì? A.bert-base B.keepitreal/vietnamese-sbert C.gpt-4 D.all-MiniLM",
    "Embedding model cần download là gì? A.bert-base B.keepitreal/vietnamese-sbert C.gpt-4 D.all-MiniLM",
    "Mô hình embedding yêu cầu? A.bert-base B.keepitreal/vietnamese-sbert C.gpt-4 D.all-MiniLM",
    "Embedding model phải dùng là? A.bert-base B.keepitreal/vietnamese-sbert C.gpt-4 D.all-MiniLM",

    # Local
    "Embedding model cần chạy ở đâu? A.Cloud B.Local C.OpenAI D.Google",
    "Model embedding phải chạy ở đâu? A.Cloud B.Local C.OpenAI D.Google",
    "Embedding được thực thi ở đâu? A.Cloud B.Local C.OpenAI D.Google",
    "Model cần chạy local hay cloud? A.Cloud B.Local C.OpenAI D.Google",
    "Vị trí chạy embedding model? A.Cloud B.Local C.OpenAI D.Google",
    "Embedding model chạy trên? A.Cloud B.Local C.OpenAI D.Google",
    "Yêu cầu chạy model ở đâu? A.Cloud B.Local C.OpenAI D.Google",
    "Model embedding hoạt động ở đâu? A.Cloud B.Local C.OpenAI D.Google",
    "Nơi chạy embedding model? A.Cloud B.Local C.OpenAI D.Google",
    "Embedding model cần được chạy tại? A.Cloud B.Local C.OpenAI D.Google",

    # Chunk
    "Tài liệu trong RAG được chia thành gì? A.Token B.Chunk C.Label D.Class",
    "RAG chia tài liệu thành đơn vị nào? A.Token B.Chunk C.Label D.Class",
    "Đơn vị nhỏ của tài liệu trong RAG là gì? A.Token B.Chunk C.Label D.Class",
    "Sau khi nạp tài liệu, văn bản được chia thành? A.Token B.Chunk C.Label D.Class",
    "Chunk là gì trong RAG? A.Token B.Chunk C.Label D.Class",
    "RAG sử dụng đơn vị nào để retrieval? A.Token B.Chunk C.Label D.Class",
    "Tài liệu được cắt thành gì? A.Token B.Chunk C.Label D.Class",
    "Khối văn bản trong RAG gọi là gì? A.Token B.Chunk C.Label D.Class",
    "Document được chia thành? A.Token B.Chunk C.Label D.Class",
    "RAG lưu trữ theo đơn vị gì? A.Token B.Chunk C.Label D.Class",

    # Vector DB
    "Embedding được lưu vào đâu? A.Vector Database B.Excel C.Word D.HTML",
    "Vector được lưu ở đâu? A.Vector Database B.Excel C.Word D.HTML",
    "Sau khi embedding sẽ lưu vào? A.Vector Database B.Excel C.Word D.HTML",
    "Kho lưu trữ vector là gì? A.Vector Database B.Excel C.Word D.HTML",
    "Embedding được đưa vào đâu? A.Vector Database B.Excel C.Word D.HTML",
    "Vector hóa xong lưu ở đâu? A.Vector Database B.Excel C.Word D.HTML",
    "Nơi chứa embedding là? A.Vector Database B.Excel C.Word D.HTML",
    "Database dùng lưu vector? A.Vector Database B.Excel C.Word D.HTML",
    "Sau embedding dữ liệu được lưu ở? A.Vector Database B.Excel C.Word D.HTML",
    "Vector được index ở đâu? A.Vector Database B.Excel C.Word D.HTML",

    # Tổng hợp
    "FAISS thường kết hợp với gì? A.Vector Database B.Word C.Excel D.HTML",
    "RAG gồm retrieval và gì? A.Generation B.HTML C.CSS D.Java",
    "FastAPI thuộc ngôn ngữ nào? A.Python B.Java C.C++ D.Go",
    "PTIT là tên viết tắt của gì? A.Học viện Công nghệ Bưu chính Viễn thông B.Bách Khoa C.FPT D.HUS",
    "Mục tiêu của retrieval là gì? A.Tìm chunk liên quan B.Vẽ ảnh C.Dịch máy D.Huấn luyện CNN",
    "Chunk được chuyển thành gì trước khi tìm kiếm? A.Embedding B.Image C.Video D.Audio",
    "FAISS xử lý loại dữ liệu nào? A.Vector B.Image C.Video D.Audio",
    "Endpoint hỏi đáp là gì? A./ask B./upload C./health D./login",
    "Endpoint upload là gì? A./upload B./ask C./health D./login",
    "Endpoint health là gì? A./health B./ask C./upload D./login"
]

print("Health before upload:")
print(httpx.get(f"{BASE}/health").json())

print("\\nUpload:")
print(httpx.post(f"{BASE}/upload", json={"doc_id": "test", "text": doc}, timeout=120).json())

print("\\nHealth after upload:")
print(httpx.get(f"{BASE}/health").json())

for q in questions:
    res = httpx.post(f"{BASE}/ask", json={"question": q}, timeout=60)
    print("\\nQuestion:", q)
    print("Response:", res.json())
