# Sprint 1: Data & Entity Extraction

## Mục tiêu
Chuẩn bị bộ dữ liệu Tech Company Corpus và xây dựng module trích xuất thực thể + quan hệ bằng LLM.

---

## Checklist

### 1.1 Chuẩn bị dữ liệu (`data/tech_corpus.txt`)
- [ ] Viết ~20 đoạn văn tiếng Anh về các công ty: OpenAI, Google, Microsoft, Apple, Meta, Amazon, Tesla, NVIDIA, Anthropic, DeepMind
- [ ] Mỗi đoạn có ít nhất 3 quan hệ có thể trích xuất
- [ ] Đảm bảo có các quan hệ multi-hop (VD: A → B → C) để test querying
- [ ] Lưu file `data/tech_corpus.txt`

### 1.2 Module trích xuất (`src/extraction.py`)
- [ ] Hàm `extract_triples(text: str) -> list[dict]`
  - [ ] Gọi OpenAI `gpt-5.4-mini` với system prompt hướng dẫn trích xuất JSON
  - [ ] Output format: `[{"subject": "...", "relation": "...", "object": "..."}]`
  - [ ] Validate và parse JSON response
  - [ ] Xử lý lỗi: JSONDecodeError, API timeout
- [ ] Hàm `load_corpus(filepath: str) -> list[str]`
  - [ ] Đọc file, tách thành từng đoạn (split by `\n\n`)
  - [ ] Bỏ qua đoạn trống
- [ ] Hàm `extract_all(filepath: str) -> list[dict]`
  - [ ] Gọi `load_corpus` → loop qua từng đoạn → gọi `extract_triples`
  - [ ] Gộp tất cả triples, in thống kê tổng số triples
- [ ] Lưu kết quả triples ra `data/triples.json`

### 1.3 Cấu hình môi trường
- [ ] Tạo `requirements.txt` với: `openai`, `neo4j`, `chromadb`, `python-dotenv`, `pytest`, `pytest-mock`
- [ ] Tạo `.env.example` với các biến: `OPENAI_API_KEY`, `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`
- [ ] Kiểm tra `pip install -r requirements.txt` không lỗi

### 1.4 Unit tests (`tests/test_extraction.py`)
- [ ] Test `extract_triples` với mock OpenAI response trả về JSON hợp lệ
- [ ] Test `extract_triples` khi LLM trả về JSON lỗi (invalid JSON)
- [ ] Test `load_corpus` đọc file đúng, tách đúng số đoạn
- [ ] Test `extract_all` gộp triples từ nhiều đoạn đúng số lượng
- [ ] Tất cả tests PASS: `pytest tests/test_extraction.py -v`

---

## Định nghĩa System Prompt cho LLM

```
You are a knowledge graph extraction assistant.
Extract all entities and relationships from the given text.
Return ONLY a JSON array of triples with this exact format:
[{"subject": "EntityA", "relation": "RELATION_TYPE", "object": "EntityB"}]

Allowed relation types:
FOUNDED_BY, CEO_OF, ACQUIRED, DEVELOPED, PARTNERED_WITH,
INVESTED_IN, LOCATED_IN, FOUNDED_IN, EMPLOYED_BY, COMPETED_WITH

Rules:
- Entity names: use proper nouns, no lowercase
- Relations: use UPPERCASE_WITH_UNDERSCORE only
- Return ONLY the JSON array, no explanation
```

---

## Ví dụ Input/Output

**Input:**
> "OpenAI was founded by Sam Altman and Elon Musk in 2015. Sam Altman serves as CEO. OpenAI developed ChatGPT."

**Output:**
```json
[
  {"subject": "OpenAI", "relation": "FOUNDED_BY", "object": "Sam Altman"},
  {"subject": "OpenAI", "relation": "FOUNDED_BY", "object": "Elon Musk"},
  {"subject": "OpenAI", "relation": "FOUNDED_IN", "object": "2015"},
  {"subject": "Sam Altman", "relation": "CEO_OF", "object": "OpenAI"},
  {"subject": "OpenAI", "relation": "DEVELOPED", "object": "ChatGPT"}
]
```

---

## Files sẽ tạo trong Sprint này

```
data/tech_corpus.txt
data/triples.json          (generated)
src/extraction.py
src/__init__.py
tests/test_extraction.py
tests/__init__.py
requirements.txt
.env.example
```

---

## Tiêu chí hoàn thành Sprint 1

- [ ] Corpus có ít nhất 20 đoạn văn
- [ ] Extraction module trích xuất được ít nhất 60 triples từ corpus
- [ ] Tất cả unit tests PASS
- [ ] Không có lỗi import, không có placeholder TODO trong code
