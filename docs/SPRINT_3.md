# Sprint 3: Multi-hop Querying (GraphRAG)

## Mục tiêu
Xây dựng pipeline truy vấn đồ thị: nhận câu hỏi → trích xuất entity → BFS 2-hop trong Neo4j → textualize → LLM trả lời.

---

## Checklist

### 3.1 Module truy vấn (`src/querying.py`)
- [ ] Class `GraphQuerier` với `__init__(neo4j_uri, neo4j_user, neo4j_password, openai_client)`

#### 3.1.1 Trích xuất entity từ câu hỏi
- [ ] Method `extract_entity_from_question(question: str) -> str`
  - [ ] Dùng **keyword matching thuần tuý** (không gọi LLM), ưu tiên theo 2 nhóm:
    - `PRIORITY_ENTITIES`: công ty và người (OpenAI, Google, Sam Altman, ...) — match trước
    - `PRODUCT_ENTITIES`: sản phẩm (ChatGPT, GPT-4, Claude, ...) — match sau
  - [ ] Sort theo độ dài giảm dần trong từng nhóm để tránh match ngắn sai
  - [ ] Trả về `""` nếu không match được entity nào
  - [ ] Ví dụ: "Who founded OpenAI?" → `"OpenAI"`
  - [ ] Ví dụ: "What did Microsoft invest in?" → `"Microsoft"` (không phải sản phẩm)

#### 3.1.2 Multi-hop graph traversal
- [ ] Method `multihop_query(entity: str, hops: int = 3) -> list[dict]`
  - [ ] Dùng **f-string** để nhúng số hop vào Cypher (vì Neo4j không cho dùng `$param` cho số hop):
    ```cypher
    MATCH path = (start:Entity {name: $entity})-[*1..2]-(neighbor)
    RETURN start.name AS source,
           [r IN relationships(path) | r.type] AS relations,
           neighbor.name AS target
    LIMIT 100
    ```
  - [ ] Return list các paths: `[{"source": ..., "relations": [...], "target": ...}]`
  - [ ] Nếu `entity` rỗng → return `[]` ngay, không query Neo4j

#### 3.1.3 Textualization
- [ ] Method `textualize(paths: list[dict]) -> str`
  - [ ] Format mỗi path thành: `"EntityA [REL1 -> REL2] EntityB."`
  - [ ] Ví dụ: `{source: "OpenAI", relations: ["FOUNDED_BY"], target: "Sam Altman"}`
    → `"OpenAI [FOUNDED_BY] Sam Altman."`
  - [ ] Dùng `set` để loại bỏ path trùng lặp (dedup bằng tuple key)
  - [ ] Giới hạn độ dài context: tối đa 2000 ký tự (cắt bằng `[:2000]`)

#### 3.1.4 LLM Answer
- [ ] Method `answer_question(question: str) -> dict`
  - [ ] Gọi `extract_entity_from_question` → lấy entity
  - [ ] Gọi `multihop_query` → lấy paths
  - [ ] Gọi `textualize` → tạo context
  - [ ] Nếu context rỗng: trả về "No relevant information found in graph"
  - [ ] Gọi LLM với context + question → lấy answer
  - [ ] Return:
    ```python
    {
        "question": str,
        "entity": str,
        "context": str,
        "answer": str,
        "paths_found": int,
        "tokens_used": int
    }
    ```

### 3.2 Prompt cho LLM Answer

```
System: You are a helpful assistant. Answer the question using ONLY the provided context from a knowledge graph. If the context doesn't contain enough information, say so clearly.

Context:
{context}

Question: {question}
Answer:
```

### 3.3 Unit tests (`tests/test_querying.py`) — 8 tests, tất cả PASS
- [x] `test_extract_entity_known` — "Who founded OpenAI?" → `"OpenAI"`, "What did Google acquire?" → `"Google"`
- [x] `test_extract_entity_unknown_returns_empty` — entity không có trong danh sách → `""`
- [x] `test_extract_entity_prefers_company_over_product` — công ty match trước sản phẩm
- [x] `test_multihop_query_returns_paths` — entity tồn tại → list paths đúng
- [x] `test_multihop_query_empty_entity` — entity rỗng → `[]`
- [x] `test_textualize_single_path` — 1 path → string chứa source và target
- [x] `test_textualize_empty` — paths rỗng → `""`
- [x] `test_answer_question_no_context` — không có context → "No relevant information..."

---

## Ví dụ Multi-hop Query

**Câu hỏi:** "What products were developed by the company that Microsoft invested in?"

**Bước 1 — Extract entity:** `"Microsoft"`

**Bước 2 — 2-hop traversal:**
```
Microsoft -[INVESTED_IN]→ OpenAI -[DEVELOPED]→ ChatGPT
Microsoft -[INVESTED_IN]→ OpenAI -[DEVELOPED]→ GPT-4
```

**Bước 3 — Textualize:**
```
Microsoft INVESTED_IN OpenAI.
OpenAI DEVELOPED ChatGPT.
OpenAI DEVELOPED GPT-4.
```

**Bước 4 — LLM Answer:**
```
The company that Microsoft invested in is OpenAI.
OpenAI developed ChatGPT and GPT-4.
```

---

## Files sẽ tạo trong Sprint này

```
src/querying.py
tests/test_querying.py
```

---

## Tiêu chí hoàn thành Sprint 3

- [x] Pipeline hoàn chỉnh: question → entity → graph → context → answer
- [x] Xử lý đúng trường hợp entity không có trong đồ thị (return "No relevant information")
- [x] Multi-hop query 2-hop chạy với Neo4j thực tế
- [x] Tất cả unit tests PASS (8/8)
- [x] Không dùng LLM trong bước entity extraction — pure keyword matching
