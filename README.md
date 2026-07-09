# CogniBooks - Knowledge Search Platform

> ⚠️ **Work in Progress:**
> Dự án hiện tại đang trong quá trình tích cực phát triển và hoàn thiện các tính năng nâng cao. Một số thành phần hệ thống hoặc tài liệu hướng dẫn có thể thay đổi trong các phiên bản cập nhật tiếp theo.

CogniBooks là hệ thống Backend tích hợp kiến trúc RAG, hỗ trợ tra cứu, trích xuất và tổng hợp kiến thức từ các nguồn tài liệu và sách học thuật. Hệ thống giải quyết các bài toán về tối ưu hóa Full-text Search, tự động hóa ETL Pipeline, tích hợp LLM và đồng bộ Dual-database.

---

## Kiến trúc Hệ thống

Hệ thống được thiết kế chia làm hai phân hệ độc lập:

### 1. Offline Pipeline (ETL & Data Indexing)
* **Extract:** Tự động tải các đầu sách học thuật từ Gutenberg Project API (Gutendex).
* **Transform:** Xử lý văn bản thô bằng Regex để loại bỏ metadata thừa (Headers/Footers).
* **Chunking:** Chia nhỏ văn bản sử dụng `RecursiveCharacterTextSplitter` với chunk size 800 và overlap 100 để duy trì ngữ cảnh.
* **Load:** Sử dụng Elasticsearch Bulk API để lập chỉ mục hàng chục ngàn chunks vào Elasticsearch.

### 2. Online Pipeline (Search & RAG Service)
* **Search:** FastAPI tiếp nhận yêu cầu từ Client và thực hiện Fuzzy Search / Match Phrase trên Elasticsearch, trả về các chunks liên quan nhất với latency thấp (< 100ms).
* **RAG:** Hệ thống kết hợp câu hỏi của người dùng và các ngữ cảnh tìm được thành một Prompt gửi tới Gemini 2.5 Flash.
* **Streaming Response:** Kết quả được truyền trực tuyến về Client thời gian thực dưới dạng Server-Sent Events (SSE).
* **Session Management:** Thông tin phiên thảo luận và lịch sử trò chuyện được lưu trữ bất đồng bộ vào PostgreSQL.

---

## Công nghệ Sử dụng

* **Backend API:** FastAPI, Uvicorn, Pydantic, Python-dotenv
* **Database & Search Engine:** Elasticsearch, PostgreSQL
* **Database Interaction:** SQLAlchemy (Async Engine), asyncpg (Async Driver)
* **ETL:** LangChain Text Splitters, Requests
* **LLM:** Google GenAI SDK (Gemini 2.5 Flash)
* **Infrastructure & Containerization:** Docker, Docker Compose

---

## Cấu trúc Thư mục Dự án

```text
├── app/                      # Mã nguồn ứng dụng Backend API
│   ├── database.py           # Cấu hình kết nối bất đồng bộ PostgreSQL và Elasticsearch
│   ├── main.py               # Các Endpoint API (Search, Ask LLM, Streaming SSE)
│   └── models.py             # Định nghĩa Schema ORM SQLAlchemy cho PostgreSQL
├── etl/                      # Luồng nạp dữ liệu offline
│   ├── download_books.py     # Tải sách tự động từ Gutenberg
│   ├── clean_books.py        # Làm sạch và loại bỏ siêu dữ liệu thừa
│   └── seeder.py             # Chia nhỏ văn bản và nạp vào Elasticsearch (Bulk Index)
├── data/                     # Thư mục chứa dữ liệu thô, dữ liệu sạch và JSON trung gian
├── docker-compose.yml        # Cấu hình Containerization cho hệ thống
├── Dockerfile.backend        # Hướng dẫn đóng gói Backend
└── requirements.txt          # Các thư viện phụ thuộc của dự án
```

---

## Các Tính năng Chính

* **Full-text Search siêu tốc:** Thực hiện truy vấn ngữ cảnh trên Elasticsearch với cấu hình tối ưu, latency phản hồi dưới 100ms.
* **RAG Service:** Sử dụng ngữ cảnh chính xác từ Elasticsearch làm Grounding Truth để LLM trả lời, hạn chế tối đa Hallucination.
* **Streaming Response:** Hỗ trợ phản hồi thời gian thực qua Server-Sent Events (SSE), tối ưu hóa trải nghiệm người dùng.
* **Dual-write Architecture:** Tách biệt cơ sở dữ liệu tìm kiếm (Elasticsearch) và cơ sở dữ liệu quan hệ (PostgreSQL) để tối ưu hóa hiệu năng đọc/ghi.
* **Containerization:** Triển khai toàn bộ hạ tầng (Elasticsearch, PostgreSQL, Backend API) chỉ với một câu lệnh thông qua Docker Compose.

---

## Hướng dẫn Cài đặt và Chạy dự án

### Yêu cầu hệ thống
* Docker và Docker Compose cài đặt sẵn trên máy.

### Các bước thực hiện

1. **Clone repository và truy cập thư mục dự án:**
   ```bash
   git clone https://github.com/zhenlinmissuu/CogniBooks---Knowledge-Search-Platform.git
   cd CogniBooks---Knowledge-Search-Platform
   ```

2. **Cấu hình môi trường:**
   Tạo file `.env` từ file mẫu `.env.example` và điền khóa API của Gemini:
   ```bash
   cp .env.example .env
   ```
   Chỉnh sửa khóa `GEMINI_API_KEY=your_gemini_api_key` trong file `.env`.

3. **Khởi chạy hệ thống bằng Docker Compose:**
   ```bash
   docker-compose up --build
   ```
   Lệnh này sẽ tự động tải các image cần thiết, cấu hình mạng nội bộ và khởi chạy các dịch vụ:
   * Elasticsearch chạy tại cổng `9200`
   * PostgreSQL chạy tại cổng `5432`
   * FastAPI Backend chạy tại cổng `8000`

4. **Sử dụng API:**
   Truy cập tài liệu API tự động tại địa chỉ: `http://localhost:8000/docs`